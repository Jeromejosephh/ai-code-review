from knowledge_base import BM25, code_to_query, retrieve, tokenize


def ids(practices):
    return [p["id"] for p in practices]


def test_tokenize_splits_identifiers():
    # "by" is dropped as a stopword
    assert tokenize("getUserById user_name") == ["get", "user", "id", "user", "name"]


def test_fstring_feature_added():
    assert "fstring" in code_to_query('q = f"SELECT {x}"')


def test_sql_injection_retrieved_first():
    code = 'cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")'
    assert ids(retrieve(code, "security"))[0] == "SEC-01"


def test_shell_injection_retrieved():
    assert "SEC-05" in ids(retrieve("subprocess.run(cmd, shell=True)", "security"))


def test_range_len_retrieved_for_performance():
    assert "PERF-03" in ids(retrieve("for i in range(len(items)):\n    print(items[i])", "performance"))


def test_category_filter():
    assert all(p["category"] == "style" for p in retrieve("def f(list, x=[]): pass", "style"))


def test_unrelated_code_returns_nothing():
    assert retrieve("zzz qqq", "security") == []


def test_bm25_prefers_matching_document():
    index = BM25([["sql", "query"], ["file", "open"]])
    assert index.score(["sql"], 0) > index.score(["sql"], 1) == 0
