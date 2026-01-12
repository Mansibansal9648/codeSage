from fastapi import FastAPI, Request
import requests

from app.aiEngine import analyze_pr
from app.githubWebhook import post_pr_comment
from app.sonarClient import fetch_sonar_issues, fetch_pr_coverage

app = FastAPI()


@app.post("/webhook")
async def webhook_listener(request: Request):
    payload = await request.json()

    # Ignore non-PR events
    if "pull_request" not in payload:
        return {"msg": "Not a pull request event"}

    action = payload.get("action")
    if action not in ["opened", "synchronize", "edited", "reopened"]:
        return {"msg": f"Ignoring action {action}"}

    # PR details
    pr = payload["pull_request"]
    pr_number = payload["number"]
    repo_full_name = payload["repository"]["full_name"]

    title = pr["title"]
    description = pr.get("body", "")
    diff_url = pr["diff_url"]

    # Fetch PR diff
    diff_response = requests.get(diff_url)
    diff_response.raise_for_status()
    diff_text = diff_response.text

    # 🔹 Fetch SonarCloud data (PR-aware)
    sonar_issues = fetch_sonar_issues(pr_number)
    coverage_gaps = fetch_pr_coverage(pr_number)

    # 🔹 Ask Gemini for combined review
    review_text = await analyze_pr(
        title=title,
        description=description,
        diff_text=diff_text,
        sonar_issues=sonar_issues,
        coverage_gaps=coverage_gaps
    )

    # 🔹 Post comment back to GitHub PR
    post_pr_comment(
        repo_full_name=repo_full_name,
        pr_number=pr_number,
        review_text=review_text
    )

    return {"msg": "AI PR review posted successfully"}
