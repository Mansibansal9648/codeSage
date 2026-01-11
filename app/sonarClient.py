import os
import requests

SONAR_TOKEN = os.getenv("SONAR_TOKEN")
SONAR_PROJECT_KEY = os.getenv("SONAR_PROJECT_KEY")
SONAR_ORG = os.getenv("SONAR_ORG")

SONAR_API = "https://sonarcloud.io/api/issues/search"

def fetch_sonar_issues(pr_number: int):
    params = {
        "componentKeys": SONAR_PROJECT_KEY,
        "pullRequest": pr_number,
        "ps": 50  # limit
    }

    resp = requests.get(
        SONAR_API,
        params=params,
        auth=(SONAR_TOKEN, "")
    )

    resp.raise_for_status()
    data = resp.json()

    issues = []
    for issue in data.get("issues", []):
        issues.append({
            "rule": issue["rule"],
            "severity": issue["severity"],
            "message": issue["message"],
            "file": issue["component"].split(":")[-1],
            "line": issue.get("line")
        })

    return issues
