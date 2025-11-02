from openai import OpenAI
import os
import json
import logging
from typing import Optional, Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_openai_client() -> Optional[OpenAI]:
    """Initialize OpenAI client with proper error handling"""
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        logger.error("OpenAI API key not found in environment variables")
        return None
    
    try:
        client = OpenAI(api_key=api_key)
        # Test the API key with a simple request
        client.models.list()
        return client
    except Exception as e:
        logger.error(f"Failed to initialize OpenAI client: {str(e)}")
        return None

# Initialize client
client = init_openai_client()

# Available models in order of preference
MODELS = ["gpt-4.1-mini", "gpt-4", "gpt-3.5-turbo-16k", "gpt-3.5-turbo"]

def get_available_model() -> str:
    """Try models in order of preference until finding an available one"""
    if not client:
        raise ValueError("OpenAI client not properly initialized. Check API key configuration.")
    
    for model in MODELS:
        try:
            client.models.retrieve(model)
            logger.info(f"Using model: {model}")
            return model
        except Exception as e:
            logger.warning(f"Model {model} not available: {str(e)}")
            continue
    
    raise ValueError("No available OpenAI models found. Please check your API key and model access.")

def analyze_code_changes(files_content):
    """Analyze code changes and suggest improvements"""
    try:
        model = get_available_model()
        
        prompt = {
            "role": "system",
            "content": """You are a senior code reviewer. Analyze the code changes and provide specific, actionable feedback in JSON format with these sections:
{
    "code_quality": {
        "issues": [
            {
                "file": "filename",
                "line": "line_number",
                "issue": "description",
                "severity": "high/medium/low",
                "suggestion": "how to fix"
            }
        ]
    },
    "naming_violations": [
        {
            "file": "filename",
            "line": "line_number",
            "current_name": "current",
            "suggested_name": "suggestion",
            "reason": "explanation"
        }
    ],
    "missing_tests": [
        {
            "component": "name",
            "coverage_gap": "what needs testing",
            "test_suggestion": "example test case"
        }
    ],
    "security_issues": [
        {
            "file": "filename",
            "line": "line_number",
            "issue": "description",
            "severity": "high/medium/low",
            "mitigation": "how to fix"
        }
    ],
    "performance_concerns": [
        {
            "file": "filename",
            "line": "line_number",
            "issue": "description",
            "impact": "high/medium/low",
            "optimization": "suggestion"
        }
    ]
}"""
        }

        code_prompt = {
            "role": "user",
            "content": f"Review these code changes providing detailed, specific feedback with exact line numbers and clear suggestions:\n{json.dumps(files_content, indent=2)}"
        }

        response = client.chat.completions.create(
            model=model,
            messages=[prompt, code_prompt],
            max_tokens=2000,
            temperature=0.3
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return {
            "error": str(e),
            "note": "Using fallback model due to availability issues"
        }

def suggest_pr_title(files_content):
    """Generate appropriate PR title based on code changes"""
    try:
        model = get_available_model()
        prompt = {
            "role": "system",
            "content": """You are a PR title generator. Generate a title following these STRICT rules:

1. Use conventional commit format with appropriate prefix:
   - feat: new features
   - fix: bug fixes
   - docs: documentation
   - style: formatting
   - refactor: code refactoring
   - test: adding tests
   - chore: maintenance

2. Title format must be: <type>(<scope>): <short description>
   Example: feat(auth): implement OAuth login system

3. Rules:
   - Use present tense ("add" not "added")
   - No period at end
   - Keep under 72 characters
   - Be specific but concise
   - Include scope in parentheses
   - Start description with lowercase

Return only the title, no explanation."""
        }

        response = client.chat.completions.create(
            model=model,
            messages=[
                prompt,
                {"role": "user", "content": f"Generate PR title for these changes:\n{json.dumps(files_content, indent=2)}"}
            ],
            max_tokens=50,
            temperature=0.3
        )
        title = response.choices[0].message.content.strip()
        
        # Validate title format
        if not any(title.startswith(prefix) for prefix in ["feat", "fix", "docs", "style", "refactor", "test", "chore"]):
            raise ValueError("Title doesn't follow conventional commit format")
            
        return title
    except Exception as e:
        return f"Could not generate title: {str(e)}"

def generate_pr_description(files_content, analysis_results):
    """Generate detailed PR description based on code changes"""
    try:
        model = get_available_model()
        prompt = {
            "role": "system",
            "content": """Generate a comprehensive PR description in this EXACT format:

### 🎯 Purpose
[One-line summary of the main goal]

### 📝 Changes Overview
- [Bullet points of main changes]

### 🔧 Technical Details
- Files Modified:
  - [filename]: [what changed]
- Implementation Details:
  - [Key technical decisions]
  - [Architecture changes]

### 🧪 Testing
- [ ] Unit Tests Added:
  - [test description]
- [ ] Integration Tests:
  - [test description]
- Manual Testing Steps:
  1. [step 1]
  2. [step 2]

### ⚠️ Breaking Changes
- [List any breaking changes]
- [Migration steps if needed]

### 📦 Dependencies
- Added: [new dependencies]
- Updated: [updated versions]

### 🔍 Code Quality
[Summary of analysis findings with specific improvements made]"""
        }

        response = client.chat.completions.create(
            model=model,
            messages=[
                prompt,
                {"role": "user", "content": f"Generate detailed PR description based on:\nChanges: {json.dumps(files_content, indent=2)}\nAnalysis: {json.dumps(analysis_results, indent=2)}"}
            ],
            max_tokens=1000,
            temperature=0.3
        )
        description = response.choices[0].message.content.strip()
        
        # Validate description format
        required_sections = ["Purpose", "Changes Overview", "Technical Details", "Testing"]
        if not all(section in description for section in required_sections):
            raise ValueError("Description missing required sections")
            
        return description
    except Exception as e:
        return f"Could not generate description: {str(e)}"

def create_fallback_review(error_msg: str, title: str = "", description: str = "") -> Dict[str, Any]:
    """Create a fallback review response when AI analysis fails"""
    return {
        "scores": {
            "title": 5 if title else 0,
            "description": 5 if description and len(description) > 50 else 0,
            "code_quality": 0,
            "overall": 0
        },
        "error": error_msg,
        "title_suggestion": "ERROR: Unable to generate title due to API issues",
        "description_suggestion": "ERROR: Unable to generate description due to API issues",
        "summary": f"""
🚨 Review Generation Error

We encountered an error while generating the review:
{error_msg}

Please check:
1. Your OpenAI API key configuration
2. API key permissions and quota
3. Network connectivity
4. Model availability

Current Review State:
- Title: {'✅ Present' if title else '❌ Missing'}
- Description: {'✅ Present' if description else '❌ Missing'}
- Code Analysis: ❌ Failed
"""
    }

def ai_review(title, description, files_content):
    """Main function to perform AI review"""
    if not client:
        return json.dumps(create_fallback_review("OpenAI client not initialized. Check API key configuration."))
    
    try:
        # Analyze code changes
        analysis = analyze_code_changes(files_content)
        if "error" in analysis:
            logger.error(f"Code analysis failed: {analysis['error']}")
            return json.dumps(create_fallback_review(f"Code analysis failed: {analysis['error']}"))
        
        # Generate suggested title if none provided or if it doesn't follow convention
        suggested_title = suggest_pr_title(files_content)
        title_score = 10
        if title:
            if not any(title.startswith(prefix) for prefix in ["feat", "fix", "docs", "style", "refactor", "test", "chore"]):
                title_score = 5
        
        # Generate or enhance description
        description_score = 10
        description_feedback = "✅ Description is detailed and well-structured"
        if not description or len(description) < 100:
            description = generate_pr_description(files_content, analysis)
            description_score = 5
            description_feedback = "⚠️ Description needs more detail"
        
        # Calculate code quality score
        code_score = 10
        if 'code_quality' in analysis:
            issues = len(analysis['code_quality'].get('issues', []))
            if issues > 0:
                code_score = max(2, 10 - issues)
        
        # Format the final review with emojis and detailed feedback
        review = {
            "scores": {
                "title": title_score,
                "description": description_score,
                "code_quality": code_score,
                "overall": round((title_score + description_score + code_score) / 3, 1)
            },
            "title_suggestion": suggested_title,
            "description_suggestion": description,
            "code_analysis": analysis,
            "summary": f"""
🤖 CodeSage Review Summary

🧾 PR Title & Description: {(title_score + description_score) // 2}/10

{f'⚠️ PR title does not follow convention. Suggested: `{suggested_title}`' if title_score < 10 else '✅ PR title follows convention'}
{description_feedback}

💻 Code Quality: {code_score}/10

{"📝 Test Coverage Issues:" if 'missing_tests' in analysis else "✅ Test coverage looks good"}
{chr(10).join([f"Missing tests for: {test['component']}" for test in analysis.get('missing_tests', [])])}

{"🔍 Linting Issues:" if 'code_quality' in analysis and analysis['code_quality'].get('issues', []) else "✅ No linting issues found"}
{chr(10).join([f"- {issue['file']} L{issue['line']}: {issue['issue']}" for issue in analysis.get('code_quality', {}).get('issues', [])])}

{"⚡ Performance Concerns:" if 'performance_concerns' in analysis and analysis['performance_concerns'] else ""}
{chr(10).join([f"- {issue['file']} L{issue['line']}: {issue['issue']}" for issue in analysis.get('performance_concerns', [])])}

{"🔒 Security Issues:" if 'security_issues' in analysis and analysis['security_issues'] else ""}
{chr(10).join([f"- {issue['file']} L{issue['line']}: {issue['issue']} (Severity: {issue['severity']})" for issue in analysis.get('security_issues', [])])}

🧠 AI Suggestions:"""
        }

        return json.dumps(review, indent=2)
    except Exception as e:
        return json.dumps({
            "error": f"Review generation failed: {str(e)}",
            "scores": {"overall": 5},
            "title": title,
            "description": description,
            "files": list(files_content.keys())
        }, indent=2)
