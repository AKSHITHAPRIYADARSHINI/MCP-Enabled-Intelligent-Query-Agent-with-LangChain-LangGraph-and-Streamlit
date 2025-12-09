"""
Streamlit UI for MCP-Enabled GitHub Analytics Agent

This is the front-end interface for the MCP-based agent system.
"""

import streamlit as st
import json
import pandas as pd
import plotly.graph_objects as go
from mcp_agent import create_mcp_agent

# Page configuration
st.set_page_config(
    page_title="MCP GitHub Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cache the agent to avoid recreating it on every run
@st.cache_resource
def get_agent():
    """Get cached MCP agent instance"""
    return create_mcp_agent()

st.title("📊 MCP-Enabled GitHub Analytics Agent")
st.write(
    "Ask questions about GitHub repositories using natural language. "
    "The agent uses MCP tools to fetch data, query databases, and create visualizations."
)

# Sidebar for configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    st.subheader("Data Sources")
    use_postgres = st.checkbox("Use PostgreSQL Cache", value=True)
    use_live_api = st.checkbox("Fetch Live GitHub Data", value=False)
    
    st.subheader("Output Options")
    output_format = st.multiselect(
        "Preferred output format",
        ["Table", "Chart", "Text", "Forecast"],
        default=["Table", "Chart"]
    )
    
    st.subheader("Demo Queries")
    st.write("Click to try example queries:")

# Main content area
st.header("💬 Ask Your Question")

# Input area
query = st.text_area(
    "Enter your question about GitHub repositories:",
    placeholder="e.g., 'Which repo has the highest number of issues created?' or 'Plot a line chart of total issues created over time'",
    height=100
)

col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    submit_button = st.button("🚀 Run Query", type="primary", use_container_width=True)

with col2:
    clear_button = st.button("🔄 Clear", use_container_width=True)

with col3:
    example_button = st.button("📝 Load Example", use_container_width=True)

# Handle button clicks
if clear_button:
    st.session_state.query = ""
    st.rerun()

if example_button:
    example_queries = [
        "Which repo has the highest number of issues created?",
        "Create a table of total issues created for every repo for every day of the week",
        "Plot a line chart of total issues created over time",
        "What is the percentage distribution of issues created? Create a Pie Chart",
    ]
    st.session_state.selected_example = example_queries[0]
    st.rerun()

# Process query
if submit_button and query.strip():
    st.header("📌 Processing Your Query...")
    
    # Show loading spinner
    with st.spinner("The MCP agent is processing your query..."):
        try:
            # Get cached agent instance
            agent = get_agent()

            # Invoke the agent
            result = agent.invoke(query)
            
            if result["success"]:
                st.success("✅ Query processed successfully!")

                # Display the result
                st.subheader("📋 Agent Response")

                output = result.get("output", "")

                # Try multiple parsing strategies
                displayed = False

                # Strategy 1: Try to parse as JSON (for Plotly charts)
                if not displayed:
                    try:
                        parsed_output = json.loads(output)

                        # Check if it's a plotly chart (has data and layout keys)
                        if isinstance(parsed_output, dict) and "data" in parsed_output and "layout" in parsed_output:
                            st.write("📈 **Interactive Chart:**")
                            st.plotly_chart(parsed_output, use_container_width=True)
                            displayed = True

                        # Check if it's tabular data (list of dicts)
                        elif isinstance(parsed_output, list) and len(parsed_output) > 0 and isinstance(parsed_output[0], dict):
                            st.write("📊 **Data Table:**")
                            df = pd.DataFrame(parsed_output)
                            st.dataframe(df, use_container_width=True)
                            displayed = True

                        # Check if it's a single JSON object with results
                        elif isinstance(parsed_output, dict) and len(parsed_output) > 0:
                            # Check if it looks like API response
                            if any(key in parsed_output for key in ['status', 'success', 'error', 'data']):
                                st.write("📋 **Response:**")
                                st.json(parsed_output)
                                displayed = True

                    except (json.JSONDecodeError, ValueError):
                        pass

                # Strategy 2: Check if it's a formatted table (plain text with spaces)
                if not displayed and '\n' in output and '  ' in output:
                    # Looks like a formatted table
                    st.write("📊 **Formatted Table:**")
                    st.code(output, language="text")
                    displayed = True

                # Strategy 3: Display as plain text (default)
                if not displayed:
                    st.write("**Response:**")
                    st.write(output)
                    displayed = True
                
                # Show metadata
                with st.expander("📌 Query Metadata"):
                    st.write(f"**Input Query:** {result['input']}")
                    st.write(f"**Status:** {'✅ Success' if result['success'] else '❌ Failed'}")
            
            else:
                st.error(f"❌ Error processing query: {result.get('error', 'Unknown error')}")
                with st.expander("Error Details"):
                    st.write(result)
        
        except Exception as e:
            st.error(f"❌ Unexpected error: {str(e)}")
            with st.expander("Error Details"):
                st.exception(e)

elif submit_button:
    st.warning("⚠️ Please enter a question first!")

# Display example queries section
with st.expander("💡 Example Queries"):
    examples = {
        "Table Queries": [
            "Which Repo has the highest number of issues created?",
            "Create a table of the total number of issues created for every repo for every day of the week",
            "Which day of the week has the highest number of total issues created for ALL repos",
            "Which day of the week has the highest number of total issues closed for ALL repos",
        ],
        "Chart Queries": [
            "Plot a line chart of total issues created over time",
            "What is the percentage distribution (create Pie Chart) of issues created",
            "Create a Bar Chart to plot the stars for every Repo",
            "Create a Bar Chart to plot the forks for every Repo",
            "Create a Bar Chart to plot the issues closed for every week for every Repo",
            "A Stack-Bar Chart to plot the created and closed issues for every Repo",
        ],
        "Forecast Queries": [
            "Use Facebook/Prophet package to forecast/chart and plot the created issues for every repo",
            "Use Facebook/Prophet package to forecast/chart and plot the closed issues for every repo",
            "Use StatsModel package to forecast/chart and plot the pulls for every repo",
            "Use StatsModel package to forecast/chart and plot the commits for every repo",
        ]
    }
    
    for category, queries in examples.items():
        st.subheader(f"📌 {category}")
        for i, example_query in enumerate(queries, 1):
            if st.button(f"{i}. {example_query}", key=f"example_{category}_{i}"):
                st.session_state.example_query = example_query
                st.rerun()

# Footer
st.divider()
st.markdown(
    """
    ### About This Application
    
    This is an **MCP-Enabled GitHub Analytics Agent** that uses:
    - **LangGraph** for agentic reasoning and tool orchestration
    - **MCP Tools** for database queries, GitHub API calls, and analytics
    - **Streamlit** for the user interface
    - **PostgreSQL** for caching GitHub data
    - **Prophet & StatsModels** for time series forecasting
    
    **Key Features:**
    - Natural language query processing
    - Real-time data fetching from GitHub API
    - Automatic SQL generation for database queries
    - Interactive charts and visualizations
    - Time series forecasting and predictions
    - Semantic search using embeddings
    
    ---
    *Bonus Assignment 2 - MCP-Enabled GitHub Interface*
    """
)
