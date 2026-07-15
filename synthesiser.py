import anthropic
import json
from dotenv import load_dotenv
from agents import orchestrator

load_dotenv()

client = anthropic.Anthropic()


def synthesise(agent_results: dict) -> str:
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        messages=[{
            "role": "user",
            "content": f"""You are a senior engineer writing a final code review report.

You have received analysis from three specialised agents. Synthesise their findings into a clear, concise, actionable report.

Agent results:
{json.dumps(agent_results, indent=2)}

Write a report with these sections:
1. Overall Score: X/10
2. Critical Issues (high severity only, max 3 most important)
3. Quick Wins (low effort fixes that improve quality immediately)
4. Summary (2-3 sentences on the overall state of the code)

Be direct and specific. No fluff. Write like a senior engineer giving honest feedback to a junior."""
        }]
    )
    return response.content[0].text


def review(code: str) -> str:
    print("Running agents in parallel...")
    agent_results = orchestrator(code)
    print("Synthesising report...")
    report = synthesise(agent_results)
    return report


if __name__ == "__main__":
    sample = """
def get_user(db, user_id):
    query = f"SELECT * FROM users WHERE id = {user_id}"
    result = db.execute(query)
    password = result['password']
    print(f"User password is {password}")
    users = []
    for i in range(len(result)):
        users.append(result[i])
    return users
"""
    report = review(sample)
    print("\n" + "="*60)
    print("FINAL REVIEW REPORT")
    print("="*60)
    print(report)