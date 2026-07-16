import os
from github import Github, Auth
from synthesiser import review
from dotenv import load_dotenv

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


def main():
    repo_name = os.getenv("REPO_NAME")
    pr_number = int(os.getenv("PR_NUMBER"))
    
    print(f"Reviewing PR #{pr_number} in {repo_name}")
    
    diff = get_pr_diff(repo_name, pr_number)
    
    if not diff:
        print("No reviewable code changes found")
        return
    
    print("Running multi-agent review...")
    report = review(diff)
    
    post_review_comment(repo_name, pr_number, report)


if __name__ == "__main__":
    main()