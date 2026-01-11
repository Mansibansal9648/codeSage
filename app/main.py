from fastapi import FastAPI, Request
import requests

from app.aiEngine import analyze_pr
from app.githubWebhook import post_pr_comment
from app.sonarClient import fetch_sonar_issues

app = FastAPI()

@app.post("/webhook")
async def webhook_listener(request: Request):
    payload = await request.json()

    if "pull_request" not in payload:
        return {"msg": "Not a PR event"}

    action = payload.get("action")
    if action not in ["opened", "synchronize", "edited", "reopened"]:
        return {"msg": "Ignored action"}

    pr = payload["pull_request"]
    repo_full_name = payload["repository"]["full_name"]
    pr_number = payload["number"]

    title = pr["title"]
    description = pr.get("body", "")
    patch_url = pr["patch_url"]

    # 1️⃣ Fetch PR diff
    diff_text = requests.get(patch_url).text

    # 2️⃣ Fetch Sonar issues
    sonar_issues = fetch_sonar_issues(pr_number)

    # 3️⃣ Ask Gemini for combined review
    review_text = await analyze_pr(
        title=title,
        description=description,
        diff_text=diff_text,
        sonar_issues=sonar_issues
    )

    # 4️⃣ Post review comment
    post_pr_comment(repo_full_name, pr_number, review_text)

    return {"msg": "AI review with Sonar posted"}
