"""Entry point for the GitHub Action."""
import logging
import os
import sys

from github_review import review_pr


def read_config() -> tuple:
    """Read and validate the PR details passed in by the workflow."""
    repo_name = os.getenv("REPO_NAME", "").strip()
    pr_number = os.getenv("PR_NUMBER", "").strip()
    if "/" not in repo_name:
        sys.exit("REPO_NAME must be set as owner/repo")
    if not pr_number.isdigit() or int(pr_number) < 1:
        sys.exit("PR_NUMBER must be a positive integer")
    if not os.getenv("GITHUB_TOKEN") or not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("GITHUB_TOKEN and ANTHROPIC_API_KEY must be set")
    return repo_name, int(pr_number)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    review_pr(*read_config())
