import google.generativeai as genai
import os

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

MODEL = "gemini-2.5-flash"

async def analyze_pr(title, description, diff_text, sonar_issues):
    prompt = f"""
You are a senior software engineer performing a PR review.
Generate a high-quality, concise, professional review similar to tools like CodeGuru, SonarQube, and GitHub Advanced Security.

IMPORTANT:
- SonarCloud issues are STATIC ANALYSIS findings and MUST be treated as HIGH CONFIDENCE.
- If a Sonar issue exists, it MUST appear in the Review section.
- Do NOT contradict Sonar findings.
- Prefer Sonar issues over subjective opinions.

──────────────────────────────────────────────────────────
PR Title:
{title}

PR Description:
{description}

PR Diff:
{diff_text}

──────────────────────────────────────────────────────────
SonarCloud Findings (Authoritative):
{sonar_issues}
──────────────────────────────────────────────────────────

# CodeSage Review Summary
_AI Suggestions Powered by CodeSage_

## Title Review
Provide:
- 1–2 issues with the title
- 1–2 suggested improved titles (VERY specific)

## Description Review
Provide:
- Issues with description
- Improved description example (short but meaningful)

## Summary
Provide:
- 2–3 lines summarizing what the PR does
- Main weaknesses or missing considerations

## Review
For EVERY issue (critical + minor), follow EXACT format:

**Issue:** <short issue> — Line <number> — <file name>  
**Suggestion:** <short actionable fix + inline code change>

RULES:
- MUST include Sonar issues
- Keep each issue + suggestion ≤ 3–5 lines
- Include coding issues, API design issues, style issues, config issues, hygiene, naming, comments, error-handling, null checks, security, performance, tests, etc.
- No long explanations
- MUST include line numbers & file names
- Inline fixes only
- Not more than ~300–400 words total

Your tone: concise, senior-level, authoritative.
"""

    model = genai.GenerativeModel(MODEL)
    response = await model.generate_content_async(prompt)
    return response.text
