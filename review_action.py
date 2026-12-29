"""Entry point for the GitHub Action."""
import logging
import os

from github_review import review_pr

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    review_pr(os.environ["REPO_NAME"], int(os.environ["PR_NUMBER"]))
