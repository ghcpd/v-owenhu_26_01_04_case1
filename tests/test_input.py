import pytest
from input import process_user_data

def test_process_normal_user():
    data = {"id": "123", "email": "user@example.com"}
    result = process_user_data(data)
    assert result is not None
    assert result["status"] == "ok"

def test_process_test_user():
    data = {"id": "test_123", "email": "test@example.com"}
    result = process_user_data(data)
    assert result is None

def test_missing_id():
    data = {"email": "user@example.com"}
    with pytest.raises(ValueError, match="Missing required field"):
        process_user_data(data)

def test_missing_email():
    data = {"id": "123"}
    with pytest.raises(ValueError, match="Missing required field"):
        process_user_data(data)

def test_invalid_email():
    data = {"id": "123", "email": "invalid"}
    with pytest.raises(ValueError, match="Invalid email"):
        process_user_data(data)

def test_invalid_email_no_at():
    data = {"id": "123", "email": "invalid.com"}
    with pytest.raises(ValueError, match="Invalid email"):
        process_user_data(data)