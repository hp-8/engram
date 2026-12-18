import json

from engram.capture import transcript_text


def test_extracts_conversation_text(tmp_path):
    lines = [
        {"message": {"role": "user", "content": "Should we use Redis?"}},
        {"message": {"role": "assistant", "content": [{"type": "text", "text": "No, Postgres is enough."},
                                                      {"type": "tool_use", "name": "Bash"}]}},
        {"type": "summary"},
    ]
    path = tmp_path / "t.jsonl"
    path.write_text("\n".join(json.dumps(x) for x in lines))
    assert transcript_text(path) == "user: Should we use Redis?\nassistant: No, Postgres is enough."
