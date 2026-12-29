# evaluate.py
# Jerome Joseph
# Runs each snippet through lint only, then the full RAG + LLM review, side by side.

from linter import lint_code
from reviewer import review_code

snippets = {
    "division by zero": """\
def calculate_average(numbers):
    total = sum(numbers)
    return total / len(numbers)

result = calculate_average([])
print(result)
""",

    "missing error handling": """\
import json

def load_config(path):
    f = open(path)
    data = json.load(f)
    f.close()
    return data

config = load_config("settings.json")
""",

    "shadowed builtin": """\
def process(list, input, id):
    result = []
    for item in list:
        if item != input:
            result.append(id(item))
    return result
""",
}

DIVIDER = "=" * 60


def run_evaluation():
    for name, code in snippets.items():
        print(f"\n{DIVIDER}")
        print(f"SNIPPET: {name}")
        print(DIVIDER)
        print(code)

        print("--- Lint Only ---")
        issues = lint_code(code)
        if issues:
            for issue in issues:
                print(f"  Line {issue['line']}: {issue['message']}")
        else:
            print("  No issues found")

        print("\n--- Full Review ---")
        review = review_code(code)
        print(review)


if __name__ == "__main__":
    run_evaluation()
