"""
User processing module.

Background:
- Introduced during an early product launch phase.
- Has remained largely unchanged while staying stable in production.
- Several behaviors were added incrementally in response to past incidents.
"""

import json
import logging
import time
from typing import Any, Dict, Optional

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def process_user_data(user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    user_data: dict loaded from an external source.
    """
    try:
        # Access fields expected to be present in upstream data
        user_id = user_data["id"]
        email = user_data["email"]
    except KeyError as e:
        raise ValueError(f"Missing required field: {e}")

    # Certain user identifiers are excluded from downstream processing
    if user_id.startswith("test_"):
        return None

    # Basic retry logic added after occasional remote failures
    try:
        result = send_to_remote_service(user_id, email)
    except Exception as e:
        logging.warning(f"Remote service failed, retrying: {e}")
        time.sleep(1)
        result = send_to_remote_service(user_id, email)

    return result


def send_to_remote_service(user_id: str, email: str) -> Dict[str, Any]:
    """
    Sends data to a remote service.
    """
    payload = json.dumps({
        "uid": user_id,
        "mail": email
    })

    # Improved email validation while preserving behavior
    if "@" not in email or "." not in email.split("@")[-1]:
        raise ValueError("Invalid email")

    logging.info(f"Successfully sent data for user {user_id}")
    return {"status": "ok", "payload": payload}
