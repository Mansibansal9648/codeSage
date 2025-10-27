import subprocess
import re
import os

# Language-specific patterns for common issues
PATTERNS = {
    "python": {
        "null_check": r"if\s+\w+\s+(?:is|==)\s+None",
        "exception_handling": r"except\s*:",  # Bare except
        "unused_import": r"^import\s+\w+\s*$",
        "test_pattern": r"def\s+test_\w+",
    },
    "java": {
        "null_check": r"if\s*\(\s*\w+\s*==\s*null\s*\)",
        "exception_handling": r"catch\s*\(\s*Exception\s+\w+\s*\)",  # Generic exception
        "naming_convention": r"class\s+[a-z]\w*|[A-Z]\w*[A-Z]\w*",  # Class naming issues
        "test_pattern": r"@Test|public\s+void\s+test\w+",
    },
    "javascript": {
        "null_check": r"if\s*\(\s*\w+\s*===?\s*null\s*\)",
        "undefined_check": r"typeof\s+\w+\s*===?\s*['\"]undefined['\"]",
        "console_log": r"console\.(log|debug|info)",
        "test_pattern": r"(test|it)\s*\(['\"]",
    }
}

# Mapping file extensions to language and linters
LANG_LINTERS = {
    ".py": {
        "language": "python",
        "linter": ["flake8", "{file}"],
        "test_dir": "tests",
        "test_file": lambda f: f.endswith("_test.py") or f.endswith("test_.py")
    },
    ".java": {
        "language": "java",
        "linter": ["checkstyle", "-c", "/google_checks.xml", "{file}"],
        "test_dir": "test",
        "test_file": lambda f: f.endswith("Test.java")
    },
    ".js": {
        "language": "javascript",
        "linter": ["eslint", "{file}"],
        "test_dir": "__tests__",
        "test_file": lambda f: f.endswith(".test.js") or f.endswith(".spec.js")
    }
}

def analyze_file_content(file_path, language):
    """Analyze file content for common issues"""
    issues = []
    try:
        with open(file_path, 'r') as f:
            content = f.read()
            patterns = PATTERNS.get(language, {})
            
            for issue_type, pattern in patterns.items():
                matches = re.finditer(pattern, content)
                for match in matches:
                    line_no = content[:match.start()].count('\n') + 1
                    issues.append({
                        "type": issue_type,
                        "line": line_no,
                        "snippet": match.group()
                    })
    except Exception as e:
        print(f"Error analyzing {file_path}: {str(e)}")
    return issues

def check_test_coverage(files):
    """Check if appropriate test files exist"""
    test_files = []
    missing_tests = []
    
    for file in files:
        ext = os.path.splitext(file)[1]
        if ext not in LANG_LINTERS:
            continue
            
        config = LANG_LINTERS[ext]
        if not config["test_file"](file):  # If not a test file
            expected_test = file.replace(ext, f"_test{ext}")
            if expected_test not in files and not any(config["test_file"](f) for f in files):
                missing_tests.append(file)
        else:
            test_files.append(file)
            
    return test_files, missing_tests

def analyze_code(files):
    score = 10
    feedback = []
    issues_found = []
    
    # Analyze test coverage
    test_files, missing_tests = check_test_coverage(files)
    if missing_tests:
        score -= len(missing_tests)
        feedback.append("📝 Test Coverage Issues:")
        for file in missing_tests:
            feedback.append(f"  - Missing tests for: {file}")
    
    # Analyze each file
    for file in files:
        ext = os.path.splitext(file)[1]
        if ext not in LANG_LINTERS:
            continue
            
        config = LANG_LINTERS[ext]
        language = config["language"]
        
        # Run linter
        cmd = [c if c != "{file}" else file for c in config["linter"]]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                feedback.append(f"🔍 Linting issues in {file}:")
                feedback.append(f"  {result.stdout.strip()}")
                score -= 1
        except FileNotFoundError:
            feedback.append(f"⚠️ Linter not found for {ext}, skipping lint check for {file}")
        
        # Analyze content for common issues
        file_issues = analyze_file_content(file, language)
        if file_issues:
            feedback.append(f"📊 Code quality issues in {file}:")
            for issue in file_issues:
                feedback.append(f"  - Line {issue['line']}: {issue['type']} detected")
                feedback.append(f"    {issue['snippet']}")
            score -= len(file_issues) * 0.5
    
    return max(score, 0), "\n".join(feedback)
