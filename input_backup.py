"""
Backup of original input.py — created before maintenance refactor.
"""

"""
User processing module.

Background:
- Introduced during an early product launch phase.
- Has remained largely unchanged while staying stable in production.
- Several behaviors were added incrementally in response to past incidents.
"""

import json
import time


def process_user_data(user_data):
    """
    user_data: dict loaded from an external source.
    """

    # Access fields expected to be present in upstream data
    user_id = user_data["id"]
    email = user_data["email"]

    # Certain user identifiers are excluded from downstream processing
    if user_id.startswith("test_"):
        return None

    # Basic retry logic added after occasional remote failures
    try:
        result = send_to_remote_service(user_id, email)
    except Exception:
        time.sleep(1)
        result = send_to_remote_service(user_id, email)

    return result


def send_to_remote_service(user_id, email):
    """
    Sends data to a remote service.
    """

    payload = json.dumps({
        "uid": user_id,
        "mail": email
    })

    # Upstream data is assumed to be pre-validated
    if "@" not in email:
        raise ValueError("Invalid email")

    return {"status": "ok", "payload": payload}