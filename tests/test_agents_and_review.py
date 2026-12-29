from agents import parse_agent_json
from github_review import build_inline_comments


def test_parse_plain_json():
    assert parse_agent_json('{"issues": [], "score": 9}', "style")["score"] == 9


def test_parse_fenced_json():
    assert parse_agent_json('```json\n{"issues": [], "score": 8}\n```', "style")["score"] == 8


def test_parse_invalid_json_does_not_crash():
    result = parse_agent_json("not json", "security")
    assert result["issues"] == [] and result["score"] is None


def test_inline_comments_only_on_diff_lines_and_sorted():
    results = {
        "security": {"issues": [{"file": "a.py", "line": 2, "severity": "high", "description": "SQL injection", "fix": "Use params", "practice": "SEC-01"}]},
        "style": {"issues": [
            {"file": "a.py", "line": 3, "severity": "low", "description": "Naming"},
            {"file": "a.py", "line": 99, "severity": "high", "description": "Not in diff"},
            {"file": "b.py", "line": 2, "severity": "high", "description": "Unknown file"},
            {"file": "a.py", "line": "n/a", "severity": "high", "description": "Bad line"},
        ]},
    }
    lint = [{"file": "a.py", "line": 1, "message": "Missing docstring"}]
    comments = build_inline_comments(results, lint, {"a.py": {1, 2, 3}})
    assert [c["line"] for c in comments] == [2, 3, 1]  # high first, then agent findings before linter
    assert "SEC-01" in comments[0]["body"] and "**Fix:** Use params" in comments[0]["body"]
    assert all(c["side"] == "RIGHT" and c["path"] == "a.py" for c in comments)
