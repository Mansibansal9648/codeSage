import requests
import os

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

def post_pr_comment(repo_full_name, pr_number, review_text):
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{pr_number}/comments"
    
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }
    
    data = {"body": review_text}

    print("Posting review comment to GitHub…")
    resp = requests.post(url, json=data, headers=headers)
    print("GitHub Response:", resp.status_code, resp.text)

    return resp.status_code
