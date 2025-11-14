# import os
# import json
# import logging
# import re
# from typing import Optional, Dict, Any

# # Configure logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # Try to import Google Generative AI (Gemini) client
# GEMINI_CLIENT = None
# USE_GEMINI = False
# try:
#     import google.generativeai as genai  # type: ignore
#     GEMINI_CLIENT = genai
#     # Prefer GOOGLE_API_KEY for simple setups, otherwise rely on ADC via
#     # GOOGLE_APPLICATION_CREDENTIALS or default credentials.
#     GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
#     if GOOGLE_API_KEY:
#         try:
#             GEMINI_CLIENT.configure(api_key=GOOGLE_API_KEY)
#             USE_GEMINI = True
#             logger.info("Configured Gemini client with GOOGLE_API_KEY")
#         except Exception as e:
#             logger.warning(f"Failed to configure Gemini with GOOGLE_API_KEY: {e}")
#     else:
#         # If no API key, assume application default credentials are available
#         # The library will pick those up automatically in many environments.
#         try:
#             USE_GEMINI = True
#             logger.info("Gemini client available; will rely on application default credentials if set")
#         except Exception as e:
#             USE_GEMINI = False
# except Exception as e:
#     logger.info("google.generativeai package not available; Gemini support disabled")

# # Preferred Gemini/chat models (order of preference)
# GEMINI_MODELS = ["gemini-2.5-flash","gemini-2.5-flash-lite","gemini-1.5-flash-latest", "gemini-1.5-pro-latest"]

# def select_gemini_model() -> str:
#     """Select a Gemini model to use. We don't attempt to query model availability here
#     because that API surface can vary by client version; instead pick the first
#     preferred model and let the client return a clear error if it isn't available.
#     """
#     return GEMINI_MODELS[0]

# def send_chat_with_gemini(messages: list, model: Optional[str] = None, temperature: float = 0.3, max_output_tokens: int = 1024) -> str:
#     """Send a chat request to Gemini and return plain text content.

#     This function contains multiple extraction strategies to be resilient against
#     minor client-version differences in the response shape.
#     """
#     if not USE_GEMINI or GEMINI_CLIENT is None:
#         raise RuntimeError("Gemini client not configured. Set GOOGLE_API_KEY or application credentials and install google-generativeai package.")

#     model_name = model or select_gemini_model()
#     try:
#         # Use the GenerativeModel interface (official Gemini Python client)
#         generative_model = GEMINI_CLIENT.GenerativeModel(model_name)
#         # Convert messages to Gemini's content format
#         # Gemini expects a list of dicts with 'role' and 'parts' (each part is a dict with 'text')
#         contents = []
#         for m in messages:
#             role = m.get("author") or m.get("role") or "user"
#             text = m.get("content", "")
#             contents.append({"role": role, "parts": [{"text": text}]})

#         # For single-turn, just send the last user message (Gemini API is not fully chat-like yet)
#         # We'll concatenate all messages for context
#         prompt_text = "\n\n".join([m.get("content", "") for m in messages])
#         response = generative_model.generate_content(prompt_text, generation_config={"temperature": temperature, "max_output_tokens": max_output_tokens})

#         # Extract the text from the response
#         if hasattr(response, "text"):
#             return response.text
#         # Some versions: response.candidates[0].content.parts[0].text
#         if hasattr(response, "candidates"):
#             cand = response.candidates[0]
#             if hasattr(cand, "content") and hasattr(cand.content, "parts"):
#                 parts = cand.content.parts
#                 if parts and hasattr(parts[0], "text"):
#                     return parts[0].text
#         # Fallback
#         return str(response)
#     except Exception as e:
#         raise RuntimeError(f"Gemini request failed: {str(e)}")

# def analyze_code_changes(files_content):
#     """Analyze code changes and suggest improvements"""
#     try:
#         prompt = {
#             "role": "system",
#             "content": """You are a senior code reviewer. Analyze the code changes and provide specific, actionable feedback in JSON format with these sections:
# {
#     "code_quality": {
#         "issues": [
#             {
#                 "file": "filename",
#                 "line": "line_number",
#                 "issue": "description",
#                 "severity": "high/medium/low",
#                 "suggestion": "how to fix"
#             }
#         ]
#     },
#     "naming_violations": [
#         {
#             "file": "filename",
#             "line": "line_number",
#             "current_name": "current",
#             "suggested_name": "suggestion",
#             "reason": "explanation"
#         }
#     ],
#     "missing_tests": [
#         {
#             "component": "name",
#             "coverage_gap": "what needs testing",
#             "test_suggestion": "example test case"
#         }
#     ],
#     "security_issues": [
#         {
#             "file": "filename",
#             "line": "line_number",
#             "issue": "description",
#             "severity": "high/medium/low",
#             "mitigation": "how to fix"
#         }
#     ],
#     "performance_concerns": [
#         {
#             "file": "filename",
#             "line": "line_number",
#             "issue": "description",
#             "impact": "high/medium/low",
#             "optimization": "suggestion"
#         }
#     ]
# }"""
#         }

#         code_prompt = {
#             "role": "user",
#             "content": f"Review these code changes providing detailed, specific feedback with exact line numbers and clear suggestions:\n{json.dumps(files_content, indent=2)}"
#         }

#         messages = [
#             {"author": "system", "content": prompt["content"]},
#             {"author": "user", "content": code_prompt["content"]}
#         ]

#         # Send to Gemini (will raise a clear RuntimeError if Gemini isn't configured)
#         text = send_chat_with_gemini(messages, model=select_gemini_model(), temperature=0.3, max_output_tokens=2000)
#         # Try to parse JSON. Gemini often returns plain text; we request JSON but
#         # must be defensive: attempt direct json.loads, then try to extract a JSON
#         # object substring, else return an error object with the raw text for
#         # debugging.
#         try:
#             return json.loads(text)
#         except Exception as e:
#             # try to find a JSON object in the text
#             m = re.search(r"\{[\s\S]*\}", text)
#             if m:
#                 try:
#                     return json.loads(m.group(0))
#                 except Exception:
#                     pass
#             # couldn't parse JSON
#             return {"error": "json_decode_error", "exception": str(e), "raw": text}
#     except Exception as e:
#         return {
#             "error": str(e),
#             "note": "Gemini unavailable or request failed"
#         }

# def suggest_pr_title(files_content, require_gemini: bool = False):
#     """Generate appropriate PR title based on code changes.

#     Returns a dict: {"title": str, "source": "gemini"|"fallback", "error": Optional[str]}
#     """
#     try:
#         prompt = {
#             "role": "system",
#             "content": """You are a PR title generator. Generate a title following these STRICT rules:

# 1. Use conventional commit format with appropriate prefix:
#    - feat: new features
#    - fix: bug fixes
#    - docs: documentation
#    - style: formatting
#    - refactor: code refactoring
#    - test: adding tests
#    - chore: maintenance

# 2. Title format must be: <type>(<scope>): <short description>
#    Example: feat(auth): implement OAuth login system

# 3. Rules:
#    - Use present tense ("add" not "added")
#    - No period at end
#    - Keep under 72 characters
#    - Be specific but concise
#    - Include scope in parentheses
#    - Start description with lowercase

# Return only the title, no explanation."""
#         }

#         user_prompt = f"Generate PR title for these changes:\n{json.dumps(files_content, indent=2)}"
#         messages = [
#             {"author": "system", "content": prompt["content"]},
#             {"author": "user", "content": user_prompt}
#         ]

#         title = send_chat_with_gemini(messages, model=select_gemini_model(), temperature=0.3, max_output_tokens=60).strip()

#         # Basic validation of conventional commit prefix
#         if not any(title.startswith(prefix) for prefix in ["feat", "fix", "docs", "style", "refactor", "test", "chore"]):
#             # Still return the model result but mark as gemini; caller may choose to use it or fallback
#             return {"title": title, "source": "gemini", "warning": "title_does_not_follow_conventional_commit"}

#         return {"title": title, "source": "gemini"}
#     except Exception as e:
#         if require_gemini:
#             # Propagate the error when caller requires Gemini-only results
#             raise
#         # Fallback to local heuristic
#         fallback = local_fallback_review(files_content)
#         return {"title": fallback.get("title_suggestion", ""), "source": "fallback", "error": str(e)}

# def generate_pr_description(files_content, analysis_results, require_gemini: bool = False):
#         """Generate detailed PR description based on code changes.

#         Returns a dict: {"description": str, "source": "gemini"|"fallback", "error": Optional[str]}
#         """
#         try:
#                 prompt = {
#                         "role": "system",
#                         "content": """Generate a comprehensive PR description in this EXACT format:

# ### 🎯 Purpose
# [One-line summary of the main goal]

# ### 📝 Changes Overview
# - [Bullet points of main changes]

# ### 🔧 Technical Details
# - Files Modified:
#     - [filename]: [what changed]
# - Implementation Details:
#     - [Key technical decisions]
#     - [Architecture changes]

# ### 🧪 Testing
# - [ ] Unit Tests Added:
#     - [test description]
# - [ ] Integration Tests:
#     - [test description]
# - Manual Testing Steps:
#     1. [step 1]
#     2. [step 2]

# ### ⚠️ Breaking Changes
# - [List any breaking changes]
# - [Migration steps if needed]

# ### 📦 Dependencies
# - Added: [new dependencies]
# - Updated: [updated versions]

# ### 🔍 Code Quality
# [Summary of analysis findings with specific improvements made]"""
#                 }

#                 user_prompt = f"Generate detailed PR description based on:\nChanges: {json.dumps(files_content, indent=2)}\nAnalysis: {json.dumps(analysis_results, indent=2)}"
#                 messages = [
#                         {"author": "system", "content": prompt["content"]},
#                         {"author": "user", "content": user_prompt}
#                 ]

#                 description = send_chat_with_gemini(messages, model=select_gemini_model(), temperature=0.3, max_output_tokens=1000).strip()

#                 # Validate description format
#                 required_sections = ["Purpose", "Changes Overview", "Technical Details", "Testing"]
#                 if not all(section in description for section in required_sections):
#                         # still return result but mark warning
#                         return {"description": description, "source": "gemini", "warning": "missing_expected_sections"}

#                 return {"description": description, "source": "gemini"}
#         except Exception as e:
#             if require_gemini:
#                 raise
#             # Fallback description from local heuristic
#             fallback = local_fallback_review(files_content)
#             return {"description": fallback.get("description_suggestion", fallback.get("description", "")), "source": "fallback", "error": str(e)}

# def create_fallback_review(error_msg: str, title: str = "", description: str = "") -> Dict[str, Any]:
#     """Create a fallback review response when AI analysis fails"""
#     return {
#         "scores": {
#             "title": 5 if title else 0,
#             "description": 5 if description and len(description) > 50 else 0,
#             "code_quality": 0,
#             "overall": 0
#         },
#         "error": error_msg,
#         "title_suggestion": "ERROR: Unable to generate title due to API issues",
#         "description_suggestion": "ERROR: Unable to generate description due to API issues",
#         "summary": f"""
#     🚨 Review Generation Error

#     We encountered an error while generating the review:
#     {error_msg}

#     Please check:
#     1. Your Google Gemini credentials (set GOOGLE_API_KEY or GOOGLE_APPLICATION_CREDENTIALS)
#     2. Credentials permissions and quota
#     3. Network connectivity
#     4. Model availability

#     Current Review State:
#     - Title: {'✅ Present' if title else '❌ Missing'}
#     - Description: {'✅ Present' if description else '❌ Missing'}
#     - Code Analysis: ❌ Failed
#     """
#     }

# def local_fallback_review(files_content: Dict[str, str], title: str = "", description: str = "") -> Dict[str, Any]:
#     """Deterministic local review generator when Gemini is not available.

#     Uses simple heuristics to produce structured feedback: missing tests, basic
#     lint-like issues, title/description suggestions. This is intentionally
#     conservative and deterministic so tests can rely on the output.
#     """
#     issues = []
#     missing_tests = []
#     performance = []
#     security = []

#     for path, content in files_content.items():
#         # Detect missing tests for frontend files
#         if path.startswith("frontend/src/") and path.endswith(('.js', '.jsx', '.ts', '.tsx')):
#             # expected test path convention: same file under __tests__ or .test.js
#             test_path1 = path.replace('src/', 'src/__tests__/') + '.test'
#             test_path2 = path.replace('.js', '.test.js')
#             # simple heuristic: if no key matches the test paths, mark missing
#             if not any(tp in files_content for tp in (test_path1, test_path2)):
#                 missing_tests.append({
#                     "component": path,
#                     "coverage_gap": "no unit tests detected",
#                     "test_suggestion": f"Add unit tests for {path}, e.g. render and event tests for user interactions"
#                 })

#         # Simple lint heuristics
#         if 'console.log(' in content:
#             pos = content.find('console.log(')
#             line = content.count('\n', 0, pos) + 1
#             issues.append({"file": path, "line": line, "issue": "console.log present", "severity": "low", "suggestion": "Remove console.logs or guard them behind debug flags"})

#         if '==' in content and '===' not in content:
#             pos = content.find('==')
#             line = content.count('\n', 0, pos) + 1
#             issues.append({"file": path, "line": line, "issue": "Use === instead of ==", "severity": "medium", "suggestion": "Use strict equality to avoid type coercion"})

#         if 'var ' in content:
#             pos = content.find('var ')
#             line = content.count('\n', 0, pos) + 1
#             issues.append({"file": path, "line": line, "issue": "Use let/const instead of var", "severity": "low", "suggestion": "Prefer let/const for block scoping"})

#         # Very small security/perf heuristics
#         if 'eval(' in content:
#             pos = content.find('eval(')
#             line = content.count('\n', 0, pos) + 1
#             security.append({"file": path, "line": line, "issue": "Use of eval()", "severity": "high", "mitigation": "Avoid eval, parse/validate input and use safer alternatives"})

#         if 'for (' in content and '.map(' in content:
#             # no-op: example placeholder for perf detection
#             pass

#     # Title suggestion heuristic
#     suggested_title = title
#     if not title or not any(title.startswith(prefix) for prefix in ["feat", "fix", "docs", "style", "refactor", "test", "chore"]):
#         # derive short scope from files changed
#         scopes = set()
#         for p in files_content.keys():
#             parts = p.split('/')
#             if len(parts) >= 3:
#                 scopes.add(parts[1])
#         scope = ','.join(sorted(list(scopes))) if scopes else 'repo'
#         # pick a verb based on heuristics
#         verb = 'feat' if any('Login' in p or 'login' in p.lower() for p in files_content.keys()) else 'chore'
#         suggested_title = f"{verb}({scope}): add/update {', '.join([p.split('/')[-1] for p in list(files_content.keys())[:2]])}"[:72]

#     # Description suggestion
#     suggested_description = description
#     if not description or len(description) < 50:
#         suggested_description = "This PR contains changes to the following files:\n"
#         for p in files_content.keys():
#             suggested_description += f"- {p}\n"
#         suggested_description += "\nIncludes basic fixes and enhancements. Add unit tests for frontend components listed above."

#     code_score = 10
#     code_score -= min(6, len(issues))

#     review = {
#         "scores": {
#             "title": 5 if suggested_title else 0,
#             "description": 7 if suggested_description and len(suggested_description) > 80 else 4,
#             "code_quality": max(0, code_score),
#             "overall": round(((5 if suggested_title else 0) + (7 if suggested_description and len(suggested_description) > 80 else 4) + max(0, code_score)) / 3, 1)
#         },
#         "error": "Gemini not configured; using local deterministic fallback",
#         "title_suggestion": suggested_title,
#         "description_suggestion": suggested_description,
#         "code_analysis": {
#             "code_quality": {"issues": issues},
#             "missing_tests": missing_tests,
#             "security_issues": security,
#             "performance_concerns": performance
#         },
#         "summary": "Local fallback review generated. Install and configure Gemini for richer feedback."
#     }

#     return review

# def ai_review(title, description, files_content, require_gemini: bool = False):
#     """Main function to perform AI review"""
#     # If callers require Gemini-only behavior, don't use the fallback; return explicit error instead
#     if require_gemini and (not USE_GEMINI):
#         return {
#             "error": "Gemini not configured or unavailable and require_gemini=True",
#             "scores": {"overall": 0},
#             "title": title,
#             "description": description,
#             "files": list(files_content.keys()),
#             "source": "gemini-unavailable"
#         }

#     if not USE_GEMINI and not require_gemini:
#         # Use the local deterministic fallback so callers still get usable output
#         fb = local_fallback_review(files_content, title=title or "", description=description or "")
#         fb["source"] = "fallback"
#         return fb
    
#     try:
#         # Analyze code changes
#         analysis = analyze_code_changes(files_content)
#         if isinstance(analysis, dict) and "error" in analysis:
#             # Log the model error and raw response (truncated)
#             raw = analysis.get("raw", "")
#             logger.warning(f"Code analysis failed: {analysis.get('exception', analysis.get('error'))} | raw_response_snippet={raw[:1000]!s}")
#             # Use the deterministic local fallback but attach the model output for debugging
#             fallback = local_fallback_review(files_content, title=title or "", description=description or "")
#             fallback.setdefault("code_analysis", {})
#             fallback["code_analysis"]["model_raw_response"] = raw
#             fallback["code_analysis"]["model_error"] = analysis.get("exception", analysis.get("error"))
#             # return structured dict (not a JSON string) so callers can inspect fields
#             fallback["source"] = "fallback"
#             return fallback
#         # Generate suggested title (prefer Gemini)
#         title_result = suggest_pr_title(files_content, require_gemini=require_gemini)
#         suggested_title = title_result.get("title") if isinstance(title_result, dict) else title_result
#         title_source = title_result.get("source") if isinstance(title_result, dict) else ("gemini" if USE_GEMINI else "fallback")

#         title_score = 10
#         if title:
#             if not any(title.startswith(prefix) for prefix in ["feat", "fix", "docs", "style", "refactor", "test", "chore"]):
#                 title_score = 5

#         # Generate or enhance description
#         description_score = 10
#         description_feedback = "✅ Description is detailed and well-structured"
#         description_source = None
#         if not description or len(description) < 100:
#             desc_result = generate_pr_description(files_content, analysis, require_gemini=require_gemini)
#             if isinstance(desc_result, dict):
#                 description = desc_result.get("description")
#                 description_source = desc_result.get("source")
#                 if desc_result.get("error"):
#                     description_score = 5
#                     description_feedback = "⚠️ Description generation had issues; using fallback/enhanced text"
#                 elif desc_result.get("warning"):
#                     description_score = 7
#                     description_feedback = "⚠️ Description missing some expected sections"
#                 else:
#                     description_score = 10
#                     description_feedback = "✅ Description generated by Gemini"
#             else:
#                 description = desc_result
#                 description_score = 5
#                 description_feedback = "⚠️ Description needs more detail"
#         else:
#             description_source = "user_provided"

#         # Calculate code quality score
#         code_score = 10
#         if 'code_quality' in analysis:
#             issues = len(analysis['code_quality'].get('issues', []))
#             if issues > 0:
#                 code_score = max(2, 10 - issues)

#         # Format the final review with emojis and detailed feedback
#         review = {
#             "scores": {
#                 "title": title_score,
#                 "description": description_score,
#                 "code_quality": code_score,
#                 "overall": round((title_score + description_score + code_score) / 3, 1)
#             },
#             "title_suggestion": suggested_title,
#             "title_suggestion_source": title_source,
#             "description_suggestion": description,
#             "description_suggestion_source": description_source or ("user_provided" if description else "gemini"),
#             "code_analysis": analysis,
#             "summary": f"""
# 🤖 CodeSage Review Summary

# 🧾 PR Title & Description: {(title_score + description_score) // 2}/10

# {f'⚠️ PR title does not follow convention. Suggested: `{suggested_title}`' if title_score < 10 else '✅ PR title follows convention'}
# {description_feedback}

# 💻 Code Quality: {code_score}/10

# {"📝 Test Coverage Issues:" if 'missing_tests' in analysis else "✅ Test coverage looks good"}
# {chr(10).join([f"Missing tests for: {test['component']}" for test in analysis.get('missing_tests', [])])}

# {"🔍 Linting Issues:" if 'code_quality' in analysis and analysis['code_quality'].get('issues', []) else "✅ No linting issues found"}
# {chr(10).join([f"- {issue['file']} L{issue['line']}: {issue['issue']}" for issue in analysis.get('code_quality', {}).get('issues', [])])}

# {"⚡ Performance Concerns:" if 'performance_concerns' in analysis and analysis['performance_concerns'] else ""}
# {chr(10).join([f"- {issue['file']} L{issue['line']}: {issue['issue']}" for issue in analysis.get('performance_concerns', [])])}

# {"🔒 Security Issues:" if 'security_issues' in analysis and analysis['security_issues'] else ""}
# {chr(10).join([f"- {issue['file']} L{issue['line']}: {issue['issue']} (Severity: {issue['severity']})" for issue in analysis.get('security_issues', [])])}

# 🧠 AI Suggestions:"""
#         }
#         # Top-level source reflects where the main content came from; if any fallback was used mark accordingly
#         review_source = "gemini"
#         if title_source == "fallback" or description_source == "fallback":
#             review_source = "partial-fallback"
#         review["source"] = review_source
#         return review
#     except Exception as e:
#         return {
#             "error": f"Review generation failed: {str(e)}",
#             "scores": {"overall": 5},
#             "title": title,
#             "description": description,
#             "files": list(files_content.keys()),
#             "source": "error"
#         }


# def check_gemini_connection() -> Dict[str, Any]:
#     """Quick connectivity check for Gemini client. Returns a dict with ok/err details.

#     Useful to run locally to confirm GOOGLE_API_KEY or ADC and the package are set up.
#     """
#     if not USE_GEMINI or GEMINI_CLIENT is None:
#         return {"ok": False, "error": "Gemini client not configured. Install google-generativeai and set GOOGLE_API_KEY or GOOGLE_APPLICATION_CREDENTIALS."}
#     try:
#         model = select_gemini_model()
#         # simple prompt
#         resp = send_chat_with_gemini([
#             {"author": "system", "content": "You are a connectivity tester."},
#             {"author": "user", "content": "Reply with the single word: pong"}
#         ], model=model, temperature=0.0, max_output_tokens=16)
#         return {"ok": True, "model": model, "response_snippet": (resp or "")[:200]}
#     except Exception as e:
#         return {"ok": False, "error": str(e)}


# if __name__ == "__main__":
#     # Simple CLI to run a connectivity check and a tiny smoke test if possible.
#     import sys
#     print("Running Gemini connectivity check...")
#     cg = check_gemini_connection()
#     print(json.dumps(cg, indent=2))
#     if not cg.get("ok"):
#         print("\nGemini is not configured or failed. To enable Gemini:\n")
#         print("1) Install the Gemini client: pip install --upgrade google-generativeai")
#         print("2) Set GOOGLE_API_KEY in your environment or set GOOGLE_APPLICATION_CREDENTIALS to a service account JSON file path")
#         print("   Example (zsh): export GOOGLE_API_KEY=\"YOUR_API_KEY\"")
#         sys.exit(1)

#     # If connected, run a tiny smoke ai_review
#     sample_files = {"frontend/src/App.js": "console.log('debug');\nfunction App() { return null; }", "frontend/src/LoginForm.js": "function LoginForm(){console.log('x');}"}
#     print("\nRunning a tiny ai_review smoke test (this will use Gemini)...\n")
#     result = ai_review(title="", description="", files_content=sample_files)
#     # Pretty-print result
#     print(json.dumps(result, indent=2))

# 

import os
import json
import logging

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


async def call_model(prompt: str):
    """
    Calls AI model (Gemini or fallback mock response)
    """

    if not GOOGLE_API_KEY:
        logging.warning("⚠️ GOOGLE_API_KEY not found — using mock AI response.")

        return {
            "scores": {
                "title": 7,
                "description": 8,
                "code": 6
            },
            "summary": "The PR looks reasonable but can be improved.",
            "suggestions": [
                "Add more description.",
                "Improve code formatting."
            ]
        }

    try:
        from google import genai

        client = genai.Client(api_key=GOOGLE_API_KEY)
        response = client.models.generate(
            model="gemini-2.0-flash",
            prompt=prompt,
            temperature=0.2
        )

        text = response.text.strip()
        return json.loads(text)

    except Exception as e:
        logging.error(f"Gemini API error: {e}")

        # Return safe fallback
        return {
            "scores": {
                "title": 5,
                "description": 5,
                "code": 5
            },
            "summary": "Model error, fallback response.",
            "suggestions": ["Try again later."]
        }
