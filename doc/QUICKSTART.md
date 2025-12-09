# Quick Start Guide - Bonus Assignment 2

## 5-Minute Setup

### 1. Clone/Extract the Assignment
```bash
cd Bonus_Assignment_2_Muthu/src
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate on Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
# Copy template
cp .env.example .env

# Edit .env with your credentials:
# GITHUB_TOKEN=your_github_token_here
# OPENAI_API_KEY=your_openai_key_here
# DATABASE_URL=postgresql://user:pass@localhost:5432/bonus_assignment
```

### 5. Setup PostgreSQL Database
```bash
# Create database
createdb bonus_assignment

# Create tables
psql -d bonus_assignment < setup_db.sql
```

### 6. Run the Application
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## Usage Examples

### Example 1: Simple Table Query
```
Query: "Which repo has the highest number of issues created?"
Expected Output: Table showing repo names with issue counts
```

### Example 2: Chart Visualization
```
Query: "Create a Bar Chart of stars for every Repo"
Expected Output: Interactive bar chart showing stars per repository
```

### Example 3: Time Series Forecast
```
Query: "Use Prophet to forecast created issues for every repo"
Expected Output: Line chart with historical data and 30-day forecast
```

## System Requirements

- **Python**: 3.11 or higher
- **PostgreSQL**: 12 or higher
- **Memory**: 2GB minimum (4GB recommended)
- **API Keys**: GitHub token, OpenAI API key

## MCP Tools Overview

Your agent has access to these MCP tools:

**Database Tools**:
- `postgres_query` - Execute SQL queries
- `postgres_schema` - Get database schema
- `postgres_table_stats` - Get table statistics

**Data Fetching**:
- `fetch_github_repo_stats` - Get repo stars/forks
- `fetch_github_issues` - Get issues from GitHub
- `fetch_github_pulls` - Get pull requests
- `fetch_github_commits` - Get commits

**Visualization**:
- `create_table_from_data` - Format as table
- `create_line_chart` - Line charts
- `create_bar_chart` - Bar charts
- `create_pie_chart` - Pie charts
- `create_stacked_bar_chart` - Stacked bars

**Forecasting**:
- `run_prophet_forecast` - Prophet time series
- `run_statsmodels_forecast` - StatsModels forecast

**Semantic Search**:
- `semantic_search` - Find similar documents
- `create_embedding` - Create text embeddings

## Troubleshooting

### "Database connection failed"
1. Verify PostgreSQL is running: `psql -U postgres`
2. Check DATABASE_URL in .env
3. Ensure database exists: `psql -l | grep bonus_assignment`

### "API key error"
1. Verify GITHUB_TOKEN and OPENAI_API_KEY in .env
2. Test with: `echo $GITHUB_TOKEN`
3. Check API usage limits in respective dashboards

### "Import error: No module named..."
1. Verify venv is activated: `which python`
2. Reinstall requirements: `pip install -r requirements.txt --force-reinstall`

### "Agent timeout"
1. Reduce max_iterations in mcp_agent.py
2. Simplify your query
3. Check for infinite loops in tool responses

## Tips & Tricks

1. **Use table format first**: Verify data before visualization
2. **Start simple**: Test single repos before all repos
3. **Cache live data**: Use PostgreSQL for repeated queries
4. **Check example queries**: Click "Load Example" for templates
5. **Monitor API usage**: GitHub has 5000 req/hour limit

## Next Steps

- Review [README.md](README.md) for detailed documentation
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- Explore example queries in the Streamlit sidebar
- Record your demo video (5-10 minutes)

## Demo Video Checklist

When recording your demo, cover:
- [x] Show installation steps
- [x] Run the Streamlit application
- [x] Execute a table query
- [x] Generate a chart
- [x] Run a forecast
- [x] Show MCP tool execution
- [x] Explain architecture

---

**Quick reference:** Run `streamlit run app.py` to start!
