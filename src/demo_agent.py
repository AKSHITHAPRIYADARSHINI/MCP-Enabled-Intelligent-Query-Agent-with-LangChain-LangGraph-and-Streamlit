"""
Demo MCP Agent with Sample Data
This version bypasses database requirements and demonstrates all output types
"""
import json
from typing import Any
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

# Sample data generators
SAMPLE_REPOS = [
    {"repo_name": "django/django", "stars": 75000, "forks": 31000, "issues": 1250},
    {"repo_name": "torvalds/linux", "stars": 168000, "forks": 52000, "issues": 850},
    {"repo_name": "golang/go", "stars": 122000, "forks": 17500, "issues": 500},
    {"repo_name": "kubernetes/kubernetes", "stars": 106000, "forks": 38500, "issues": 2100},
    {"repo_name": "python/cpython", "stars": 70000, "forks": 33000, "issues": 800},
]

SAMPLE_ISSUES = [
    {"date": "2024-01-01", "repo": "django/django", "issues_created": 15, "issues_closed": 12},
    {"date": "2024-01-02", "repo": "django/django", "issues_created": 22, "issues_closed": 18},
    {"date": "2024-01-03", "repo": "django/django", "issues_created": 18, "issues_closed": 15},
    {"date": "2024-01-04", "repo": "django/django", "issues_created": 25, "issues_closed": 20},
    {"date": "2024-01-05", "repo": "django/django", "issues_created": 30, "issues_closed": 25},
]

# Tool definitions
@tool
def get_all_repos() -> str:
    """Get all repositories with their statistics"""
    return json.dumps(SAMPLE_REPOS)

@tool
def get_issues_data() -> str:
    """Get issues data over time"""
    return json.dumps(SAMPLE_ISSUES)

@tool
def create_bar_chart(data: str, x_col: str, y_col: str, title: str = "") -> str:
    """Create a Plotly bar chart from data"""
    try:
        import pandas as pd
        import plotly.express as px

        data_list = json.loads(data)
        df = pd.DataFrame(data_list)

        fig = px.bar(df, x=x_col, y=y_col, title=title)
        return fig.to_json()
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def create_line_chart(data: str, x_col: str, y_col: str, title: str = "") -> str:
    """Create a Plotly line chart from data"""
    try:
        import pandas as pd
        import plotly.express as px

        data_list = json.loads(data)
        df = pd.DataFrame(data_list)

        fig = px.line(df, x=x_col, y=y_col, title=title)
        return fig.to_json()
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def create_table(data: str) -> str:
    """Create a formatted table from data"""
    try:
        import pandas as pd

        data_list = json.loads(data)
        df = pd.DataFrame(data_list)
        return df.to_string(index=False)
    except Exception as e:
        return f"Error: {str(e)}"

class DemoAgent:
    """Demo agent with sample data"""

    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        self.tools = [
            get_all_repos,
            get_issues_data,
            create_bar_chart,
            create_line_chart,
            create_table,
        ]
        self.agent = self._create_agent()

    def _create_agent(self):
        """Create the agent"""
        system_prompt = """You are an analytics agent with demo data about GitHub repositories.

CRITICAL INSTRUCTIONS:
- You MUST take action and create outputs immediately
- Do NOT ask for clarification or more information
- Do NOT explain your actions
- Just return the output from the tools you call

TOOLS AVAILABLE:
Tool 1: get_all_repos() - Returns JSON string with all repositories data
Tool 2: get_issues_data() - Returns JSON string with issues over time
Tool 3: create_bar_chart(data, x_col, y_col, title) - Returns Plotly JSON chart
Tool 4: create_line_chart(data, x_col, y_col, title) - Returns Plotly JSON chart
Tool 5: create_table(data) - Returns formatted table string

EXACT ACTIONS FOR EACH REQUEST:

If user says "table", "show", "display", "list", "data":
  ACTION:
    1. Call: get_all_repos()
    2. Call: create_table(RESULT_FROM_STEP_1)
    3. Return the table string from create_table

If user says "bar", "chart", "forks", "stars", "issues" (not about time):
  ACTION:
    1. Call: get_all_repos()
    2. Call: create_bar_chart(RESULT_FROM_STEP_1, "repo_name", "forks", "Repositories")
    3. Return the JSON from create_bar_chart

If user says "line", "over time", "created", "timeline", "trend":
  ACTION:
    1. Call: get_issues_data()
    2. Call: create_line_chart(RESULT_FROM_STEP_1, "date", "issues_created", "Issues Over Time")
    3. Return the JSON from create_line_chart

RESPONSE RULES:
- Output is the ONLY thing you return
- NO explanations before or after
- NO markdown wrapping
- NO base64 encoding
- Just the raw tool output

EXAMPLES OF WHAT TO DO:
Input: "Create a bar chart of forks for every repo"
→ Use get_all_repos() → Use create_bar_chart() → Return JSON

Input: "Show a line chart of issues created over time"
→ Use get_issues_data() → Use create_line_chart() → Return JSON

Input: "Create a table of all repositories"
→ Use get_all_repos() → Use create_table() → Return table string

EXAMPLES OF WHAT NOT TO DO:
❌ "I would need..." - Just do it
❌ "Here is a table:" - Just return the table
❌ "Let me create..." - Don't explain
❌ "Sorry, need more steps" - Keep trying
❌ Markdown formatting - Return raw output"""

        agent = create_react_agent(self.llm, self.tools, prompt=system_prompt)
        return agent

    def invoke(self, user_input: str) -> dict:
        """Invoke the agent"""
        try:
            from langchain_core.messages import HumanMessage
            import base64

            result = self.agent.invoke(
                {"messages": [HumanMessage(content=user_input)]},
                config={"recursion_limit": 100}
            )

            # Extract output
            if result.get("messages"):
                last_message = result["messages"][-1]
                output = last_message.content if hasattr(last_message, 'content') else str(last_message)
            else:
                output = str(result)

            # Handle bytes
            if isinstance(output, bytes):
                try:
                    output = output.decode('utf-8')
                except:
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

def create_demo_agent():
    """Factory function"""
    return DemoAgent()

if __name__ == "__main__":
    agent = create_demo_agent()

    # Test queries
    test_queries = [
        "Create a bar chart of forks for every repo",
        "Show a line chart of issues created over time",
        "Create a table of all repositories",
    ]

    for query in test_queries:
        print(f"\nQuery: {query}")
        print("-" * 70)
        result = agent.invoke(query)

        if result['success']:
            output = result['output']
            if output.startswith('{'):
                import json as j
                try:
                    parsed = j.loads(output)
                    print(f"✅ Plotly chart with {len(parsed.get('data', []))} traces")
                except:
                    print(f"Response: {output[:100]}...")
            else:
                print(output[:200])
        else:
            print(f"Error: {result['error']}")
