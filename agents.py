"""Three specialist agents (security, performance, style) that run in parallel.

Each agent gets the practices retrieved for its own category, so the
knowledge base shapes every review, and returns issues tied to a file and line.
"""
import concurrent.futures
import json
import logging
import os

import anthropic
from dotenv import load_dotenv

from knowledge_base import format_practices, retrieve

load_dotenv()

MODEL = os.getenv("REVIEW_MODEL", "claude-sonnet-4-6")
logger = logging.getLogger(__name__)

AGENTS = {
    "security": "vulnerabilities, injection attacks, exposed secrets, and unsafe operations",
    "performance": "inefficient algorithms, unnecessary loops, memory leaks, and slow operations",
    "style": "readability, naming conventions, missing docstrings, error handling and code structure",
}

_client = None


def get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()
    return _client


def parse_agent_json(raw: str, role: str) -> dict:
    """Parse an agent reply, tolerating markdown code fences."""
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()
    try:
        result = json.loads(raw)
    except json.JSONDecodeError as e:
        logger.warning("JSON parse error for %s: %s", role, e)
        return {"issues": [], "score": None, "error": "Agent returned invalid JSON"}
    result.setdefault("issues", [])
    return result


def build_prompt(role: str, focus: str, code: str, practices: list) -> str:
    return f"""You are a {role} code reviewer. Analyse this code for {focus} issues only.

Relevant team practices (retrieved from the knowledge base). Cite the id when an issue breaks one:
{format_practices(practices) or "- none retrieved"}

The code is a diff. Each kept or added line starts with its line number in the new file.
Lines starting with "+" were added in this change; focus on those.

Respond with valid JSON only, no markdown, using exactly this structure:
{{
    "issues": [
        {{
            "file": "path/of/file.py",
            "line": 12,
            "severity": "high",
            "description": "what is wrong",
            "fix": "how to fix it",
            "practice": "SEC-01"
        }}
    ],
    "score": 7
}}

severity is "high", "medium" or "low". "practice" is optional. "line" must be a line number shown in the diff.
Score from 0 (worst) to 10 (perfect). If there are no issues, return an empty issues array with score 10.

Code:
{code}"""


def run_agent(role: str, focus: str, code: str) -> dict:
    practices = retrieve(code, category=role, k=4)
    response = get_client().messages.create(
        model=MODEL,
        max_tokens=1500,
        messages=[{"role": "user", "content": build_prompt(role, focus, code, practices)}],
    )
    result = parse_agent_json(response.content[0].text, role)
    result["retrieved"] = [p["id"] for p in practices]
    return result


def orchestrator(code: str) -> dict:
    """Run all agents in parallel and combine their scores."""
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = {role: executor.submit(run_agent, role, focus, code) for role, focus in AGENTS.items()}
        results = {role: future.result() for role, future in futures.items()}

    scores = [r["score"] for r in results.values() if isinstance(r.get("score"), (int, float))]
    results["overall_score"] = round(sum(scores) / len(scores), 1) if scores else None
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    sample = """File: users.py
@@ -0,0 +1,9 @@
    1 +def get_user(db, user_id):
    2 +    query = f"SELECT * FROM users WHERE id = {user_id}"
    3 +    result = db.execute(query)
    4 +    password = result['password']
    5 +    print(f"User password is {password}")
    6 +    users = []
    7 +    for i in range(len(result)):
    8 +        users.append(result[i])
    9 +    return users"""
    print(json.dumps(orchestrator(sample), indent=2))
