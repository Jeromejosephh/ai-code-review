import os
import json
from github import Github, Auth
from dotenv import load_dotenv
from synthesiser import review

load_dotenv()

def get_pr_diff(repo_name: str, pr_number: int) -> str:
    g = Github(auth=Auth.Token(os.getenv("GITHUB_TOKEN")))
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    
    diff_content = []
    for file in pr.get_files():
        if file.filename.endswith(('.py', '.js', '.ts', '.jsx', '.tsx')):
            if file.patch:
                diff_content.append(f"File: {file.filename}\n{file.patch}")
    
    return "\n\n".join(diff_content)


def post_review_comment(repo_name: str, pr_number: int, report: str):
    g = Github(auth=Auth.Token(os.getenv("GITHUB_TOKEN")))
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    
    comment = f"""## AI Code Review

{report}

---
*Reviewed by multi-agent code review system*"""
    
    pr.create_issue_comment(comment)
    print(f"Review posted to PR #{pr_number}")


def review_pr(repo_name: str, pr_number: int):
    print(f"Fetching diff for PR #{pr_number} in {repo_name}...")
    diff = get_pr_diff(repo_name, pr_number)
    
    if not diff:
        print("No reviewable code changes found")
        return
    
    print("Running multi-agent review...")
    report = review(diff)
    
    print("Posting review to GitHub...")
    post_review_comment(repo_name, pr_number, report)
    
    return report


if __name__ == "__main__":
    # Replace with your repo and a real PR number to test
    REPO = "Jeromejosephh/ai-code-review"
    PR_NUMBER = 1
    
    report = review_pr(REPO, PR_NUMBER)
    if report:
        print("\n" + "="*60)
        print("REVIEW COMPLETE")
        print("="*60)
        print(report)