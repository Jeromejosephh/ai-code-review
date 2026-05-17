BEST_PRACTICES = [
    "Always handle division by zero in mathematical operations",
    "Validate function inputs before processing to prevent unexpected errors",
    "Use specific exception types instead of bare except clauses",
    "Avoid shadowing Python built-in names like id, list, dict, type",
    "Add type hints to function signatures for better code clarity",
    "Write docstrings for all public functions and classes",
    "Use .get() method for dictionary lookups to avoid KeyError",
    "Avoid mutable default arguments in function definitions",
    "Close file handles using context managers (with statement)",
    "Never store sensitive data like passwords or API keys in source code",
    "Validate and sanitise all user inputs before use",
    "Use constants instead of magic numbers in code",
    "Keep functions small and focused on a single responsibility",
    "Avoid deeply nested code - refactor using early returns",
    "Use meaningful variable names that describe their purpose",
]

def retrieve_relevant_practices(code: str) -> list:
    relevant = []
    code_lower = code.lower()
    
    checks = [
        (["/ ", "/b", "divide", "division"], BEST_PRACTICES[0]),
        (["def ", "function", "param"], BEST_PRACTICES[1]),
        (["except", "try", "error"], BEST_PRACTICES[2]),
        (["(id", " id,", " id)", "list(", "dict("], BEST_PRACTICES[3]),
        (["->", ": str", ": int", ": float", ": bool"], BEST_PRACTICES[4]),
        (["def ", '"""', "'''"], BEST_PRACTICES[5]),
        (["[\"", "['", ".keys(", ".values(", ".items("], BEST_PRACTICES[6]),
        (["=[]", "={}", "= []", "= {}", "=list()"], BEST_PRACTICES[7]),
        (["open(", "with open", ".read(", ".write("], BEST_PRACTICES[8]),
        (["password", "secret", "api_key", "token"], BEST_PRACTICES[9]),
        (["input(", "request", "user_input"], BEST_PRACTICES[10]),
        (["0.5", "100", "1000", "3.14"], BEST_PRACTICES[11]),
    ]
    
    for keywords, practice in checks:
        if any(kw in code_lower for kw in keywords):
            if practice not in relevant:
                relevant.append(practice)
    
    return relevant[:5]
