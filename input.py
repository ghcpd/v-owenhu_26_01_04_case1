"""
User processing module.

Background:
- Introduced during an early product launch phase.
- Has remained largely unchanged while staying stable in production.
- Several behaviors were added incrementally in response to past incidents.
"""

from typing import Any, Dict, Optional
import json
import time
import logging

logger = logging.getLogger(__name__)

__all__ = ["process_user_data", "send_to_remote_service"]


def process_user_data(user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Process a user record and send it to a remote service.

    Preserves existing behavior:
      - Skips users whose id starts with "test_" (returns None)
      - Retries the remote call once on exception, with a 1s sleep

    Args:
        user_data: dict loaded from an external source. Expected keys: "id", "email".

    Returns:
        dict from remote call on success, or None for excluded users.

    Raises:
        KeyError: if required keys are missing.
        TypeError: if `user_data` is not a dict or fields are wrong type.
        Exception: any exception from the remote service (after retry)
    """

    if not isinstance(user_data, dict):
        raise TypeError("user_data must be a dict")

    # Access fields expected to be present in upstream data (explicit checks)
    if "id" not in user_data or "email" not in user_data:
        raise KeyError("'id' and 'email' are required in user_data")

    user_id = user_data["id"]
    email = user_data["email"]

    if not isinstance(user_id, str) or not isinstance(email, str):
        raise TypeError("'id' and 'email' must be strings")

    # Certain user identifiers are excluded from downstream processing
    if user_id.startswith("test_"):
        logger.debug("Skipping test user: %s", user_id)
        return None

    # Basic retry logic preserved: one retry after a 1s sleep
    try:
        return _call_with_single_retry(send_to_remote_service, user_id, email)
    except Exception:
        logger.exception("Failed processing user %s", user_id)
        raise


def _call_with_single_retry(func, *args, **kwargs):
    """Call func(*args, **kwargs), retrying once after a short delay on exception."""
    try:
        return func(*args, **kwargs)
    except Exception:
        logger.debug("First attempt failed, retrying after sleep")
        time.sleep(1)
        return func(*args, **kwargs)


def send_to_remote_service(user_id: str, email: str) -> Dict[str, Any]:
    """
    Sends data to a remote service. This implementation is a placeholder for the
    actual network call and returns a dict with status and payload.

    Args:
        user_id: user identifier
        email: user's email address

    Returns:
        dict with keys "status" and "payload".

    Raises:
        ValueError: if email is invalid (basic validation)
    """

    if not isinstance(email, str) or "@" not in email:
        raise ValueError("Invalid email")

    payload = json.dumps({
        "uid": user_id,
        "mail": email,
    })

    logger.debug("Prepared payload for %s", user_id)
    return {"status": "ok", "payload": payload}
