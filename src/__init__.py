"""
Bonus Assignment 2 - MCP-Enabled GitHub Analytics Agent

A modernized refactor of Bonus Assignment 1 using Model Context Protocol (MCP)
for improved modularity and scalability.

Components:
- mcp_postgres_tool: PostgreSQL database access
- mcp_csv_etl_tool: GitHub API data fetching
- mcp_analytics_tool: Data visualization and forecasting
- mcp_vectordb_tool: Embeddings and semantic search
- mcp_agent: LangGraph agent orchestrating MCP tools
- app: Streamlit user interface
"""

__version__ = "2.0.0"
__author__ = ""
__course__ = "Software Project Management"

from mcp_agent import create_mcp_agent

__all__ = ["create_mcp_agent"]
