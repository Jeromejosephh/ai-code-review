from linter import lint_code


def messages(code):
    return [i["message"] for i in lint_code(code)]


def test_missing_docstring():
    assert any("missing a docstring" in m for m in messages("def f():\n    return 1\n"))


def test_documented_function_is_clean():
    assert lint_code('def f():\n    """Doc."""\n    return 1\n') == []


def test_mutable_default_and_bare_except():
    code = 'def f(x=[]):\n    """Doc."""\n    try:\n        x.append(1)\n    except:\n        pass\n'
    found = messages(code)
    assert any("mutable default" in m for m in found)
    assert any("Bare 'except:'" in m for m in found)


def test_shadowed_builtin_has_line_number():
    issues = lint_code('\n\ndef f(list):\n    """Doc."""\n    return list\n')
    assert issues == [{"line": 3, "message": "Parameter 'list' shadows a built-in"}]


def test_syntax_error_reported():
    assert lint_code("def f(:\n")[0]["message"].startswith("Syntax error")
