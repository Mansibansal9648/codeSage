import os
import requests

SONAR_TOKEN = os.getenv("SONAR_TOKEN")
SONAR_PROJECT_KEY = os.getenv("SONAR_PROJECT_KEY")

SONAR_API_BASE = "https://sonarcloud.io/api"

# SonarCloud uses BASIC auth: token as username, empty password
AUTH = (SONAR_TOKEN, "")


def fetch_sonar_issues(pr_number: int):
    url = f"{SONAR_API_BASE}/issues/search"
    params = {
        "componentKeys": SONAR_PROJECT_KEY,
        "pullRequest": pr_number,
        "ps": 50
    }

    resp = requests.get(url, params=params, auth=AUTH)
    resp.raise_for_status()

    issues = []
    for issue in resp.json().get("issues", []):
        issues.append({
            "file": issue.get("component", "").split(":")[-1],
            "line": issue.get("line", 1),
            "message": issue.get("message"),
            "severity": issue.get("severity")
        })

    return issues


def fetch_pr_coverage(pr_number: int):
    """
    Fetch PR-aware code coverage from SonarCloud.
    NO local jacoco.xml needed.
    """
    url = f"{SONAR_API_BASE}/measures/component_tree"
    params = {
        "component": SONAR_PROJECT_KEY,
        "metricKeys": "coverage,uncovered_lines",
        "pullRequest": pr_number
    }

    resp = requests.get(url, params=params, auth=AUTH)
    resp.raise_for_status()

    coverage_gaps = []
    for component in resp.json().get("components", []):
        measures = {
            m["metric"]: m["value"]
            for m in component.get("measures", [])
        }

        uncovered = int(measures.get("uncovered_lines", 0))
        if uncovered > 0:
            coverage_gaps.append({
                "file": component.get("path"),
                "uncovered": uncovered,
                "coverage": measures.get("coverage", "0")
            })

    return coverage_gaps
