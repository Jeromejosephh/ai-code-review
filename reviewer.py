import ast
import anthropic
from dotenv import load_dotenv

load_dotenv()

def lint_code(code: str) -> list:
    issues = []
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        issues.append(f"Syntax error: {e}")
        return issues
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            if not ast.get_docstring(node):
                issues.append(f"Function '{node.name}' is missing a docstring")
    return issues

def review_code(code: str) -> str:
    lint_issues = lint_code(code)
    lint_summary = "\n".join(lint_issues) if lint_issues else "No lint issues found"

    client = anthropic.Anthropic()
    prompt = f"""You are a code reviewer. Review the following Python code and provide feedback on:
1. Bugs or logical errors
2. Code quality and readability
3. Security concerns
4. Suggestions for improvement

Linter output:
{lint_summary}

Code to review:
{code}

Provide concise, actionable feedback."""

    message = client.messages.create(
        model="claude-sonnet-4-5",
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
        print(issue)
    print("\n=== AI Review ===")
    print(review_code(sample))