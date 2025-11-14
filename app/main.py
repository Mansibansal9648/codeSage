from fastapi import FastAPI, Request
from app.prValidator import validatePr
from app.codeAnalyzer import analyze_files
from app.utils import create_html_report
import logging

logging.basicConfig(level=logging.INFO)

app = FastAPI()


@app.get("/")
def root():
    return {"message": "CodeSage PR Review Bot Running!"}


@app.post("/webhook")
async def webhook_handler(request: Request):
    payload = await request.json()

    action = payload.get("action")
    if action != "opened" and action != "synchronize":
        return {"message": "Event ignored"}

    pr = payload.get("pull_request", {})
    pr_title = pr.get("title", "")
    pr_description = pr.get("body", "")
    files_changed = payload.get("files", [])

    # Analyze file changes
    file_analysis = analyze_files(files_changed)

    # Validate PR content
    review_result = await validatePr(pr_title, pr_description, file_analysis)

    # Final HTML output
    html_output = create_html_report(review_result)

    logging.info("Review completed successfully.")

    return {"html": html_output}
