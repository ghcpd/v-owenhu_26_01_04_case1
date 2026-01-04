"""
User processing module — refactored and maintained.

Improvements made (preserve external behavior):
- explicit input validation and clearer errors
- controlled retry logic with configurable parameters
- typed signatures and docstrings
- deterministic unit-testability (no hidden globals)
- added lightweight logging for observability
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def process_user_data(user_data: Dict[str, Any], max_retries: int = 2, retry_delay: float = 1.0) -> Optional[Dict[str, Any]]:
    """
    Validate and process a single user's data, then send it to the remote service.

    - Preserves existing behavior: returns None for user IDs starting with "test_".
    - Retries transient failures `max_retries` times (default matches historical behaviour: 2 attempts).

    Parameters
    - user_data: dict with keys `id` and `email` (both strings)
    - max_retries: total attempts (default 2)
    - retry_delay: delay between attempts in seconds (default 1.0)

    Raises
    - KeyError / TypeError / ValueError propagated for invalid input (keeps previous external error semantics).
    """

    # Basic validation of structure and types
    if not isinstance(user_data, dict):
        raise TypeError("user_data must be a dict")

    if "id" not in user_data or "email" not in user_data:
        raise KeyError("user_data must contain 'id' and 'email' keys")

    user_id = user_data["id"]
    email = user_data["email"]

    if not isinstance(user_id, str) or not isinstance(email, str):
        raise TypeError("'id' and 'email' must be strings")

    # Preserve original exclusion rule
    if user_id.startswith("test_"):
        logger.debug("Skipping processing for test user %s", user_id)
        return None

    attempt = 0
    last_exc: Optional[BaseException] = None
    while attempt < max_retries:
        attempt += 1
        try:
            logger.debug("Attempt %d to send data for %s", attempt, user_id)
            return send_to_remote_service(user_id, email)
        except Exception as exc:  # preserve original retry-on-any-exception behaviour
            last_exc = exc
            logger.warning("Attempt %d failed for user %s: %s", attempt, user_id, exc)
            if attempt >= max_retries:
                logger.error("All %d attempts failed for user %s", max_retries, user_id)
                raise
            time.sleep(retry_delay)

    # Should not reach here; raise last seen exception if it does
    if last_exc:
        raise last_exc
    return None


def send_to_remote_service(user_id: str, email: str) -> Dict[str, Any]:
    """
    Prepare payload and simulate sending to a remote service.

    - Keeps the same public contract and error types as the original implementation.
    - Raises ValueError for invalid email formats.
    """

    if not isinstance(user_id, str) or not isinstance(email, str):
        raise TypeError("user_id and email must be strings")

    # Preserve the original validation behaviour
    if "@" not in email:
        raise ValueError("Invalid email")

    payload = json.dumps({"uid": user_id, "mail": email})
    logger.info("Payload prepared for user %s", user_id)
    return {"status": "ok", "payload": payload}

