"""Retrieval over the best-practice knowledge base (the R in RAG).

Each practice in knowledge/best_practices.json is indexed with BM25.
Code is turned into a search query by splitting identifiers
(snake_case, camelCase) and adding a few code-pattern features,
so `cursor.execute(f"SELECT ...")` retrieves the SQL injection practice.
"""
import json
import math
import re
from collections import Counter
from pathlib import Path

KB_PATH = Path(__file__).parent / "knowledge" / "best_practices.json"

STOPWORDS = {"the", "a", "an", "and", "or", "of", "to", "in", "is", "it", "be", "for",
             "on", "with", "as", "at", "by", "this", "that", "self", "return", "def",
             "import", "from", "true", "false", "none", "not", "if", "else"}

# Code patterns that are hard to spot from identifiers alone
FEATURES = [
    (re.compile(r"""\bf["']"""), "fstring"),
    (re.compile(r"\bexcept\s*:"), "except bare"),
    (re.compile(r"def \w+\([^)]*=\s*(\[\]|\{\})"), "default mutable list dict"),
    (re.compile(r"range\(\s*len\("), "range len index"),
    (re.compile(r"\+=\s*[\"']|\+=\s*str\("), "concat string"),
    (re.compile(r"shell\s*=\s*True"), "shell subprocess"),
    (re.compile(r"verify\s*=\s*False"), "verify ssl"),
    (re.compile(r"/\s*len\("), "division divide zero"),
]


def tokenize(text: str) -> list:
    """Split text or code into lowercase search terms."""
    terms = []
    for word in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text):
        # camelCase -> camel Case, then split on underscores
        parts = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", word).replace("_", " ").split()
        terms.extend(p.lower() for p in parts)
    return [t for t in terms if len(t) > 1 and t not in STOPWORDS]


def code_to_query(code: str) -> list:
    query = tokenize(code)
    for pattern, feature in FEATURES:
        if pattern.search(code):
            query.extend(feature.split())
    return query


class BM25:
    """Okapi BM25 ranking, written out so the scoring is easy to follow."""

    def __init__(self, documents: list, k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.docs = [Counter(doc) for doc in documents]
        self.lengths = [len(doc) for doc in documents]
        self.avg_len = sum(self.lengths) / max(len(documents), 1)
        n = len(documents)
        doc_freq = Counter(term for doc in self.docs for term in doc)
        self.idf = {t: math.log(1 + (n - df + 0.5) / (df + 0.5)) for t, df in doc_freq.items()}

    def score(self, query: list, index: int) -> float:
        doc, length = self.docs[index], self.lengths[index]
        total = 0.0
        for term in set(query):
            tf = doc.get(term, 0)
            if not tf:
                continue
            norm = tf + self.k1 * (1 - self.b + self.b * length / self.avg_len)
            total += self.idf[term] * tf * (self.k1 + 1) / norm
        return total


def load_practices() -> list:
    with open(KB_PATH, encoding="utf-8") as f:
        return json.load(f)


PRACTICES = load_practices()
# Tags are weighted twice so they count more than wording in the guidance text
_INDEX = BM25([tokenize(p["title"] + " " + p["guidance"]) + tokenize(" ".join(p["tags"])) * 2
               for p in PRACTICES])


def retrieve(code: str, category: str = None, k: int = 4) -> list:
    """Return the k most relevant practices for the code, optionally for one category."""
    query = code_to_query(code)
    scored = []
    for i, practice in enumerate(PRACTICES):
        if category and practice["category"] != category:
            continue
        s = _INDEX.score(query, i)
        if s > 0:
            scored.append((s, practice))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [p for _, p in scored[:k]]


def format_practices(practices: list) -> str:
    return "\n".join(f"- [{p['id']}] {p['title']}: {p['guidance']}" for p in practices)


def retrieve_relevant_practices(code: str) -> list:
    """Kept for reviewer.py: top practices across all categories as plain strings."""
    return [f"{p['title']}: {p['guidance']}" for p in retrieve(code, k=5)]
