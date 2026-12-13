import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.parser import MAX_BYTES

client = TestClient(app)

BAD = """From: "Pay Pal" <security@paypa1.example.net>
Reply-To: help@example.org
Subject: URGENT verify your account immediately
Authentication-Results: mx.example.com; spf=fail; dkim=fail; dmarc=fail
Content-Type: text/plain

Click here: http://192.0.2.10/login
"""

GOOD = """From: Friend <friend@example.com>
Subject: Lunch?
Authentication-Results: mx.example.com; spf=pass; dkim=pass; dmarc=pass
Content-Type: text/plain

Lunch at noon? See http://example.com/menu
"""


@pytest.fixture(autouse=True)
def log_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("PHISHGUARD_LOG_DIR", str(tmp_path))
    return tmp_path


def test_paste_text_malicious():
    r = client.post("/api/analyze", data={"text": BAD})
    body = r.json()
    assert r.status_code == 200
    assert body["verdict"] == "Malicious" and body["score"] >= 60
    assert all({"title", "what", "why", "points"} <= set(f) for f in body["findings"])
    assert all(u.startswith("hxxp") for u in body["urls"])


def test_file_upload_safe():
    r = client.post("/api/analyze", files={"file": ("a.eml", GOOD.encode())})
    assert r.json()["verdict"] == "Safe"


def test_log_line_has_no_body(log_dir):
    client.post("/api/analyze", data={"text": BAD})
    lines = (log_dir / "phishguard.jsonl").read_text().splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert set(entry) == {"timestamp", "analysis_id", "verdict", "score", "sender_domain", "triggered_rules"}
    assert "192.0.2.10" not in lines[0]


def test_rejects_bad_input():
    assert client.post("/api/analyze", data={"text": "hello"}).status_code == 422
    assert client.post("/api/analyze", data={"text": ""}).status_code == 422
    assert client.post("/api/analyze").status_code == 422
    big = b"From: a@example.com\n\n" + b"x" * (MAX_BYTES + 10)
    assert client.post("/api/analyze", files={"file": ("a.eml", big)}).status_code == 422


def test_unknown_sample():
    # An encoded slash never matches the route, so it must not succeed.
    assert client.post("/api/samples/..%2Fetc/analyze").status_code in (404, 405)
    assert client.post("/api/samples/nope/analyze").status_code == 404
