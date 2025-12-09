#!/usr/bin/env python3
"""
Data Loading Script for Bonus Assignment 2

This script populates the PostgreSQL database with GitHub data from the target repositories.
Run this after setting up the database schema.

Usage:
    python load_data.py
"""

import os
import json
import time
from datetime import datetime
import psycopg2
from dotenv import load_dotenv
from mcp_csv_etl_tool import csv_etl_tool

# Load environment variables
load_dotenv()

# Target repositories
REPOS = [
    ("meta-llama", "llama3"),
    ("ollama", "ollama"),
    ("langchain-ai", "langgraph"),
    ("openai", "openai-cookbook"),
    ("milvus-io", "pymilvus"),
]

def get_connection():
    """Create PostgreSQL connection."""
    try:
        conn = psycopg2.connect(os.getenv("DATABASE_URL"))
        return conn
    except psycopg2.Error as e:
        print(f"❌ Database connection failed: {e}")
        return None

def load_repo_stats(cursor, owner: str, repo: str):
    """Fetch and load repository statistics."""
    print(f"📦 Fetching stats for {owner}/{repo}...")
    try:
        repo_data = csv_etl_tool.fetch_repo_stats(owner, repo)
        
        if "error" in repo_data:
            print(f"  ⚠️  Error: {repo_data['error']}")
            return
        
        cursor.execute(
            "INSERT INTO repos (repo_name, stars, forks) VALUES (%s, %s, %s) "
            "ON CONFLICT (repo_name) DO UPDATE SET stars=EXCLUDED.stars, forks=EXCLUDED.forks",
            (repo_data["repo_name"], repo_data["stars"], repo_data["forks"])
        )
        print(f"  ✅ Saved: {repo_data['repo_name']} (⭐ {repo_data['stars']}, 🍴 {repo_data['forks']})")
    except Exception as e:
        print(f"  ❌ Error loading repo stats: {e}")

def load_issues(cursor, owner: str, repo: str, days: int = 60):
    """Fetch and load GitHub issues."""
    print(f"📋 Fetching issues for {owner}/{repo} (last {days} days)...")
    try:
        issues = csv_etl_tool.fetch_issues(owner, repo, days)
        
        if not issues or "error" in issues[0]:
            print(f"  ⚠️  No issues found or error occurred")
            return
        
        count = 0
        for issue in issues:
            if "error" not in issue:
                cursor.execute(
                    "INSERT INTO issues (repo_name, issue_number, created_at, closed_at, title) "
                    "VALUES (%s, %s, %s, %s, %s) "
                    "ON CONFLICT (repo_name, issue_number) DO NOTHING",
                    (
                        issue.get("repo_name"),
                        issue.get("issue_number"),
                        issue.get("created_at"),
                        issue.get("closed_at"),
                        issue.get("title", "")
                    )
                )
                count += 1
        
        print(f"  ✅ Loaded {count} issues")
    except Exception as e:
        print(f"  ❌ Error loading issues: {e}")

def load_pulls(cursor, owner: str, repo: str, days: int = 60):
    """Fetch and load GitHub pull requests."""
    print(f"🔀 Fetching pull requests for {owner}/{repo} (last {days} days)...")
    try:
        pulls = csv_etl_tool.fetch_pulls(owner, repo, days)
        
        if not pulls or "error" in pulls[0]:
            print(f"  ⚠️  No pull requests found or error occurred")
            return
        
        count = 0
        for pull in pulls:
            if "error" not in pull:
                cursor.execute(
                    "INSERT INTO pulls (repo_name, pull_number, created_at, closed_at, title) "
                    "VALUES (%s, %s, %s, %s, %s) "
                    "ON CONFLICT (repo_name, pull_number) DO NOTHING",
                    (
                        pull.get("repo_name"),
                        pull.get("pull_number"),
                        pull.get("created_at"),
                        pull.get("closed_at"),
                        pull.get("title", "")
                    )
                )
                count += 1
        
        print(f"  ✅ Loaded {count} pull requests")
    except Exception as e:
        print(f"  ❌ Error loading pull requests: {e}")

def load_commits(cursor, owner: str, repo: str, days: int = 60):
    """Fetch and load GitHub commits."""
    print(f"🔗 Fetching commits for {owner}/{repo} (last {days} days)...")
    try:
        commits = csv_etl_tool.fetch_commits(owner, repo, days)
        
        if not commits or "error" in commits[0]:
            print(f"  ⚠️  No commits found or error occurred")
            return
        
        count = 0
        for commit in commits:
            if "error" not in commit:
                cursor.execute(
                    "INSERT INTO commits (repo_name, commit_sha, commit_date, message) "
                    "VALUES (%s, %s, %s, %s) "
                    "ON CONFLICT (repo_name, commit_sha) DO NOTHING",
                    (
                        commit.get("repo_name"),
                        commit.get("commit_sha"),
                        commit.get("commit_date"),
                        commit.get("message", "")
                    )
                )
                count += 1
        
        print(f"  ✅ Loaded {count} commits")
    except Exception as e:
        print(f"  ❌ Error loading commits: {e}")

def main():
    """Main data loading function."""
    print("=" * 60)
    print("🚀 Bonus Assignment 2 - Data Loading Script")
    print("=" * 60)
    print()
    
    # Check environment variables
    if not os.getenv("GITHUB_TOKEN"):
        print("❌ Error: GITHUB_TOKEN not set in .env file")
        return
    
    if not os.getenv("DATABASE_URL"):
        print("❌ Error: DATABASE_URL not set in .env file")
        return
    
    # Connect to database
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    
    try:
        print(f"📅 Loading data from last 60 days for {len(REPOS)} repositories...")
        print()
        
        for owner, repo in REPOS:
            print(f"{'─' * 60}")
            print(f"Repository: {owner}/{repo}")
            print(f"{'─' * 60}")
            
            load_repo_stats(cursor, owner, repo)
            load_issues(cursor, owner, repo)
            load_pulls(cursor, owner, repo)
            load_commits(cursor, owner, repo)
            
            # Commit after each repository
            conn.commit()
            
            # Rate limiting
            time.sleep(1)
            print()
        
        # Final commit
        conn.commit()
        
        # Print summary
        cursor.execute("SELECT COUNT(*) FROM repos")
        repo_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM issues")
        issue_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM pulls")
        pull_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM commits")
        commit_count = cursor.fetchone()[0]
        
        print("=" * 60)
        print("✅ Data Loading Complete!")
        print("=" * 60)
        print(f"📊 Summary:")
        print(f"  Repositories: {repo_count}")
        print(f"  Issues:       {issue_count}")
        print(f"  Pull Requests: {pull_count}")
        print(f"  Commits:      {commit_count}")
        print()
        print("🎉 Your database is ready! Run: streamlit run app.py")
        
    except Exception as e:
        print(f"❌ Error during data loading: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    main()
