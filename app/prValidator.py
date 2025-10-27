def validate_pr(title: str, description: str):
    score = 10
    feedback = ""

    # Title convention
    if not any(title.lower().startswith(prefix) for prefix in ["feat/", "fix/", "docs/", "chore/"]):
        feedback += "- ⚠️ PR title does not follow naming convention.\n"
        score -= 3
    else:
        feedback += "- ✅ PR title format is good.\n"

    # Description check
    if len(description) < 20:
        feedback += "- ⚠️ PR description is too short, add motivation and context.\n"
        score -= 3
    else:
        feedback += "- ✅ PR description looks good.\n"

    return score, feedback
