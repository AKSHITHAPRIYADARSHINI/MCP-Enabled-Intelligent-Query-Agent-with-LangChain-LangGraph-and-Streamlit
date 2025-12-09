#!/usr/bin/env python3
"""
Streamlit test app to verify MCP agent output formatting
Run with: streamlit run test_streamlit_app.py
"""
import streamlit as st
import json
import pandas as pd
import plotly.graph_objects as go
import time
from mcp_agent import create_mcp_agent

st.set_page_config(
    page_title="MCP Agent - Output Test",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 MCP Agent - Output Formatting Test")

st.write("""
This page tests the MCP agent output formatting to ensure all outputs are:
- ✅ Properly decoded (not base64)
- ✅ Correctly identified (text, JSON, chart, table)
- ✅ Beautifully displayed in Streamlit
""")

# Cache agent
@st.cache_resource
def get_agent():
    return create_mcp_agent()

# Test queries
st.subheader("Test Queries")

col1, col2, col3 = st.columns(3)

test_queries = {
    "What can you do?": "Ask about capabilities",
    "Fetch python/cpython stats": "Test GitHub API",
    "Show database schema": "Test database query"
}

selected_query = None

with col1:
    if st.button("Capabilities", use_container_width=True):
        selected_query = "What are your capabilities?"

with col2:
    if st.button("GitHub API", use_container_width=True):
        selected_query = "Fetch repository stats for python/cpython"

with col3:
    if st.button("Database", use_container_width=True):
        selected_query = "Tell me about the database schema and structure"

# Manual query input
st.write("---")
manual_query = st.text_input("Or enter your own query:", placeholder="e.g., What tools do you have?")

if manual_query:
    selected_query = manual_query
elif selected_query is None:
    selected_query = st.session_state.get("last_query", None)

# Run agent if query selected
if selected_query:
    st.session_state.last_query = selected_query

    st.write("---")
    st.subheader(f"Query: {selected_query}")

    with st.spinner("Processing query..."):
        agent = get_agent()
        start_time = time.time()
        result = agent.invoke(selected_query)
        elapsed = time.time() - start_time

    # Show timing
    st.metric("Response Time", f"{elapsed:.2f}s")

    if result["success"]:
        st.success("✅ Query processed successfully!")

        output = result.get("output", "")

        st.write("---")
        st.subheader("Output")

        # Try to parse as JSON
        displayed = False
        try:
            parsed = json.loads(output)

            # Check if it's a Plotly chart
            if isinstance(parsed, dict) and "data" in parsed and "layout" in parsed:
                st.write("📈 Interactive Chart (Plotly JSON)")
                st.plotly_chart(parsed, use_container_width=True)
                displayed = True

            # Check if it's a list of dicts (table)
            elif isinstance(parsed, list) and len(parsed) > 0 and isinstance(parsed[0], dict):
                st.write("📊 Data Table (JSON Array)")
                df = pd.DataFrame(parsed)
                st.dataframe(df, use_container_width=True)
                displayed = True

            # Check if it's JSON object with status
            elif isinstance(parsed, dict):
                st.write("📋 API Response (JSON Object)")
                st.json(parsed)
                displayed = True

        except (json.JSONDecodeError, ValueError):
            pass

        # If not JSON, check if it's formatted table
        if not displayed and '\n' in output and '  ' in output:
            st.write("📊 Formatted Text Table")
            st.code(output, language="text")
            displayed = True

        # Default: show as plain text
        if not displayed:
            st.write("💬 Text Response")
            st.write(output)

        # Show metadata
        with st.expander("📌 Metadata"):
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Response Type", type(result['output']).__name__)
            with col2:
                st.metric("Output Length", len(result['output']))

    else:
        st.error(f"Error: {result.get('error', 'Unknown error')}")

        with st.expander("Error Details"):
            st.code(str(result), language="json")

st.write("---")
st.info("""
**Output Format Support:**
- ✅ Plain text responses (questions, descriptions)
- ✅ Plotly JSON charts (interactive visualizations)
- ✅ JSON arrays and objects (API responses, tables)
- ✅ Formatted text tables (pandas output)
- ✅ Base64 decoding (fallback)
""")
