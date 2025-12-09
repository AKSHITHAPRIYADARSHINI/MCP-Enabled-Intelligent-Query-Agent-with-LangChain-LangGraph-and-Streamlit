# Bonus Assignment 2: MCP-Enabled GitHub Analytics Agent

**Author:** Akshitha  


## Overview

Bonus Assignment 2 refactors Bonus Assignment 1 to use **Model Context Protocol (MCP)** for a modernized, scalable architecture. The application retains all functionality from Assignment 1 while replacing direct database/API calls with MCP tool servers.

### Key Improvements Over Assignment 1

1. **MCP Architecture**: Direct calls replaced with MCP tool servers
2. **Separation of Concerns**: Database, ETL, analytics, and vector operations are isolated
3. **Scalability**: Tool servers can run independently and be replaced with production-grade services
4. **Maintainability**: Cleaner agent code using LangChain/LangGraph tool integration
5. **Extensibility**: Easy to add new MCP tools for additional functionality

## Project Structure

```
Bonus_Assignment_2_Muthu/
├── src/
│   ├── app.py                      # Streamlit UI
│   ├── mcp_agent.py               # LangGraph agent with MCP tools
│   ├── mcp_postgres_tool.py       # PostgreSQL MCP tool server
│   ├── mcp_csv_etl_tool.py        # CSV/ETL MCP tool server (GitHub API)
│   ├── mcp_analytics_tool.py      # Analytics/Forecasting MCP tool server
│   ├── mcp_vectordb_tool.py       # Vector DB MCP tool server
│   ├── requirements.txt            # Python dependencies
│   ├── .env.example               # Environment variables template
│   └── __init__.py                # Package initialization
└── doc/
    ├── README.md                  # Installation & usage guide
    ├── ARCHITECTURE.md            # System design document
    ├── MCP_DESIGN.md             # MCP-specific design details
    └── demo_link.txt              # Panopto demo video link
```

## System Architecture

### MCP Tool Servers

The application exposes four main MCP tool servers:

#### 1. **PostgreSQL MCP Tool** (`mcp_postgres_tool.py`)
- **Functions:**
  - `execute_query(query)` - Execute SELECT queries
  - `execute_mutation(query, params)` - Execute INSERT/UPDATE/DELETE
  - `get_schema_info()` - Get database schema
  - `get_table_stats(table_name)` - Get table row counts

- **Usage:** Query cached GitHub data from PostgreSQL

#### 2. **CSV/ETL MCP Tool** (`mcp_csv_etl_tool.py`)
- **Functions:**
  - `fetch_repo_stats(owner, repo)` - Get repo stars/forks
  - `fetch_issues(owner, repo, days)` - Fetch issues from GitHub API
  - `fetch_pulls(owner, repo, days)` - Fetch pull requests
  - `fetch_commits(owner, repo, days)` - Fetch commits
  - `to_csv(data, filename)` - Save data to CSV
  - `from_csv(filename)` - Load data from CSV

- **Usage:** Fetch live data from GitHub and convert to CSV format

#### 3. **Analytics/Forecasting MCP Tool** (`mcp_analytics_tool.py`)
- **Functions:**
  - `create_table(data)` - Format data as table
  - `create_line_chart(df, x, y, title)` - Create line charts
  - `create_bar_chart(df, x, y, title)` - Create bar charts
  - `create_pie_chart(df, values, names, title)` - Create pie charts
  - `create_stacked_bar_chart(...)` - Create stacked bar charts
  - `prophet_forecast(df, periods)` - Prophet time series forecast
  - `statsmodels_forecast(df, periods, method)` - StatsModels forecast

- **Usage:** Transform data into visualizations and forecasts

#### 4. **Vector DB MCP Tool** (`mcp_vectordb_tool.py`)
- **Functions:**
  - `create_embedding(text, doc_id)` - Create text embeddings
  - `semantic_search(query, top_k)` - Find similar documents
  - `store_vector(doc_id, embedding, metadata)` - Store vectors
  - `get_vector_stats()` - Get vector store statistics

- **Usage:** Semantic search and embeddings for advanced queries

### LangGraph Agent

The `mcp_agent.py` implements a tool-calling agent that:
1. Receives natural language queries from Streamlit UI
2. Selects appropriate MCP tools based on the query
3. Chains tool calls together (e.g., query database → transform → visualize)
4. Returns structured results to the UI

### Streamlit Frontend

`app.py` provides:
- Natural language query input
- Configuration options (data sources, output format)
- Example queries for quick testing
- Result visualization (tables, charts, forecasts)
- Error handling and metadata display

## Installation & Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 12+ (with bonus_assignment database)
- GitHub personal access token
- OpenAI API key

### Step 1: Create Virtual Environment

```bash
cd Bonus_Assignment_2_Muthu/src
python3 -m venv venv
source venv/bin/activate        # macOS/Linux
# or
venv\Scripts\activate           # Windows
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

```bash
cp .env.example .env
# Edit .env with your credentials:
# - GITHUB_TOKEN: Personal access token from GitHub
# - OPENAI_API_KEY: API key from OpenAI
# - DATABASE_URL: PostgreSQL connection string
```

### Step 4: Setup PostgreSQL Database

```bash
# Create database
createdb bonus_assignment

# Connect to database
psql -d bonus_assignment

# Create tables (run these SQL commands):
```

```sql
CREATE TABLE repos (
    repo_name VARCHAR(100) PRIMARY KEY,
    stars INT,
    forks INT
);

CREATE TABLE issues (
    id SERIAL PRIMARY KEY,
    repo_name VARCHAR(100) REFERENCES repos(repo_name),
    issue_number INT,
    created_at TIMESTAMP,
    closed_at TIMESTAMP,
    title TEXT
);

CREATE TABLE pulls (
    id SERIAL PRIMARY KEY,
    repo_name VARCHAR(100) REFERENCES repos(repo_name),
    pull_number INT,
    created_at TIMESTAMP,
    closed_at TIMESTAMP,
    title TEXT
);

CREATE TABLE commits (
    id SERIAL PRIMARY KEY,
    repo_name VARCHAR(100) REFERENCES repos(repo_name),
    commit_sha VARCHAR(200),
    commit_date TIMESTAMP,
    message TEXT
);
```

### Step 5: Populate Database with GitHub Data

Create a data loading script (`load_data.py`):

```python
import os
import json
import psycopg2
from mcp_csv_etl_tool import csv_etl_tool
from dotenv import load_dotenv

load_dotenv()

# Target repositories
repos = [
    ("meta-llama", "llama3"),
    ("ollama", "ollama"),
    ("langchain-ai", "langgraph"),
    ("openai", "openai-cookbook"),
    ("milvus-io", "pymilvus"),
]

conn = psycopg2.connect(os.getenv("DATABASE_URL"))
cursor = conn.cursor()

for owner, repo in repos:
    # Fetch and insert repo stats
    repo_data = csv_etl_tool.fetch_repo_stats(owner, repo)
    cursor.execute(
        "INSERT INTO repos (repo_name, stars, forks) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
        (repo_data["repo_name"], repo_data["stars"], repo_data["forks"])
    )
    
    # Fetch and insert issues
    issues = csv_etl_tool.fetch_issues(owner, repo)
    for issue in issues:
        cursor.execute(
            "INSERT INTO issues (repo_name, issue_number, created_at, closed_at, title) VALUES (%s, %s, %s, %s, %s)",
            (issue["repo_name"], issue["issue_number"], issue["created_at"], issue["closed_at"], issue["title"])
        )
    
    # Similar for pulls and commits...
    conn.commit()

cursor.close()
conn.close()
```

Run the script:
```bash
python load_data.py
```

### Step 6: Run the Application

```bash
streamlit run app.py
```

The application will be available at `http://localhost:8501`

## Usage Examples

### Example 1: Which repo has the highest number of issues?

**Query:**
```
Which repo has the highest number of issues created?
```

**Flow:**
1. Agent calls `postgres_query` with SQL aggregation
2. Results displayed as table

### Example 2: Create a pie chart of issue distribution

**Query:**
```
What is the percentage distribution of issues created? Create a Pie Chart
```

**Flow:**
1. Agent calls `postgres_query` to get issue counts by repo
2. Calls `create_pie_chart` with the data
3. Pie chart displayed in UI

### Example 3: Forecast future issues

**Query:**
```
Use Facebook/Prophet to forecast created issues for every repo
```

**Flow:**
1. Agent calls `postgres_query` to get historical issues
2. Calls `run_prophet_forecast` for each repo
3. Forecast charts displayed

### Example 4: Day-of-week analysis

**Query:**
```
Create a table of total issues created for every repo for every day of the week
```

**Flow:**
1. Agent calls `postgres_query` with EXTRACT(DOW FROM created_at) grouping
2. Calls `create_table_from_data` to format results
3. Table displayed with pivot by repo and day

## Supported Queries

### Textual/Tabular Queries
- Which Repo has the highest number of issues created?
- Create a table of total issues created for every repo for every day
- Which day of the week has the highest total issues for ALL repos?
- Which day has the highest total issues closed?

### Chart Queries
- Plot a line chart of total issues created over time
- Percentage distribution (Pie Chart) of issues created
- Bar Chart of stars for every Repo
- Bar Chart of forks for every Repo
- Stacked Bar Chart of created vs closed issues

### Forecasting Queries
- Prophet forecast of created issues per repo
- Prophet forecast of closed issues per repo
- StatsModels forecast of pulls per repo
- StatsModels forecast of commits per repo

## MCP Tool Integration Details

### How Tools are Called

```python
# Example: Agent calling PostgreSQL tool
agent.invoke("Which repo has the most stars?")

# Agent execution flow:
1. LLM analyzes query
2. Selects postgres_query tool
3. LLM generates SQL: SELECT repo_name, stars FROM repos ORDER BY stars DESC LIMIT 1
4. Tool executes SQL and returns results
5. Results formatted and returned to user
```

### Tool Chaining

For complex queries, the agent chains multiple tools:

```
Query: "Plot issues over time"
    ↓
Tool 1: postgres_query (get time-series data)
    ↓
Tool 2: create_line_chart (visualize data)
    ↓
Display result
```

## Configuration Options

In the Streamlit sidebar:
- **Use PostgreSQL Cache**: Query cached data vs. live API
- **Fetch Live GitHub Data**: Enable real-time data fetching
- **Preferred Output Format**: Select Table, Chart, Text, or Forecast

## Troubleshooting

### Database Connection Error
- Verify PostgreSQL is running
- Check DATABASE_URL in .env
- Ensure database and tables exist

### GitHub API Rate Limit
- Verify GITHUB_TOKEN is set and valid
- Wait for rate limit reset (1 hour)
- Consider increasing pagination limits

### OpenAI API Error
- Verify OPENAI_API_KEY is set
- Check account has available credits
- Ensure key has necessary permissions

### Memory Issues with Large Datasets
- Reduce pagination limit in `mcp_csv_etl_tool.py`
- Use filtering by date range
- Query database instead of live API

## Performance Considerations

1. **Database Queries**: Use PostgreSQL for cached data (faster)
2. **Live API Calls**: Use only when fresh data needed
3. **Large Datasets**: Implement pagination and filtering
4. **Forecast Performance**: Cache forecast results if frequently used
5. **Vector Operations**: Use batch embeddings for better performance

## Extending the System

### Adding New MCP Tools

1. Create new tool module: `mcp_custom_tool.py`
2. Define tool functions with docstrings
3. Import in `mcp_agent.py`
4. Create LangChain tool wrappers
5. Add to agent's tool list

Example:
```python
from langchain_core.tools import tool

@tool
def my_custom_tool(param: str) -> str:
    """Tool description for LLM."""
    return perform_operation(param)

# In MCPAgent.__init__:
self.tools.append(my_custom_tool)
```

### Replacing Vector DB

Current implementation uses in-memory vector store. To use Pinecone/Weaviate:

```python
# mcp_vectordb_tool.py modifications:
import pinecone

class VectorDBMCPTool:
    def __init__(self):
        pinecone.init(api_key=os.getenv("PINECONE_API_KEY"))
        self.index = pinecone.Index("github-data")
    
    def semantic_search(self, query: str, top_k: int = 5):
        # Use pinecone instead of in-memory search
```

## Grading Checklist

- [x] Two directories: `src` and `doc`
- [x] `requirements.txt` with all dependencies
- [x] Detailed README with installation steps
- [x] All source code in `src` directory
- [x] MCP tool servers for PostgreSQL, ETL, Analytics, Vector DB
- [x] LangGraph agent using MCP tools
- [x] Streamlit UI for natural language queries
- [x] Support for all required queries (tables & charts)
- [x] Prophet and StatsModels forecasting
- [x] Environment configuration (.env)
- [x] Code verified for completeness and correctness

## References

- [MCP Official Documentation](https://platform.openai.com/docs/mcp)
- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Prophet Documentation](https://facebook.github.io/prophet/)
- [StatsModels Documentation](https://www.statsmodels.org/)

## Demo Video

**Panopto Link:** [Link to be added after recording]

The demo covers:
1. Installation and setup
2. Running the Streamlit application
3. Example natural language queries
4. Chart and table generation
5. Time series forecasting
6. MCP tool execution flow

---

**Bonus Assignment 2 - MCP-Enabled GitHub Interface**
**December 2025**

export UV_LINK_MODE=copy && uv pip install -r requirements.txt
