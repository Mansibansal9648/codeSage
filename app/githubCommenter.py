# githubCommenter.py
import requests
import os

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

def post_pr_comment(repo_full_name: str, pr_number: int, body: str):
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{pr_number}/comments"

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    data = {"body": body}

    resp = requests.post(url, json=data, headers=headers)

    return resp.status_code, resp.text
