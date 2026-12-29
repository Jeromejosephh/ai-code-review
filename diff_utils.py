"""Helpers for turning GitHub patches into line-numbered review input."""
import re

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def annotate_patch(patch: str) -> tuple:
    """Prefix each line with its line number in the new file.

    Returns (annotated_text, commentable_lines). Added and context lines can
    take inline review comments; removed lines have no new-file number.
    """
    out, commentable = [], set()
    new_line = None
    for raw in patch.splitlines():
        m = HUNK.match(raw)
        if m:
            new_line = int(m.group(1))
            out.append(raw)
            continue
        if new_line is None:
            continue
        if raw.startswith("-"):
            out.append(f"{'':>5} {raw}")
        elif raw.startswith("\\"):
            continue  # "\ No newline at end of file"
        else:
            out.append(f"{new_line:>5} {raw}")
            commentable.add(new_line)
            new_line += 1
    return "\n".join(out), commentable


def build_review_input(files: list) -> tuple:
    """files: [{"filename", "patch"}]. Returns (review_text, {filename: commentable_lines})."""
    sections, commentable = [], {}
    for f in files:
        text, lines = annotate_patch(f["patch"])
        sections.append(f"File: {f['filename']}\n{text}")
        commentable[f["filename"]] = lines
    return "\n\n".join(sections), commentable
