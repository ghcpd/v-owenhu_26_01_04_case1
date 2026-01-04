import os
import json
import importlib.util
import pytest

TARGET_FILE = os.getenv("TARGET_FILE", "input.py")


def load_module(path):
    spec = importlib.util.spec_from_file_location("target_module", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore
    return mod


def test_valid_user_returns_payload(tmp_path):
    mod = load_module(TARGET_FILE)
    res = mod.process_user_data({"id": "user_1", "email": "a@b.com"})
    assert isinstance(res, dict)
    assert res["status"] == "ok"
    payload = json.loads(res["payload"])
    assert payload == {"uid": "user_1", "mail": "a@b.com"}


def test_excluded_test_id_returns_none():
    mod = load_module(TARGET_FILE)
    assert mod.process_user_data({"id": "test_123", "email": "a@b.com"}) is None


def test_invalid_email_raises_valueerror():
    mod = load_module(TARGET_FILE)
    with pytest.raises(ValueError):
        mod.process_user_data({"id": "user_2", "email": "no-at-symbol"})


def test_missing_fields_raise_valueerror():
    """This is a regression test: original implementation raised KeyError here."""
    mod = load_module(TARGET_FILE)
    with pytest.raises(ValueError):
        mod.process_user_data({"id": "user_3"})


def test_non_string_id_raises_typeerror():
    mod = load_module(TARGET_FILE)
    with pytest.raises(TypeError):
        mod.process_user_data({"id": None, "email": "a@b.com"})