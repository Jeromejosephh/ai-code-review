import ast
import sys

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

if __name__ == "__main__":
    sample = """
def add(a, b):
    return a + b

def multiply(a, b):
    return a * b
"""
    issues = lint_code(sample)
    for issue in issues:
        print(issue)
