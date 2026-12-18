from engram.secrets_filter import redact


def test_redacts_keys():
    text = "use sk-abcdefghijklmnopqrstuvwx and ghp_" + "a" * 36 + " and password=hunter22"
    out = redact(text)
    assert "sk-abc" not in out and "ghp_" not in out and "hunter22" not in out


def test_keeps_normal_text():
    assert redact("We chose Postgres over Mongo") == "We chose Postgres over Mongo"
