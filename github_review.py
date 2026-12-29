"""Fetches a pull request, reviews it and posts inline comments plus a summary."""
import logging
import os

from dotenv import load_dotenv
from github import Auth, Github, GithubException

from diff_utils import build_review_input
from linter import lint_code
from synthesiser import review_with_findings

load_dotenv()
logger = logging.getLogger(__name__)

REVIEWABLE = (".py", ".js", ".ts", ".jsx", ".tsx")
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2}
AGENT_LABELS = {"security": "🔒 Security", "performance": "⚡ Performance", "style": "🧹 Style"}
MAX_INLINE_COMMENTS = 15


def get_pull(repo_name: str, pr_number: int):
    g = Github(auth=Auth.Token(os.getenv("GITHUB_TOKEN")))
    return g.get_repo(repo_name), g.get_repo(repo_name).get_pull(pr_number)


def collect_files(repo, pr) -> tuple:
    """Return (diff files, lint issues on changed Python files)."""
    files, lint_issues = [], []
    for f in pr.get_files():
        if not f.filename.endswith(REVIEWABLE) or not f.patch:
            continue
        files.append({"filename": f.filename, "patch": f.patch})
        if f.filename.endswith(".py") and f.status != "removed":
            source = repo.get_contents(f.filename, ref=pr.head.sha).decoded_content.decode("utf-8", "replace")
            lint_issues += [{"file": f.filename, **issue} for issue in lint_code(source)]
    return files, lint_issues


def build_inline_comments(agent_results: dict, lint_issues: list, commentable: dict) -> list:
    """Turn findings into GitHub review comments, keeping only lines that are in the diff."""
    candidates = []
    for role, label in AGENT_LABELS.items():
        for issue in agent_results.get(role, {}).get("issues", []):
            severity = str(issue.get("severity", "low")).lower()
            body = f"**{label} · {severity}**"
            if issue.get("practice"):
                body += f" · `{issue['practice']}`"
            body += f"\n\n{issue.get('description', '')}"
            if issue.get("fix"):
                body += f"\n\n**Fix:** {issue['fix']}"
            candidates.append((SEVERITY_ORDER.get(severity, 3), issue.get("file"), issue.get("line"), body))
    for issue in lint_issues:
        candidates.append((2, issue["file"], issue["line"], f"**🔎 Linter**\n\n{issue['message']}"))

    comments, seen = [], set()
    for _, path, line, body in sorted(candidates, key=lambda c: c[0]):
        try:
            line = int(line)
        except (TypeError, ValueError):
            continue
        if path in commentable and line in commentable[path] and (path, line, body) not in seen:
            seen.add((path, line, body))
            comments.append({"path": path, "line": line, "side": "RIGHT", "body": body})
    return comments[:MAX_INLINE_COMMENTS]


def format_summary(report: str, inline_count: int) -> str:
    return f"""## AI Code Review

{report}

---
*Reviewed by a multi-agent system (security · performance · style) with retrieval over a best-practice knowledge base. {inline_count} inline comment(s) added.*"""


def review_pr(repo_name: str, pr_number: int):
    repo, pr = get_pull(repo_name, pr_number)
    logger.info("Reviewing PR #%s in %s", pr_number, repo_name)

    files, lint_issues = collect_files(repo, pr)
    if not files:
        logger.info("No reviewable code changes found")
        return None

    review_text, commentable = build_review_input(files)
    report, agent_results = review_with_findings(review_text, lint_issues)
    comments = build_inline_comments(agent_results, lint_issues, commentable)

    try:
        pr.create_review(body=format_summary(report, len(comments)), event="COMMENT", comments=comments)
    except GithubException as e:
        # Fall back to a single comment so the review is never lost
        logger.warning("Inline review failed (%s); posting summary comment instead", e.status)
        pr.create_issue_comment(format_summary(report, 0))
    logger.info("Review posted to PR #%s with %d inline comments", pr_number, len(comments))
    return report
