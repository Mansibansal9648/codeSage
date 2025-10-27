from fastapi import APIRouter, Request
from app.prValidator import validate_pr
from app.codeAnalyzer import analyze_code
from app.aiEngine import ai_review
import requests
import os
import json

githubWebhook = APIRouter()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

@githubWebhook.post("/github")
async def handle_pr_webhook(request: Request):
    print("Received webhook request")
    payload = await request.json()
    print(f"Webhook payload action: {payload.get('action')}")
    
    # Verify environment
    if not GITHUB_TOKEN:
        print("Error: GITHUB_TOKEN not found in environment")
        return {"status": "error", "message": "GitHub token not configured"}
    
    action = payload.get("action")
    pr = payload.get("pull_request")
    
    if pr:
        print(f"Processing PR #{pr.get('number')} on repo {pr.get('base', {}).get('repo', {}).get('full_name')}")

    if action in ["opened", "edited", "synchronize"] and pr:
        pr_title = pr["title"]
        pr_body = pr["body"] or ""
        repo = pr["base"]["repo"]["full_name"]
        pr_number = pr["number"]
        
        # Fetch changed files from GitHub API
        files_url = pr["url"] + "/files"
        headers = {"Authorization": f"token {GITHUB_TOKEN}", "Accept": "application/vnd.github.v3+json"}
        files_resp = requests.get(files_url, headers=headers)
        
        if files_resp.status_code == 200:
            files_data = files_resp.json()
            files = [f["filename"] for f in files_data]
            
            # Get file changes for better context
            changes = {f["filename"]: {"additions": f["additions"], "deletions": f["deletions"], 
                      "changes": f["changes"]} for f in files_data}
        else:
            files = []
            changes = {}

        # 1. PR Title & Description validation
        title_score, title_feedback = validate_pr(pr_title, pr_body)
        
        # 2. Multi-language code analysis
        code_score, code_feedback = analyze_code(files)
        
        # 3. Generate suggestions based on analysis
        suggestions = generate_suggestions(pr_title, pr_body, files, changes, title_score, code_score)
        
        # 4. Get AI review feedback
        ai_feedback = ai_review(pr_title, pr_body, files)
        
        # 5. Prepare detailed comment with suggestions
        comment = f"""
### 🔍 PR Review Summary

#### 📝 Title & Description Review
**Score:** {title_score}/10
{title_feedback}

#### 🛠️ Code Quality Analysis
**Score:** {code_score}/10
{code_feedback}

#### 💡 Suggested Improvements
{suggestions}

#### 🤖 AI Additional Insights
{ai_feedback}

---
> 💁 Need help implementing these suggestions? Feel free to ask for clarification!
"""
        
        post_github_comment(repo, pr_number, comment)
    return {"status": "processed"}

def analyze_issue_patterns(code_feedback):
    patterns = {
        "null_check": ("Null Pointer Risk", "Consider using Optional or null-safe operations"),
        "exception_handling": ("Exception Handling", "Use specific exception types instead of generic catches"),
        "naming_convention": ("Naming Convention", "Follow language-specific naming conventions"),
        "undefined_check": ("Undefined Check", "Use type-safe approaches or null-safe operators"),
        "console_log": ("Debug Code", "Remove debug logging before production"),
        "unused_import": ("Code Cleanup", "Remove unused imports to reduce clutter")
    }
    
    issues = {}
    for pattern, (category, suggestion) in patterns.items():
        if pattern in code_feedback:
            if category not in issues:
                issues[category] = []
            issues[category].append(suggestion)
    
    return issues

def generate_suggestions(title, body, files, changes, title_score, code_score):
    suggestions = []
    
    # 1. Title and Description Analysis
    if title_score < 10:
        suggestions.append("### 📝 Title & Description Improvements")
        if not any(title.lower().startswith(prefix) for prefix in ["feat/", "fix/", "docs/", "chore/"]):
            suggestions.append("""- **Title Format**: Use conventional commit prefixes:
  - `feat/`: New features
  - `fix/`: Bug fixes
  - `docs/`: Documentation changes
  - `chore/`: Maintenance tasks""")
    
    if len(body) < 50:
        suggestions.append("""- **Description Content**: Enhance your description with:
  - Problem statement: What issue does this solve?
  - Solution approach: How did you solve it?
  - Implementation details: Any important technical decisions?
  - Testing strategy: How was this tested?""")
    
    # 2. Code Size and Complexity
    total_changes = sum(c["changes"] for c in changes.values())
    if total_changes > 300:
        suggestions.append("""### 📊 Code Size Recommendations
- **Large PR Detection**: This PR contains {total_changes} changes
  - Consider breaking it into smaller, focused PRs
  - Each PR should handle one logical change
  - Aim for PRs under 300 lines for better review""")
    
    # 3. Test Coverage
    test_files = [f for f in files if "test" in f.lower() or "spec" in f.lower()]
    if not test_files and total_changes > 50:
        suggestions.append("""### 🧪 Testing Recommendations
- **Missing Tests**: Add unit tests to verify your changes
  - Write tests for new functionality
  - Add regression tests for bug fixes
  - Aim for at least 80% code coverage""")
    
    # 4. Common Code Issues
    if code_score < 10:
        issues = analyze_issue_patterns(str(changes))
        if issues:
            suggestions.append("### 🔍 Code Quality Improvements")
            for category, fixes in issues.items():
                suggestions.append(f"- **{category}**:")
                for fix in fixes:
                    suggestions.append(f"  - {fix}")
    
    # 5. Best Practices
    suggestions.append("""### 💡 General Best Practices
- Run linters before committing
- Update documentation if needed
- Add comments for complex logic
- Consider edge cases in your code""")
    
    return "\n".join(suggestions)

def post_github_comment(repo, pr_number, comment):
    url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
    headers = {"Authorization": f"token {GITHUB_TOKEN}", "Accept": "application/vnd.github.v3+json"}
    
    # Debug logging
    print(f"Posting comment to: {url}")
    print(f"Using token: {GITHUB_TOKEN[:4]}...{GITHUB_TOKEN[-4:] if GITHUB_TOKEN else 'None'}")
    print(f"Headers: {headers}")
    
    try:
        resp = requests.post(url, json={"body": comment}, headers=headers)
        print(f"GitHub comment response: {resp.status_code}")
        print(f"Response headers: {dict(resp.headers)}")
        print(f"Response body: {resp.text}")
        
        if resp.status_code == 401:
            print("Error: Authentication failed. Please check your GitHub token.")
        elif resp.status_code == 404:
            print("Error: Repository or PR not found. Check repo name and PR number.")
        elif not resp.ok:
            print(f"Error: Unexpected response {resp.status_code}")
            
    except Exception as e:
        print(f"Error posting comment: {str(e)}")


from fastapi import APIRouter, Request
from app.prValidator import validate_pr
from app.codeAnalyzer import analyze_code
from app.aiEngine import ai_review
import requests
import os

githubWebhook = APIRouter()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

@githubWebhook.post("/github")
async def handle_pr_webhook(request: Request):
    try:
        payload = await request.json()
        action = payload.get("action")
        pr = payload.get("pull_request")

        if not pr:
            print("⚠️ No pull_request data found in payload.")
            return {"error": "No pull_request data found."}

        if action in ["opened", "edited", "synchronize"]:
            pr_title = pr.get("title", "")
            pr_body = pr.get("body") or ""
            repo = pr["base"]["repo"]["full_name"]
            pr_number = pr["number"]

            # ✅ Fetch changed files from GitHub API
            files_url = pr["url"] + "/files"
            headers = {
                "Authorization": f"token {GITHUB_TOKEN}",
                "Accept": "application/vnd.github.v3+json"
            }
            files_resp = requests.get(files_url, headers=headers)
            if files_resp.status_code == 200:
                files = [f["filename"] for f in files_resp.json()]
            else:
                print(f"⚠️ Could not fetch changed files: {files_resp.status_code} - {files_resp.text}")
                files = []

            # ✅ Run PR validation and analysis
            title_score, title_feedback = validate_pr(pr_title, pr_body)
            code_score, code_feedback = analyze_code(files)
            ai_feedback = ai_review(pr_title, pr_body, files)

            # ✅ Create PR comment body
            comment = f"""
### 🤖 CodeSage Review Summary

**🧾 PR Title & Description:** {title_score}/10  
{title_feedback}

**💻 Code Quality:** {code_score}/10  
{code_feedback}

**🧠 AI Suggestions:**  
{ai_feedback}
            """

            # ✅ Post feedback back to GitHub
            post_github_comment(repo, pr_number, comment)

        return {"status": "processed"}

    except Exception as e:
        print(f"❌ Error in handle_pr_webhook: {str(e)}")
        return {"error": str(e)}


def post_github_comment(repo, pr_number, comment):
    """
    Posts a comment on the given Pull Request using GitHub REST API.
    """
    if not GITHUB_TOKEN:
        print("❌ GITHUB_TOKEN not set. Cannot authenticate to GitHub.")
        print(GITHUB_TOKEN)
        return

    url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }
    payload = {"body": comment}

    resp = requests.post(url, json=payload, headers=headers)

    print(f"➡️ POST {url}")
    print(f"➡️ STATUS: {resp.status_code}")
    print(f"➡️ RESPONSE: {resp.text}")

    if resp.status_code == 201:
        print(f"✅ Comment successfully posted on PR #{pr_number}")
    else:
        print(f"❌ Failed to post comment: {resp.status_code}")
