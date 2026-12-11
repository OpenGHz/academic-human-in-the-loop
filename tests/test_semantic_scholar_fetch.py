import importlib.util
import io
import json
import urllib.error
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "semantic_scholar_fetch.py"


def load_module():
    spec = importlib.util.spec_from_file_location("semantic_scholar_fetch", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class FakeResponse:
    def __init__(self, payload):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_request_json_retries_after_a_read_timeout(monkeypatch):
    semantic_scholar_fetch = load_module()
    monkeypatch.setattr(semantic_scholar_fetch.time, "sleep", lambda seconds: None)
    attempts = []

    def fake_urlopen(req, timeout=None):
        attempts.append(req.full_url)
        if len(attempts) == 1:
            raise TimeoutError("timed out")
        return FakeResponse({"data": []})

    monkeypatch.setattr(semantic_scholar_fetch.urllib.request, "urlopen", fake_urlopen)

    assert semantic_scholar_fetch._request_json("https://api.semanticscholar.org/graph/v1/paper/search") == {
        "data": []
    }
    assert len(attempts) == 2


def _http_error(url, code, headers, body=b""):
    return urllib.error.HTTPError(url, code, "error", headers, io.BytesIO(body))


def test_request_json_honors_retry_after_seconds(monkeypatch):
    semantic_scholar_fetch = load_module()
    sleeps = []
    monkeypatch.setattr(semantic_scholar_fetch.time, "sleep", lambda seconds: sleeps.append(seconds))
    attempts = []

    def fake_urlopen(req, timeout=None):
        attempts.append(req.full_url)
        if len(attempts) == 1:
            raise _http_error(
                req.full_url, 429, {"Retry-After": "7"}, b'{"error": "rate limit"}'
            )
        return FakeResponse({"data": []})

    monkeypatch.setattr(semantic_scholar_fetch.urllib.request, "urlopen", fake_urlopen)

    assert semantic_scholar_fetch._request_json(
        "https://api.semanticscholar.org/graph/v1/paper/search"
    ) == {"data": []}
    assert sleeps == [7.0]


def test_request_json_backs_off_when_retry_after_absent(monkeypatch):
    semantic_scholar_fetch = load_module()
    sleeps = []
    monkeypatch.setattr(semantic_scholar_fetch.time, "sleep", lambda seconds: sleeps.append(seconds))
    attempts = []

    def fake_urlopen(req, timeout=None):
        attempts.append(req.full_url)
        if len(attempts) == 1:
            raise _http_error(req.full_url, 503, {})
        return FakeResponse({"data": []})

    monkeypatch.setattr(semantic_scholar_fetch.urllib.request, "urlopen", fake_urlopen)

    assert semantic_scholar_fetch._request_json(
        "https://api.semanticscholar.org/graph/v1/paper/search"
    ) == {"data": []}
    assert sleeps == [1.5]


def test_request_json_reports_exhausted_rate_limit(monkeypatch):
    semantic_scholar_fetch = load_module()
    monkeypatch.setattr(semantic_scholar_fetch.time, "sleep", lambda seconds: None)
    attempts = []

    def always_429(req, timeout=None):
        attempts.append(req.full_url)
        raise _http_error(req.full_url, 429, {}, b'{"message": "slow down"}')

    monkeypatch.setattr(semantic_scholar_fetch.urllib.request, "urlopen", always_429)

    with pytest.raises(RuntimeError) as excinfo:
        semantic_scholar_fetch._request_json(
            "https://api.semanticscholar.org/graph/v1/paper/search", retries=2
        )

    assert "429" in str(excinfo.value)
    assert "rate-limited after 3 attempts" in str(excinfo.value)
    assert len(attempts) == 3


def test_retry_delay_caps_http_date_and_falls_back_on_garbage():
    semantic_scholar_fetch = load_module()

    far_future = SimpleNamespace(headers={"Retry-After": "Wed, 21 Oct 2099 07:28:00 GMT"})
    assert semantic_scholar_fetch._retry_delay(far_future, 0) == 90.0

    malformed = SimpleNamespace(headers={"Retry-After": "soon"})
    assert semantic_scholar_fetch._retry_delay(malformed, 1) == 3.0


def test_retry_delay_uses_exponential_backoff_without_header():
    semantic_scholar_fetch = load_module()
    no_header = SimpleNamespace(headers={})

    assert semantic_scholar_fetch._retry_delay(no_header, 0) == 1.5
    assert semantic_scholar_fetch._retry_delay(no_header, 1) == 3.0
    assert semantic_scholar_fetch._retry_delay(no_header, 2) == 6.0
    # 1.5 * 2**6 = 96 s, capped by the shared 90 s ceiling.
    assert semantic_scholar_fetch._retry_delay(no_header, 6) == 90.0
