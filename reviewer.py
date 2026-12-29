import anthropic
from dotenv import load_dotenv
from knowledge_base import retrieve_relevant_practices
from linter import lint_code

load_dotenv()

def review_code(code: str) -> str:
    lint_issues = lint_code(code)
    lint_summary = "\n".join(f"Line {i['line']}: {i['message']}" for i in lint_issues) if lint_issues else "No lint issues found"
    retrieved = retrieve_relevant_practices(code)
    rag_context = "\n".join(f"- {p}" for p in retrieved)

    client = anthropic.Anthropic()
    prompt = f"""You are a code reviewer. Review the following Python code and provide feedback on:
1. Bugs or logical errors
2. Code quality and readability
3. Security concerns
4. Suggestions for improvement

Relevant best practices to consider:
{rag_context}

Linter output:
{lint_summary}

Code to review:
{code}

Provide concise, actionable feedback."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )
    return message.content[0].text

if __name__ == "__main__":
    sample = """
def divide(a, b):
    return a / b

def get_user(users, id):
    return users[id]
"""
    print("=== Lint Issues ===")
    for issue in lint_code(sample):
        print(f"Line {issue['line']}: {issue['message']}")
    print("\n=== Retrieved Best Practices ===")
    for p in retrieve_relevant_practices(sample):
        print(f"- {p}")
    print("\n=== Review ===")
    print(review_code(sample))