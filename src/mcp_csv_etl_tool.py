"""
CSV/ETL MCP Tool Server

This MCP tool server handles GitHub data ingestion and CSV operations.
"""

import json
import os
from typing import Optional
import pandas as pd
from datetime import datetime, timedelta
import requests
from dotenv import load_dotenv

load_dotenv()


class CSVETLMCPTool:
    """CSV and ETL operations for GitHub data."""

    def __init__(self):
        """Initialize GitHub API client."""
        self.github_token = os.getenv("GITHUB_TOKEN", "")
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {self.github_token}",
            "Accept": "application/vnd.github.v3+json"
        }

    def fetch_repo_stats(self, owner: str, repo: str) -> dict:
        """Fetch basic repository statistics."""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            
            return {
                "repo_name": f"{owner}/{repo}",
                "stars": data.get("stargazers_count", 0),
                "forks": data.get("forks_count", 0),
                "status": "success"
            }
        except Exception as e:
            return {"error": str(e), "repo": f"{owner}/{repo}"}

    def fetch_issues(self, owner: str, repo: str, days: int = 60) -> list[dict]:
        """Fetch issues from the last N days."""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/issues"
            since_date = (datetime.now() - timedelta(days=days)).isoformat()
            
            params = {
                "state": "all",
                "since": since_date,
                "per_page": 100,
                "page": 1
            }
            
            issues = []
            while len(issues) < 500:  # Limit to prevent excessive API calls
                response = requests.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                data = response.json()
                
                if not data:
                    break
                
                for issue in data:
                    issues.append({
                        "repo_name": f"{owner}/{repo}",
                        "issue_number": issue.get("number"),
                        "created_at": issue.get("created_at"),
                        "closed_at": issue.get("closed_at"),
                        "title": issue.get("title", "")
                    })
                
                params["page"] += 1
            
            return issues
        except Exception as e:
            return [{"error": str(e), "repo": f"{owner}/{repo}"}]

    def fetch_pulls(self, owner: str, repo: str, days: int = 60) -> list[dict]:
        """Fetch pull requests from the last N days."""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/pulls"
            since_date = (datetime.now() - timedelta(days=days)).isoformat()
            
            params = {
                "state": "all",
                "since": since_date,
                "per_page": 100,
                "page": 1
            }
            
            pulls = []
            while len(pulls) < 500:
                response = requests.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                data = response.json()
                
                if not data:
                    break
                
                for pull in data:
                    pulls.append({
                        "repo_name": f"{owner}/{repo}",
                        "pull_number": pull.get("number"),
                        "created_at": pull.get("created_at"),
                        "closed_at": pull.get("closed_at"),
                        "title": pull.get("title", "")
                    })
                
                params["page"] += 1
            
            return pulls
        except Exception as e:
            return [{"error": str(e), "repo": f"{owner}/{repo}"}]

    def fetch_commits(self, owner: str, repo: str, days: int = 60) -> list[dict]:
        """Fetch commits from the last N days."""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/commits"
            since_date = (datetime.now() - timedelta(days=days)).isoformat()
            
            params = {
                "since": since_date,
                "per_page": 100,
                "page": 1
            }
            
            commits = []
            while len(commits) < 500:
                response = requests.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                data = response.json()
                
                if not data:
                    break
                
                for commit in data:
                    commits.append({
                        "repo_name": f"{owner}/{repo}",
                        "commit_sha": commit.get("sha"),
                        "commit_date": commit.get("commit", {}).get("author", {}).get("date"),
                        "message": commit.get("commit", {}).get("message", "")
                    })
                
                params["page"] += 1
            
            return commits
        except Exception as e:
            return [{"error": str(e), "repo": f"{owner}/{repo}"}]

    def to_csv(self, data: list[dict], filename: str) -> dict:
        """Convert data to CSV file."""
        try:
            df = pd.DataFrame(data)
            df.to_csv(filename, index=False)
            return {
                "success": True,
                "filename": filename,
                "rows": len(data),
                "message": f"CSV file created: {filename}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def from_csv(self, filename: str) -> list[dict]:
        """Load data from CSV file."""
        try:
            df = pd.read_csv(filename)
            return df.to_dict("records")
        except Exception as e:
            return [{"error": str(e)}]


# Global tool instance
csv_etl_tool = CSVETLMCPTool()


def csv_etl_fetch_repo_stats(owner: str, repo: str) -> str:
    """Tool function to fetch repo stats."""
    result = csv_etl_tool.fetch_repo_stats(owner, repo)
    return json.dumps(result, default=str)


def csv_etl_fetch_issues(owner: str, repo: str, days: int = 60) -> str:
    """Tool function to fetch issues."""
    results = csv_etl_tool.fetch_issues(owner, repo, days)
    return json.dumps(results, default=str)


def csv_etl_fetch_pulls(owner: str, repo: str, days: int = 60) -> str:
    """Tool function to fetch pull requests."""
    results = csv_etl_tool.fetch_pulls(owner, repo, days)
    return json.dumps(results, default=str)


def csv_etl_fetch_commits(owner: str, repo: str, days: int = 60) -> str:
    """Tool function to fetch commits."""
    results = csv_etl_tool.fetch_commits(owner, repo, days)
    return json.dumps(results, default=str)


def csv_etl_to_csv(data: str, filename: str) -> str:
    """Tool function to save data to CSV."""
    try:
        data_list = json.loads(data)
        result = csv_etl_tool.to_csv(data_list, filename)
    except Exception as e:
        result = {"error": str(e)}
    return json.dumps(result, default=str)


def csv_etl_from_csv(filename: str) -> str:
    """Tool function to load data from CSV."""
    results = csv_etl_tool.from_csv(filename)
    return json.dumps(results, default=str)
