import anthropic
import json
import logging
import concurrent.futures
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

def run_agent(role: str, focus: str, code: str) -> dict:
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{
            "role": "user",
            "content": f"""You are a {role} reviewer. Analyse this code for {focus} issues only.

You must respond with valid JSON only. No markdown, no explanation, just JSON.

Use this exact structure:
{{
    "issues": [
        {{
            "severity": "high",
            "description": "description of issue",
            "fix": "how to fix it"
        }}
    ],
    "score": 7
}}

Score from 0 (worst) to 10 (perfect). If no issues found, return empty issues array with score 10.

Code:
{code}"""
        }]
    )
    
    raw = response.content[0].text.strip()
    # strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()
    
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"JSON parse error for {role}: {e}")
        print(f"Raw response: {raw[:200]}")
        return {"issues": [{"severity": "error", "description": f"Agent failed to parse response", "fix": "N/A"}], "score": 5}


def orchestrator(code: str) -> dict:
    with concurrent.futures.ThreadPoolExecutor() as executor:
        security_future = executor.submit(run_agent, "security", "vulnerabilities, injection attacks, exposed secrets, and unsafe operations", code)
        performance_future = executor.submit(run_agent, "performance", "inefficient algorithms, unnecessary loops, memory leaks, and slow operations", code)
        style_future = executor.submit(run_agent, "style and quality", "readability, naming conventions, missing docstrings, and code structure", code)
        
        security_result = security_future.result()
        performance_result = performance_future.result()
        style_result = style_future.result()
    
    return {
        "security": security_result,
        "performance": performance_result,
        "style": style_result,
        "overall_score": round((
            security_result.get("score", 5) +
            performance_result.get("score", 5) +
            style_result.get("score", 5)
        ) / 3, 1)
    }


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
    result = orchestrator(sample)
    logging.basicConfig(level=logging.DEBUG)
    logging.debug(json.dumps(result, indent=2))
