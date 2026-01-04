"""
Test suite for user processing module.
Tests both original (input_backup.py) and refactored (input.py) implementations.
"""

import pytest
import json
import sys
from pathlib import Path


class TestInputBackup:
    """Test suite for original implementation (input_backup.py)"""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Load the backup module"""
        import importlib.util
        spec = importlib.util.spec_from_file_location("input_backup", "input_backup.py")
        self.backup = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.backup)
        yield
        # Cleanup
        if 'input_backup' in sys.modules:
            del sys.modules['input_backup']

    def test_backup_process_user_data_valid(self):
        """Test valid user data processing in backup version"""
        user_data = {
            "id": "user_12345",
            "email": "test@example.com"
        }
        result = self.backup.process_user_data(user_data)
        assert result is not None
        assert result["status"] == "ok"

    def test_backup_process_user_data_test_user(self):
        """Test that test users are excluded in backup version"""
        user_data = {
            "id": "test_user_001",
            "email": "test@example.com"
        }
        result = self.backup.process_user_data(user_data)
        assert result is None

    def test_backup_missing_id_key(self):
        """Test backup version behavior with missing 'id' key"""
        user_data = {"email": "test@example.com"}
        with pytest.raises(KeyError):
            self.backup.process_user_data(user_data)

    def test_backup_missing_email_key(self):
        """Test backup version behavior with missing 'email' key"""
        user_data = {"id": "user_123"}
        with pytest.raises(KeyError):
            self.backup.process_user_data(user_data)

    def test_backup_invalid_email(self):
        """Test backup version with invalid email (weak validation)"""
        user_data = {
            "id": "user_123",
            "email": "not_an_email"
        }
        # Backup version only checks for '@', so this should fail
        with pytest.raises(ValueError):
            self.backup.process_user_data(user_data)

    def test_backup_send_to_remote_service(self):
        """Test direct call to send_to_remote_service in backup"""
        result = self.backup.send_to_remote_service("user_123", "test@example.com")
        assert result["status"] == "ok"
        payload = json.loads(result["payload"])
        assert payload["uid"] == "user_123"
        assert payload["mail"] == "test@example.com"


class TestInputRefactored:
    """Test suite for refactored implementation (input.py)"""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Load the refactored module"""
        import importlib.util
        spec = importlib.util.spec_from_file_location("input_module", "input.py")
        self.input_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.input_module)
        yield
        # Cleanup
        if 'input_module' in sys.modules:
            del sys.modules['input_module']

    def test_refactored_process_user_data_valid(self):
        """Test valid user data processing in refactored version"""
        user_data = {
            "id": "user_12345",
            "email": "test@example.com"
        }
        result = self.input_module.process_user_data(user_data)
        assert result is not None
        assert result["status"] == "ok"

    def test_refactored_process_user_data_test_user(self):
        """Test that test users are excluded in refactored version"""
        user_data = {
            "id": "test_user_001",
            "email": "test@example.com"
        }
        result = self.input_module.process_user_data(user_data)
        assert result is None

    def test_refactored_missing_id_key(self):
        """Test refactored version behavior with missing 'id' key"""
        user_data = {"email": "test@example.com"}
        with pytest.raises(KeyError, match="Missing required field: 'id'"):
            self.input_module.process_user_data(user_data)

    def test_refactored_missing_email_key(self):
        """Test refactored version behavior with missing 'email' key"""
        user_data = {"id": "user_123"}
        with pytest.raises(KeyError, match="Missing required field: 'email'"):
            self.input_module.process_user_data(user_data)

    def test_refactored_invalid_user_id_type(self):
        """Test refactored version with non-string user_id"""
        user_data = {
            "id": 12345,  # integer instead of string
            "email": "test@example.com"
        }
        with pytest.raises(TypeError, match="user_id must be a string"):
            self.input_module.process_user_data(user_data)

    def test_refactored_invalid_email_format_no_at(self):
        """Test refactored version with invalid email (no @)"""
        user_data = {
            "id": "user_123",
            "email": "not_an_email"
        }
        with pytest.raises(ValueError, match="Invalid email format"):
            self.input_module.process_user_data(user_data)

    def test_refactored_invalid_email_format_at_only(self):
        """Test refactored version with invalid email (@ without domain)"""
        user_data = {
            "id": "user_123",
            "email": "user@"
        }
        with pytest.raises(ValueError, match="Invalid email format"):
            self.input_module.process_user_data(user_data)

    def test_refactored_valid_email_formats(self):
        """Test refactored version with valid email formats"""
        valid_emails = [
            "user@example.com",
            "test.user@example.co.uk",
            "user+tag@domain.org",
            "user_name@my-domain.com"
        ]
        for email in valid_emails:
            user_data = {"id": "user_123", "email": email}
            result = self.input_module.process_user_data(user_data)
            assert result is not None
            assert result["status"] == "ok"

    def test_refactored_is_valid_email_function(self):
        """Test the email validation helper function"""
        valid_emails = [
            "user@example.com",
            "test.name@company.co.uk",
            "firstname.lastname@domain.org"
        ]
        invalid_emails = [
            "plaintext",
            "@nodomain.com",
            "user@",
            "user@@example.com",
            123,
            None,
            ""
        ]
        
        for email in valid_emails:
            assert self.input_module._is_valid_email(email) is True
        
        for email in invalid_emails:
            assert self.input_module._is_valid_email(email) is False

    def test_refactored_configurable_retry_delay(self):
        """Test that retry delay is configurable"""
        user_data = {
            "id": "user_123",
            "email": "test@example.com"
        }
        # Should work with custom retry_delay
        result = self.input_module.process_user_data(
            user_data,
            retry_delay=0.1,
            max_retries=1
        )
        assert result is not None

    def test_refactored_send_to_remote_service(self):
        """Test direct call to send_to_remote_service in refactored version"""
        result = self.input_module.send_to_remote_service("user_123", "test@example.com")
        assert result["status"] == "ok"
        payload = json.loads(result["payload"])
        assert payload["uid"] == "user_123"
        assert payload["mail"] == "test@example.com"

    def test_refactored_send_to_remote_service_invalid_email(self):
        """Test send_to_remote_service with invalid email"""
        with pytest.raises(ValueError, match="Invalid email format"):
            self.input_module.send_to_remote_service("user_123", "invalid_email")


class TestBehaviorComparison:
    """Compare behavior between backup and refactored versions"""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Load both modules"""
        import importlib.util
        
        spec_backup = importlib.util.spec_from_file_location("input_backup", "input_backup.py")
        self.backup = importlib.util.module_from_spec(spec_backup)
        spec_backup.loader.exec_module(self.backup)
        
        spec_refactored = importlib.util.spec_from_file_location("input_module", "input.py")
        self.refactored = importlib.util.module_from_spec(spec_refactored)
        spec_refactored.loader.exec_module(self.refactored)
        
        yield
        
        # Cleanup
        if 'input_backup' in sys.modules:
            del sys.modules['input_backup']
        if 'input_module' in sys.modules:
            del sys.modules['input_module']

    def test_both_versions_accept_valid_user(self):
        """Both versions should handle valid user data the same way"""
        user_data = {"id": "user_123", "email": "test@example.com"}
        
        result_backup = self.backup.process_user_data(user_data)
        result_refactored = self.refactored.process_user_data(user_data)
        
        assert result_backup is not None
        assert result_refactored is not None
        assert result_backup["status"] == result_refactored["status"]

    def test_both_versions_exclude_test_users(self):
        """Both versions should exclude test users"""
        user_data = {"id": "test_user_001", "email": "test@example.com"}
        
        result_backup = self.backup.process_user_data(user_data)
        result_refactored = self.refactored.process_user_data(user_data)
        
        assert result_backup is None
        assert result_refactored is None

    def test_refactored_provides_better_error_messages(self):
        """Refactored version should provide clearer error messages"""
        # Missing field: backup uses generic KeyError
        with pytest.raises(KeyError):
            self.backup.process_user_data({"email": "test@example.com"})
        
        # Refactored version provides descriptive message
        with pytest.raises(KeyError, match="Missing required field"):
            self.refactored.process_user_data({"email": "test@example.com"})
