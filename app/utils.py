import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# GitHub token and OpenAI API key
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Helper function to calculate a score between 0-10
def calculate_score(issues_found, max_penalty=10):
    """
    issues_found: number of issues detected
    max_penalty: maximum points to deduct
    """
    score = max(10 - issues_found, 0)
    return score

# Helper to format feedback nicely
def format_feedback(feedback_list):
    """
    feedback_list: list of strings describing issues
    """
    return "\n".join(feedback_list) if feedback_list else "- ✅ No issues found!"
