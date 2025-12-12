import google.generativeai as genai
import os

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

MODEL = "gemini-2.5-flash"

async def analyze_pr(title, description, diff_text):
    prompt = f"""
You are a senior software engineer performing a PR review.  
Generate a high-quality, concise, professional review similar to tools like CodeGuru, SonarQube, and GitHub Advanced Security.

Your output MUST be actionable, specific, and extremely helpful.

──────────────────────────────────────────────────────────
PR Title:
{title}

PR Description:
{description}

PR Diff:
{diff_text}
──────────────────────────────────────────────────────────

# CodeSage Review Summary
_AI Suggestions Powered by CodeSage_

## Title Review
Provide:
- 1–2 issues with the title
- 1–2 suggested improved titles (VERY specific)

Format example:
**Issue:** The title is too vague.  
**Suggestion:** Use a clearer descriptive title, e.g., "Add PR Validation API for UI Workflow".

## Description Review
Provide:
- Issues with description (missing context, unclear behavior)
- Improved description example (short but meaningful)

Format example:
**Issue:** Description repeats the title and lacks API behavior details.  
**Suggestion:** Add expected request/response, motivation, and any constraints.

## Summary
Provide:
- 2–3 lines summarizing what the PR does  
- Main weaknesses or missing considerations

## Review
For EVERY issue (critical + minor), follow EXACT format:

**Issue:** <short issue> — Line <number> — <file name>  
**Suggestion:** <short actionable fix + inline code change>

RULES:
- MUST include line numbers & file names
- Keep each issue + suggestion ≤ 3–5 lines
- Include coding issues, API design issues, style issues, config issues, hygiene, naming, comments, error-handling, null checks, security, performance, tests, etc.
- No long explanations
- No complete rewrites
- Inline fixes only (e.g., `replace X with Y`)
- Not more than ~300–400 words total

Your tone: concise, senior-level, authoritative.
"""

    model = genai.GenerativeModel(MODEL)
    response = model.generate_content(prompt)
    return response.text
