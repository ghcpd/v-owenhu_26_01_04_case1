import importlib.util
import os
import json
import pytest

TARGET = os.environ.get("TARGET_MODULE", "./input.py")


def load_module(path):
    spec = importlib.util.spec_from_file_location("uut", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def uut():
    return load_module(TARGET)


def test_returns_payload_for_valid_user(uut):
    res = uut.process_user_data({"id": "user_1", "email": "a@b.com"})
    assert isinstance(res, dict)
    assert res.get("status") == "ok"
    payload = json.loads(res["payload"])
    assert payload["mail"] == "a@b.com"


def test_returns_none_for_test_user_id(uut):
    assert uut.process_user_data({"id": "test_123", "email": "a@b.com"}) is None


def test_invalid_email_raises_valueerror(uut):
    with pytest.raises(ValueError):
        uut.process_user_data({"id": "user_2", "email": "not-an-email"})


def test_retry_on_transient_exception(uut, monkeypatch):
    calls = {"n": 0}

    def flaky_send(uid, mail):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("transient")
        return {"status": "ok", "payload": json.dumps({"uid": uid, "mail": mail})}

    monkeypatch.setattr(uut, "send_to_remote_service", flaky_send)
    res = uut.process_user_data({"id": "user_3", "email": "a@b.com"})
    assert calls["n"] == 2
    assert res["status"] == "ok"


def test_strict_type_validation_for_id_email(uut):
    # Improved module documents and raises clear TypeError when types are wrong
    with pytest.raises(TypeError):
        uut.process_user_data({"id": 123, "email": 456})
