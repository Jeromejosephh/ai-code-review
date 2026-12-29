from diff_utils import annotate_patch, build_review_input

PATCH = """@@ -1,3 +1,4 @@
 import os
-x = 1
+x = 2
+y = 3
 print(x)
\\ No newline at end of file"""


def test_new_file_line_numbers():
    text, lines = annotate_patch(PATCH)
    assert lines == {1, 2, 3, 4}
    assert "    2 +x = 2" in text
    assert "      -x = 1" in text


def test_multiple_hunks():
    patch = "@@ -1,1 +1,1 @@\n-a\n+b\n@@ -10,1 +20,2 @@\n c\n+d"
    _, lines = annotate_patch(patch)
    assert lines == {1, 20, 21}


def test_build_review_input():
    text, commentable = build_review_input([{"filename": "a.py", "patch": PATCH}])
    assert text.startswith("File: a.py")
    assert commentable == {"a.py": {1, 2, 3, 4}}
