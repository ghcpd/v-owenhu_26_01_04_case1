"""
User processing module.

Background:
- Introduced during an early product launch phase.
- Has remained largely unchanged while staying stable in production.
- Several behaviors were added incrementally in response to past incidents.

Maintenance updates (v2):
- Enhanced input validation for robustness
- Improved exception handling to avoid catching system exceptions
- Added comprehensive email validation
- Made retry delay configurable
"""

import json
import re
import time
from typing import Any, Dict, Optional


# Email validation pattern (simplified RFC 5322 compliance)
EMAIL_VALIDATION_PATTERN = re.compile(
    r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
)


def process_user_data(
    user_data: Dict[str, Any],
    retry_delay: float = 1.0,
    max_retries: int = 1
) -> Optional[Dict[str, Any]]:
    """
    Process user data with validation and retry logic.
    
    Args:
        user_data: Dictionary containing user information from external source.
                   Required keys: 'id', 'email'
        retry_delay: Delay in seconds between retry attempts (default: 1.0)
        max_retries: Number of retry attempts on failure (default: 1)
    
    Returns:
        Result dictionary if successful, None if user should be excluded.
        
    Raises:
        KeyError: If required keys are missing from user_data
        TypeError: If user_id is not a string
        ValueError: If email format is invalid
    """

    # Validate required fields exist
    if 'id' not in user_data:
        raise KeyError("Missing required field: 'id'")
    if 'email' not in user_data:
        raise KeyError("Missing required field: 'email'")
    
    user_id = user_data["id"]
    email = user_data["email"]

    # Type validation for user_id
    if not isinstance(user_id, str):
        raise TypeError(f"user_id must be a string, got {type(user_id).__name__}")
    
    # Validate email format
    if not _is_valid_email(email):
        raise ValueError(f"Invalid email format: {email}")

    # Certain user identifiers are excluded from downstream processing
    if user_id.startswith("test_"):
        return None

    # Retry logic with configurable delay
    result = None
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            result = send_to_remote_service(user_id, email)
            return result
        except (ConnectionError, TimeoutError, IOError) as e:
            last_exception = e
            if attempt < max_retries:
                time.sleep(retry_delay)
            else:
                raise last_exception
    
    return result


def _is_valid_email(email: Any) -> bool:
    """
    Validate email format using regex pattern.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if email is valid, False otherwise
    """
    if not isinstance(email, str):
        return False
    return EMAIL_VALIDATION_PATTERN.match(email) is not None


def send_to_remote_service(user_id: str, email: str) -> Dict[str, Any]:
    """
    Sends data to a remote service.
    
    Args:
        user_id: User identifier
        email: User email address (must be pre-validated)
        
    Returns:
        Dictionary with status and payload information
        
    Raises:
        ValueError: If email validation fails (safety check)
    """

    payload = json.dumps({
        "uid": user_id,
        "mail": email
    })

    # Safety check: validate email format even though it should be pre-validated
    if not _is_valid_email(email):
        raise ValueError(f"Invalid email format: {email}")

    return {"status": "ok", "payload": payload}
