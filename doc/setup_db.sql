-- PostgreSQL Setup Script 
-- Run with: psql -d bonus_assignment -f setup_db.sql

-- Create repos table
CREATE TABLE IF NOT EXISTS repos (
    repo_name VARCHAR(100) PRIMARY KEY,
    stars INT DEFAULT 0,
    forks INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create issues table
CREATE TABLE IF NOT EXISTS issues (
    id SERIAL PRIMARY KEY,
    repo_name VARCHAR(100) REFERENCES repos(repo_name) ON DELETE CASCADE,
    issue_number INT NOT NULL,
    created_at TIMESTAMP,
    closed_at TIMESTAMP,
    title TEXT,
    state VARCHAR(20) DEFAULT 'open',
    unique(repo_name, issue_number)
);

-- Create pull requests table
CREATE TABLE IF NOT EXISTS pulls (
    id SERIAL PRIMARY KEY,
    repo_name VARCHAR(100) REFERENCES repos(repo_name) ON DELETE CASCADE,
    pull_number INT NOT NULL,
    created_at TIMESTAMP,
    closed_at TIMESTAMP,
    title TEXT,
    state VARCHAR(20) DEFAULT 'open',
    unique(repo_name, pull_number)
);

-- Create commits table
CREATE TABLE IF NOT EXISTS commits (
    id SERIAL PRIMARY KEY,
    repo_name VARCHAR(100) REFERENCES repos(repo_name) ON DELETE CASCADE,
    commit_sha VARCHAR(200) NOT NULL,
    commit_date TIMESTAMP,
    message TEXT,
    unique(repo_name, commit_sha)
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_issues_repo_created ON issues(repo_name, created_at);
CREATE INDEX IF NOT EXISTS idx_issues_repo_closed ON issues(repo_name, closed_at);
CREATE INDEX IF NOT EXISTS idx_pulls_repo_created ON pulls(repo_name, created_at);
CREATE INDEX IF NOT EXISTS idx_pulls_repo_closed ON pulls(repo_name, closed_at);
CREATE INDEX IF NOT EXISTS idx_commits_repo_date ON commits(repo_name, commit_date);

-- Grant permissions (optional, if using restricted user)
-- GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO bonus_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO bonus_user;

-- Verify tables created
\dt
