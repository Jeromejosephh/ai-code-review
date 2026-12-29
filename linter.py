"""Deterministic AST checks that run before the LLM agents."""
import ast
import builtins

SHADOWABLE = {"list", "dict", "id", "input", "type", "str", "file", "max", "min", "sum", "filter", "map", "set"}


def lint_code(code: str) -> list:
    """Return a list of {"line", "message"} issues for Python source code."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [{"line": e.lineno or 1, "message": f"Syntax error: {e.msg}"}]

    issues = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not ast.get_docstring(node):
                issues.append({"line": node.lineno, "message": f"Function '{node.name}' is missing a docstring"})
            for default in node.args.defaults + node.args.kw_defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    issues.append({"line": node.lineno, "message": f"Function '{node.name}' uses a mutable default argument"})
            for arg in node.args.args + node.args.kwonlyargs:
                if arg.arg in SHADOWABLE and hasattr(builtins, arg.arg):
                    issues.append({"line": node.lineno, "message": f"Parameter '{arg.arg}' shadows a built-in"})
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append({"line": node.lineno, "message": "Bare 'except:' catches everything, including KeyboardInterrupt"})
    return sorted(issues, key=lambda i: i["line"])


if __name__ == "__main__":
    sample = """
def add(a, b):
    return a + b

def collect(item, items=[]):
    try:
        items.append(item)
    except:
        pass
    return items
"""
    for issue in lint_code(sample):
        print(f"Line {issue['line']}: {issue['message']}")
