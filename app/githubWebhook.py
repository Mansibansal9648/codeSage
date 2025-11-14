from fastapi import APIRouter, Request
import requests
import os
from aiEngine import ai_review
from utils import create_html_report

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

if not GITHUB_TOKEN:
    print("⚠️ WARNING: GITHUB_TOKEN missing!")

githubWebhook = APIRouter()


@githubWebhook.post("/")
async def handle_webhook(request: Request):
    payload = await request.json()

    event = request.headers.get("X-GitHub-Event")

    # Only interested in PR events
    if event != "pull_request":
        return {"status": "ignored", "reason": "not a PR event"}

    action = payload.get("action")
    if action not in ["opened", "synchronize", "edited"]:
        return {"status": "ignored", "reason": f"action={action}"}

    pr = payload["pull_request"]

    pr_title = pr["title"]
    pr_description = pr["body"] or ""
    files_url = pr["url"] + "/files"

    changed_files = fetch_changed_files(files_url)

    ai_result = ai_review(
        pr_title=pr_title,
        pr_description=pr_description,
        changed_files=changed_files
    )

    html = create_html_report(ai_result)

    return {
        "status": "ok",
        "ai_result": ai_result,
        "html": html
    }


# ---------------------------------------------------------
# Fetch changed file diffs from GitHub API
# ---------------------------------------------------------
def fetch_changed_files(files_url):
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {GITHUB_TOKEN}"
    }

    response = requests.get(files_url, headers=headers)

    if response.status_code != 200:
        print("❌ GitHub API failed:", response.text)
        return []

    result = []

    for f in response.json():
        filename = f["filename"]
        patch = f.get("patch") or ""    # unified diff

        result.append({
            "filename": filename,
            "diff": patch
        })

    return result
