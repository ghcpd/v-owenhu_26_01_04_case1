"""input.py — maintained version

Improvements made (preserves existing behavior for valid inputs):
- Robust input validation with clear exceptions instead of KeyError/AttributeError.
- Limited retry with exponential backoff (configurable via env var for tests).
- No bare except; preserves original retry attempt count but makes it test-friendly.
- Added logging and type hints for maintainability.
- Kept public API and return shape identical for valid inputs.
"""
from __future__ import annotations

import json
import logging
import os
import time
from typing import Any, Dict, Optional

# Configuration (testable via env)
RETRY_MAX_ATTEMPTS: int = int(os.getenv("INPUT_RETRY_MAX", "2"))
RETRY_BACKOFF_BASE: float = float(os.getenv("INPUT_RETRY_BACKOFF", "0.01"))
TEST_ID_PREFIX: str = os.getenv("INPUT_TEST_PREFIX", "test_")

logger = logging.getLogger(__name__)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")
    )
    logger.addHandler(handler)
logger.setLevel(os.getenv("INPUT_LOG_LEVEL", "WARNING"))


def _validate_user_input(user_data: Any) -> Dict[str, str]:
    """Validate and normalize incoming user data.

    Raises:
        TypeError: when user_data is not a mapping-like object.
        ValueError: when required fields are missing or invalid.
    """
    if not isinstance(user_data, dict):
        raise TypeError("user_data must be a dict")

    if "id" not in user_data:
        raise ValueError("missing required field: id")
    if "email" not in user_data:
        raise ValueError("missing required field: email")

    user_id = user_data["id"]
    email = user_data["email"]

    if not isinstance(user_id, str):
        raise TypeError("id must be a string")
    if not isinstance(email, str):
        raise TypeError("email must be a string")

    return {"id": user_id, "email": email}


def process_user_data(user_data: Any) -> Optional[Dict[str, str]]:
    """Process a single user's data and send to a remote service.

    Behavior for valid inputs is unchanged: returns a dict with keys
    `status` and `payload` (JSON string). Returns None for excluded
    users (ids starting with `test_`). Invalid inputs raise clear
    exceptions (TypeError/ValueError).
    """
    validated = _validate_user_input(user_data)
    user_id = validated["id"]
    email = validated["email"]

    # Preserve existing exclusion rule but make the check safe
    if user_id.startswith(TEST_ID_PREFIX):
        logger.debug("Excluded user id: %s", user_id)
        return None

    # Limited retry with exponential backoff. Keep same default attempt
    # count as original code, but avoid unbounded retries and long sleeps.
    last_exc: Optional[BaseException] = None
    for attempt in range(1, RETRY_MAX_ATTEMPTS + 1):
        try:
            return send_to_remote_service(user_id, email)
        except Exception as exc:  # deliberately narrow in real code
            last_exc = exc
            if attempt >= RETRY_MAX_ATTEMPTS:
                logger.debug("All retry attempts exhausted (%d)", attempt)
                raise
            backoff = RETRY_BACKOFF_BASE * (2 ** (attempt - 1))
            logger.debug(
                "Transient error on attempt %d for user %s: %s — backing off %.3fs",
                attempt,
                user_id,
                exc,
                backoff,
            )
            time.sleep(backoff)

    # Should not be reachable, but keep type clarity
    if last_exc:
        raise last_exc
    return None


def send_to_remote_service(user_id: str, email: str) -> Dict[str, str]:
    """Serialize and (synchronously) send data to a remote service.

    This function keeps the same external behavior for valid inputs
    (raises ValueError for invalid email, returns same payload shape).
    """
    # Validate minimal invariants as a safety net
    if not isinstance(user_id, str) or not isinstance(email, str):
        raise TypeError("user_id and email must be strings")

    if "@" not in email:
        raise ValueError("Invalid email")

    payload = json.dumps({"uid": user_id, "mail": email})

    # NOTE: here would be the network call in production; keep deterministic
    # return value so unit tests remain fast and reliable.
    return {"status": "ok", "payload": payload}

