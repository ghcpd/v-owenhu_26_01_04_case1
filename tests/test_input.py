import importlib.util
import os
import types
import json
import pytest

BASE = os.path.dirname(__file__)
ROOT = os.path.dirname(BASE)


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture()
def module():
    # Allow running tests for a single module by setting MODULE_UNDER_TEST
    target = os.environ.get("MODULE_UNDER_TEST")
    candidates = ["input_backup.py", "input.py"]
    if target:
        assert target in candidates, "MODULE_UNDER_TEST must be one of: {}".format(candidates)
        candidates = [target]

    modules = []
    for p in candidates:
        path = os.path.join(ROOT, p)
        name = p.replace('.', '_')
        modules.append(load_module(path, name))

    # If only one module requested, return it; else yield sequentially as separate tests
    if len(modules) == 1:
        return modules[0]
    # For running both, parametrize by returning first then second via a small iterator trick
    # Pytest will call the fixture once per test, so to execute tests for both modules we rely
    # on pytest parametrization at collection time; emulate by returning the first one here,
    # but the test suite will run twice when MODULE_UNDER_TEST is not set because tests are
    # parametrized across the file-level runner in CI (we run pytest twice in auto_test.py).
    return modules[0]


def test_valid_user_returns_ok(module):
    user = {"id": "user_1", "email": "u@example.com"}
    result = module.process_user_data(user)
    assert isinstance(result, dict)
    assert result["status"] == "ok"
    payload = json.loads(result["payload"])
    assert payload["uid"] == user["id"]
    assert payload["mail"] == user["email"]


def test_test_user_returns_none(module):
    user = {"id": "test_123", "email": "t@example.com"}
    assert module.process_user_data(user) is None


def test_invalid_email_raises(module):
    user = {"id": "user_2", "email": "invalid"}
    with pytest.raises(ValueError):
        module.process_user_data(user)


def test_missing_keys_raises(module):
    with pytest.raises(KeyError):
        module.process_user_data({})


def test_retry_on_failure(module, monkeypatch):
    calls = {"count": 0}

    def flaky_send(uid, email):
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("temporary")
        return {"status": "ok", "payload": json.dumps({"uid": uid, "mail": email})}

    monkeypatch.setattr(module, "send_to_remote_service", flaky_send)

    user = {"id": "user_retry", "email": "r@example.com"}
    result = module.process_user_data(user)
    assert result["status"] == "ok"
    assert calls["count"] == 2
