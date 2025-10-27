from fastapi import FastAPI
from dotenv import load_dotenv
import os

# ✅ Load environment variables before anything else
load_dotenv()

print("🔑 Token visible at startup:", bool(os.getenv("GITHUB_TOKEN")))

from app.githubWebhook import githubWebhook

app = FastAPI(title="CodeSage PR Review")
app.include_router(githubWebhook, prefix="/webhook")
