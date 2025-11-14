import google.generativeai as genai
import os

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

MODEL = "gemini-2.5-flash"

async def analyze_pr(title, description, diff_text):
    prompt = f"""
You are a senior software engineer. Review this pull request in depth.

PR Title:
{title}

PR Description:
{description}

PR Diff:
{diff_text}

### Provide:
- Code quality issues
- Naming issues
- Code smells
- Null pointer risks
- Unused imports
- Logging improvements
- Performance issues
- Security concerns
- Missing validations
- Best practice violations
- **Line number & file name wherever possible**
- **Suggestions with corrected code**

Return output in simple markdown format.
"""

    model = genai.GenerativeModel(MODEL)
    response = model.generate_content(prompt)
    return response.text
