"""Only guards the two things that must never silently break: forgetting policy and redaction."""

from datetime import datetime, timedelta, timezone

from engram.forgetting import salience, should_surface
from engram.secrets_filter import redact

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_forgetting_policy():
    ancient = NOW - timedelta(days=1000)
    assert should_surface(salience("Decision", ancient, 0, False, NOW))
    assert not should_surface(salience("Learning", NOW - timedelta(days=365), 0, False, NOW))
    assert salience("Decision", NOW, 10, True, NOW) == 0.0


def test_secrets_redacted():
    out = redact("key sk-abcdefghijklmnopqrstuvwx password=hunter22 chose Postgres")
    assert "sk-abc" not in out and "hunter22" not in out and "chose Postgres" in out


def test_capture_any_jsonl():
    from engram.capture import chat_jsonl

    raw = '{"message":{"role":"user","content":"Redis?"}}\n{"payload":{"role":"assistant","content":[{"type":"output_text","text":"Postgres."}]}}\nnot json'
    assert chat_jsonl(raw) == "user: Redis?\nassistant: Postgres."
