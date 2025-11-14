from fastapi import FastAPI, Request
import requests
from app.aiEngine import analyze_pr
from app.githubWebhook import post_pr_comment

app = FastAPI()

@app.post("/webhook")
async def webhook_listener(request: Request):
    payload = await request.json()
    print("Webhook Payload:", payload)

    if "pull_request" not in payload:
        return {"msg": "Not a pull request event"}

    action = payload.get("action")

    # Only trigger review when PR is opened or updated
    if action not in ["opened", "synchronize", "edited", "reopened"]:
        return {"msg": f"Ignoring action {action}"}

    repo_full_name = payload["repository"]["full_name"]
    pr_number = payload["number"]
    pr = payload["pull_request"]

    title = pr["title"]
    description = pr.get("body", "")
    patch_url = pr["patch_url"]

    # Get PR diff
    diff_text = requests.get(patch_url).text

    # Ask Gemini for review
    review_text = await analyze_pr(title, description, diff_text)

    # Post comment back to GitHub
    post_pr_comment(repo_full_name, pr_number, review_text)

    return {"msg": "Review posted successfully"}
