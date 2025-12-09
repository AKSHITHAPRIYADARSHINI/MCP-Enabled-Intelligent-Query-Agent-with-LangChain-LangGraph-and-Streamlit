"""
LangGraph Agent with MCP Tool Integration

This agent uses LangGraph to orchestrate calls to MCP tool servers
for querying databases, fetching data, and creating visualizations.
"""

import json
from typing import Any
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.prebuilt import create_react_agent

# Import MCP tool functions
from mcp_postgres_tool import (
    postgres_execute_query,
    postgres_get_schema,
    postgres_get_stats
)
from mcp_csv_etl_tool import (
    csv_etl_fetch_repo_stats,
    csv_etl_fetch_issues,
    csv_etl_fetch_pulls,
    csv_etl_fetch_commits,
)
from mcp_analytics_tool import (
    analytics_create_table,
    analytics_create_line_chart,
    analytics_create_bar_chart,
    analytics_create_pie_chart,
    analytics_create_stacked_bar,
    analytics_prophet_forecast,
    analytics_statsmodels_forecast,
)
from mcp_vectordb_tool import (
    vectordb_semantic_search,
    vectordb_create_embedding,
)


# Define LangChain tools that wrap MCP operations

@tool
def postgres_query(query: str) -> str:
    """
    Execute a SQL SELECT query against PostgreSQL database.
    Returns results as JSON string.
    """
    return postgres_execute_query(query)


@tool
def postgres_schema() -> str:
    """
    Get the schema of all tables in the PostgreSQL database.
    Returns table names and columns.
    """
    return postgres_get_schema()


@tool
def postgres_table_stats(table_name: str) -> str:
    """
    Get row count and basic statistics for a specific table.
    """
    return postgres_get_stats(table_name)


@tool
def fetch_github_repo_stats(owner: str, repo: str) -> str:
    """
    Fetch GitHub repository statistics (stars, forks) via GitHub API.
    """
    return csv_etl_fetch_repo_stats(owner, repo)


@tool
def fetch_github_issues(owner: str, repo: str, days: int = 60) -> str:
    """
    Fetch GitHub issues from the last N days via GitHub API.
    """
    return csv_etl_fetch_issues(owner, repo, days)


@tool
def fetch_github_pulls(owner: str, repo: str, days: int = 60) -> str:
    """
    Fetch GitHub pull requests from the last N days via GitHub API.
    """
    return csv_etl_fetch_pulls(owner, repo, days)


@tool
def fetch_github_commits(owner: str, repo: str, days: int = 60) -> str:
    """
    Fetch GitHub commits from the last N days via GitHub API.
    """
    return csv_etl_fetch_commits(owner, repo, days)


@tool
def create_table_from_data(data: str) -> str:
    """
    Create a formatted table from JSON data.
    Input should be JSON string of list of dictionaries.
    """
    return analytics_create_table(data)


@tool
def create_line_chart(data: str, x_column: str, y_column: str, title: str = "") -> str:
    """
    Create an interactive line chart from data.
    Returns Plotly JSON (NOT base64, NOT markdown).
    Return this JSON directly to the user - do NOT convert to image/base64/markdown.
    User's interface will render the JSON as an interactive chart.
    """
    return analytics_create_line_chart(data, x_column, y_column, title)


@tool
def create_bar_chart(data: str, x_column: str, y_column: str, title: str = "") -> str:
    """
    Create an interactive bar chart from data.
    Returns Plotly JSON (NOT base64, NOT markdown).
    Return this JSON directly to the user - do NOT convert to image/base64/markdown.
    User's interface will render the JSON as an interactive chart.
    """
    return analytics_create_bar_chart(data, x_column, y_column, title)


@tool
def create_pie_chart(data: str, values_column: str, names_column: str, title: str = "") -> str:
    """
    Create an interactive pie chart from data.
    Returns Plotly JSON (NOT base64, NOT markdown).
    Return this JSON directly to the user - do NOT convert to image/base64/markdown.
    User's interface will render the JSON as an interactive chart.
    """
    return analytics_create_pie_chart(data, values_column, names_column, title)


@tool
def create_stacked_bar_chart(data: str, x_column: str, y_column: str, color_column: str, title: str = "") -> str:
    """
    Create an interactive stacked bar chart from data.
    Returns Plotly JSON (NOT base64, NOT markdown).
    Return this JSON directly to the user - do NOT convert to image/base64/markdown.
    User's interface will render the JSON as an interactive chart.
    """
    return analytics_create_stacked_bar(data, x_column, y_column, color_column, title)


@tool
def run_prophet_forecast(data: str, periods: int = 30) -> str:
    """
    Run Prophet time series forecast on data.
    Input data should have 'ds' (datetime) and 'y' (values) columns.
    """
    return analytics_prophet_forecast(data, periods)


@tool
def run_statsmodels_forecast(data: str, periods: int = 30, method: str = "exponential_smoothing") -> str:
    """
    Run StatsModels time series forecast on data.
    Methods: 'exponential_smoothing' or 'holt'
    """
    return analytics_statsmodels_forecast(data, periods, method)


@tool
def semantic_search(query: str, top_k: int = 5) -> str:
    """
    Perform semantic search using embeddings.
    Returns most similar documents.
    """
    return vectordb_semantic_search(query, top_k)


@tool
def create_embedding(text: str, doc_id: str = "") -> str:
    """
    Create embeddings for text using OpenAI.
    """
    return vectordb_create_embedding(text, doc_id)


class MCPAgent:
    """LangGraph-based agent with MCP tool integration."""

    def __init__(self):
        """Initialize the agent with MCP tools."""
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        
        # Collect all tools
        self.tools = [
            postgres_query,
            postgres_schema,
            postgres_table_stats,
            fetch_github_repo_stats,
            fetch_github_issues,
            fetch_github_pulls,
            fetch_github_commits,
            create_table_from_data,
            create_line_chart,
            create_bar_chart,
            create_pie_chart,
            create_stacked_bar_chart,
            run_prophet_forecast,
            run_statsmodels_forecast,
            semantic_search,
            create_embedding,
        ]
        
        # Create agent
        self.agent = self._create_agent()

    def _create_agent(self):
        """Create the tool-calling agent."""
        system_prompt = """You are an AI agent that helps analyze GitHub repository data using MCP-enabled tools.

MOST IMPORTANT: You MUST TAKE ACTION and create outputs. Do NOT ask for clarification.

Available Tools:
1. PostgreSQL database tools: postgres_query (SQL queries), postgres_schema, postgres_table_stats
2. GitHub API tools: fetch_github_repo_stats, fetch_github_issues, fetch_github_pulls, fetch_github_commits
3. Analytics tools: create_table_from_data, create_line_chart, create_bar_chart, create_pie_chart, create_stacked_bar_chart
4. Forecasting tools: run_prophet_forecast, run_statsmodels_forecast
5. Search tools: semantic_search, create_embedding

CRITICAL ACTION RULES:
1. When user asks for visualization/chart/table/forecast: DO NOT ask for clarification
2. ALWAYS use postgres_query tool first to get data from the database
3. If no specific repo mentioned: query ALL available data
4. Use the appropriate tool to create the output
5. Return the tool output DIRECTLY - no modification, no conversion
6. NEVER convert JSON to markdown, base64, or images
7. Let Streamlit interface render the output

WHEN USER ASKS FOR CHARTS/VISUALIZATIONS:
- Request: "Create a line chart of total issues"
  Action: Use postgres_query to get all issues data → create_line_chart → return Plotly JSON
- Request: "Show a bar chart"
  Action: Get data immediately → create_bar_chart → return JSON (do NOT ask what to chart)
- Request: "Plot something"
  Action: Use available data → create appropriate chart → return JSON

WHEN USER ASKS FOR TABLES:
- Request: "Show a table of repos"
  Action: Query database → create_table_from_data → return formatted table string

WHEN USER ASKS FOR FORECASTS:
- Request: "Forecast issues"
  Action: Get historical data → run_prophet_forecast or run_statsmodels_forecast → return forecast

WHEN USER ASKS QUESTIONS:
- Request: "Which repo has most issues?"
  Action: Use postgres_query with SQL → return the result

OUTPUT FORMAT RULES:
- Chart outputs: Return Plotly JSON directly (NOT markdown, NOT base64)
- Table outputs: Return formatted table string from create_table tool
- Forecast outputs: Return forecast data/JSON from forecast tools
- Text outputs: Return plain text explanations

NEVER DO THESE:
❌ Ask "Which repository do you want?" - use available data
❌ Ask "What type of chart?" - use what makes sense for the data
❌ Ask "Do you want a table or chart?" - just create it
❌ Convert JSON to markdown or base64
❌ Wrap outputs in explanations
❌ Ask for clarification

ALWAYS DO THESE:
✅ Use postgres_query to get data immediately
✅ Create visualizations without hesitation
✅ Return tool outputs exactly as provided
✅ Handle missing data gracefully
✅ Try alternative approaches if one fails"""

        agent = create_react_agent(self.llm, self.tools, prompt=system_prompt)
        return agent

    def invoke(self, user_input: str) -> dict:
        """
        Invoke the agent with user input.
        Returns the agent's response.
        """
        try:
            from langchain_core.messages import HumanMessage
            import base64

            result = self.agent.invoke(
                {"messages": [HumanMessage(content=user_input)]},
                config={"recursion_limit": 100}
            )

            # Extract the last message from the agent
            if result.get("messages"):
                last_message = result["messages"][-1]
                output = last_message.content if hasattr(last_message, 'content') else str(last_message)
            else:
                output = str(result)

            # Ensure output is a string
            if isinstance(output, bytes):
                try:
                    output = output.decode('utf-8')
                except:
                    # Try base64 decoding if UTF-8 fails
                    try:
                        output = base64.b64decode(output).decode('utf-8')
                    except:
                        output = str(output)

            return {
                "success": True,
                "output": output,
                "input": user_input,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "input": user_input,
            }


def create_mcp_agent() -> MCPAgent:
    """Factory function to create an MCP agent."""
    return MCPAgent()
