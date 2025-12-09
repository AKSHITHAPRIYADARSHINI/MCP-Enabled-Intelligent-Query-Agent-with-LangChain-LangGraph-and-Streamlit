"""Simple Streamlit app to demonstrate chart rendering"""
import streamlit as st
import json
import time

st.set_page_config(page_title="GitHub Analytics Demo", layout="wide")

st.title("📊 GitHub Analytics Agent - Live Demo")

st.markdown("""
This app demonstrates the MCP Agent creating interactive charts from GitHub data.
""")

# Create two columns
col1, col2 = st.columns(2)

# Demo 1: Bar Chart
with col1:
    st.subheader("Bar Chart: Forks per Repository")
    
    # Simulated Plotly JSON output from agent
    bar_chart_json = '''{"config": {"responsive": true, "displayModeBar": false}, "data": [{"alignmentgroup": "True", "hovertemplate": "repo_name=%{x}<br>forks=%{y}<extra></extra>", "legendgroup": "", "marker": {"color": "#636EFA", "pattern": {"shape": ""}}, "name": "", "offsetgroup": "", "orientation": "v", "showlegend": false, "type": "bar", "x": ["django/django", "torvalds/linux", "golang/go", "kubernetes/kubernetes", "python/cpython"], "xaxis": "x", "y": [31000, 52000, 17500, 38500, 33000], "yaxis": "y"}], "layout": {"barmode": "relative", "hovermode": "closest", "margin": {"b": 20, "l": 0, "r": 0, "t": 20}, "paper_bgcolor": "rgba(0,0,0,0)", "plot_bgcolor": "rgba(0,0,0,0)", "showlegend": false, "template": "plotly_white", "title": {"text": ""}, "xaxis": {"anchor": "y", "domain": [0.0, 1.0], "side": "bottom", "title": {"text": "repo_name"}}, "yaxis": {"anchor": "x", "domain": [0.0, 1.0], "side": "left", "title": {"text": "forks"}}}, "version": "4.17.0"}'''
    
    try:
        chart_data = json.loads(bar_chart_json)
        st.plotly_chart(chart_data, use_container_width=True)
        st.success("✅ Bar chart rendered from Plotly JSON")
    except json.JSONDecodeError:
        st.error("Failed to parse chart JSON")

# Demo 2: Line Chart
with col2:
    st.subheader("Line Chart: Issues Over Time")
    
    line_chart_json = '''{"config": {"responsive": true, "displayModeBar": false}, "data": [{"hovertemplate": "date=%{x}<br>issues_created=%{y}<extra></extra>", "legendgroup": "", "line": {"color": "#636EFA", "dash": "solid"}, "mode": "lines", "name": "", "showlegend": false, "type": "scatter", "x": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"], "xaxis": "x", "y": [15, 22, 18, 25, 30], "yaxis": "y"}], "layout": {"hovermode": "closest", "margin": {"b": 20, "l": 0, "r": 0, "t": 20}, "paper_bgcolor": "rgba(0,0,0,0)", "plot_bgcolor": "rgba(0,0,0,0)", "showlegend": false, "template": "plotly_white", "title": {"text": ""}, "xaxis": {"anchor": "y", "domain": [0.0, 1.0], "side": "bottom", "title": {"text": "date"}}, "yaxis": {"anchor": "x", "domain": [0.0, 1.0], "side": "left", "title": {"text": "issues_created"}}}, "version": "4.17.0"}'''
    
    try:
        chart_data = json.loads(line_chart_json)
        st.plotly_chart(chart_data, use_container_width=True)
        st.success("✅ Line chart rendered from Plotly JSON")
    except json.JSONDecodeError:
        st.error("Failed to parse chart JSON")

# Demo 3: Table
st.subheader("Data Table: Repository Information")

table_text = """repo_name          stars    forks    issues
django/django      75000    31000    1250
torvalds/linux    168000    52000    850
golang/go         122000    17500    500
kubernetes/kubernetes    106000    38500    2100
python/cpython     70000    33000    800"""

st.code(table_text, language="text")
st.success("✅ Table rendered from formatted text")

st.divider()

st.markdown("""
## How This Works

1. **Agent receives your query** (e.g., "Create a bar chart of forks")
2. **Agent calls tools**:
   - `get_all_repos()` → Returns sample repository data
   - `create_bar_chart()` → Generates Plotly JSON
3. **Plotly JSON is returned** (NOT base64, NOT markdown)
4. **Streamlit renders** the interactive chart automatically

### Key Features
- ✅ Interactive charts (zoom, pan, hover)
- ✅ Proper JSON output format
- ✅ No base64 encoding
- ✅ No markdown conversion
- ✅ Automatic format detection
""")
