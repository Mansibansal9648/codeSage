import google.generativeai as genai
import os

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

MODEL = "gemini-2.5-flash"


async def analyze_pr(title, description, diff_text, sonar_issues, coverage_gaps):
    sonar_section = ""
    for i in sonar_issues:
        sonar_section += f"""
**Issue:** {i['message']} — Line {i['line']} — {i['file']}
**Suggestion:** Fix Sonar {i['severity'].lower()} issue by refactoring or adding validation.
"""

    coverage_section = ""
    for c in coverage_gaps:
        coverage_section += f"""
**Issue:** Insufficient test coverage — {c['file']}
**Details:** {c['uncovered']} lines are not covered by tests (coverage: {c['coverage']}%).
**Suggestion:** Add unit tests for recently changed methods in this file.
"""

    prompt = f"""
You are a senior software engineer performing a PR review.
Generate a high-quality, concise, professional review similar to tools like CodeGuru, SonarQube, and GitHub Advanced Security.

IMPORTANT:
- SonarCloud issues are STATIC ANALYSIS findings and MUST be treated as HIGH CONFIDENCE.
- If a Sonar issue exists, it MUST appear in the Review section.
- Do NOT contradict Sonar findings.
- Prefer Sonar issues over subjective opinions.

Coverage Rules:
- SonarCloud does NOT provide exact line numbers for uncovered code.
- For coverage issues, include file name, uncovered line count, and affected methods inferred from PR diff.
- Line numbers are REQUIRED for Sonar issues, OPTIONAL for coverage issues.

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
{sonar_section}
{coverage_section}

Rules:
- MUST include Sonar issues
- MUST include coverage issues
- Keep each issue + suggestion ≤ 3–5 lines
- Include coding issues, API design issues, style issues, config issues, hygiene, naming, comments, error-handling, null checks, security, performance, tests, etc.
- No long explanations
- MUST include line numbers & file names
- Inline fixes only
- Not more than ~200–300 words total

Your tone: concise, senior-level, authoritative.
"""

    model = genai.GenerativeModel(MODEL)
    response = model.generate_content(prompt)
    return response.text
