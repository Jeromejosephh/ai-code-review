"""Combines the agent findings (and linter output) into one review report."""
import json
import logging

from dotenv import load_dotenv

from agents import MODEL, get_client, orchestrator

load_dotenv()
logger = logging.getLogger(__name__)


def synthesise(agent_results: dict, lint_issues: list = None) -> str:
    lint_text = "\n".join(f"- {i['file']}:{i['line']} {i['message']}" for i in lint_issues or []) or "None"
    response = get_client().messages.create(
        model=MODEL,
        max_tokens=1500,
        messages=[{
            "role": "user",
            "content": f"""You are a senior engineer writing a final code review report.

You have received analysis from three specialised agents and a deterministic AST linter.
Synthesise their findings into a clear, concise, actionable report in markdown.

Agent results:
{json.dumps(agent_results, indent=2)}

Linter findings:
{lint_text}

Write a report with these sections:
1. Overall Score: X/10
2. Critical Issues (high severity only, max 3 most important)
3. Quick Wins (low effort fixes that improve quality immediately)
4. Summary (2-3 sentences on the overall state of the code)

Be direct and specific. No fluff. Write like a senior engineer giving honest feedback to a junior."""
        }]
    )
    return response.content[0].text


def review_with_findings(code: str, lint_issues: list = None) -> tuple:
    """Return (report, agent_results) so callers can also post inline comments."""
    logger.info("Running agents in parallel...")
    agent_results = orchestrator(code)
    logger.info("Synthesising report...")
    return synthesise(agent_results, lint_issues), agent_results


def review(code: str) -> str:
    report, _ = review_with_findings(code)
    return report


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    sample = """File: users.py
@@ -0,0 +1,5 @@
    1 +def get_user(db, user_id):
    2 +    query = f"SELECT * FROM users WHERE id = {user_id}"
    3 +    result = db.execute(query)
    4 +    print(f"User password is {result['password']}")
    5 +    return result"""
    print(review(sample))
