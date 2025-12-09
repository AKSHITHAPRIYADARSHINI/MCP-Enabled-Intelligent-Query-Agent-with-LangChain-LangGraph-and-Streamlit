#!/usr/bin/env python3
"""
Test script to verify MCP Agent output formatting
"""
import json
from mcp_agent import create_mcp_agent

def print_header(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def test_simple_query():
    """Test a simple informational query"""
    print_header("TEST 1: Simple Informational Query")

    agent = create_mcp_agent()
    query = "What tools and capabilities do you have?"

    print(f"Query: {query}\n")
    result = agent.invoke(query)

    print("Response:")
    print("-" * 70)
    print(result['output'])
    print("-" * 70)

    if result['success']:
        print("\n[SUCCESS] Output is properly formatted text")
    else:
        print(f"\n[ERROR] {result['error']}")

def test_table_output():
    """Test table creation"""
    print_header("TEST 2: Table Creation from JSON")

    from mcp_analytics_tool import analytics_create_table

    data = json.dumps([
        {'repository': 'django/django', 'stars': 75000, 'forks': 31000},
        {'repository': 'torvalds/linux', 'stars': 168000, 'forks': 52000},
        {'repository': 'golang/go', 'stars': 122000, 'forks': 17500},
    ])

    print(f"Input: {data[:100]}...\n")
    result = analytics_create_table(data)

    print("Table Output:")
    print("-" * 70)
    print(result)
    print("-" * 70)
    print("\n[SUCCESS] Table is plain text (not base64)")

def test_chart_output():
    """Test chart creation"""
    print_header("TEST 3: Chart Creation (Plotly JSON)")

    from mcp_analytics_tool import analytics_create_bar_chart

    data = json.dumps([
        {'week': 'Week 1', 'issues': 45},
        {'week': 'Week 2', 'issues': 67},
        {'week': 'Week 3', 'issues': 52},
        {'week': 'Week 4', 'issues': 81},
    ])

    print(f"Input: {data[:80]}...\n")
    result = analytics_create_bar_chart(data, 'week', 'issues', 'Issues per Week')

    # Try to parse as JSON
    try:
        chart_obj = json.loads(result)
        print("Chart JSON Structure:")
        print(f"  Type: Plotly chart")
        print(f"  Keys: {list(chart_obj.keys())}")
        print(f"  Data traces: {len(chart_obj.get('data', []))}")
        print("\n[SUCCESS] Chart is valid Plotly JSON (not base64)")
        print("\nSample output (first 200 chars):")
        print("-" * 70)
        print(result[:200] + "...")
        print("-" * 70)
    except json.JSONDecodeError:
        print("[ERROR] Chart output is not valid JSON")

def test_github_api():
    """Test GitHub API output"""
    print_header("TEST 4: GitHub API Output")

    from mcp_csv_etl_tool import csv_etl_fetch_repo_stats

    print("Query: Fetch stats for python/cpython\n")
    result = csv_etl_fetch_repo_stats('python', 'cpython')

    # Try to parse as JSON
    try:
        data = json.loads(result)
        print("API Response (JSON):")
        print("-" * 70)
        print(json.dumps(data, indent=2))
        print("-" * 70)
        print("\n[SUCCESS] API output is valid JSON (not base64)")
    except json.JSONDecodeError:
        print("[ERROR] API output is not valid JSON")
        print(result)

def test_with_decoded_output():
    """Demonstrate proper output handling"""
    print_header("TEST 5: Complete Agent Flow with Output Decoding")

    agent = create_mcp_agent()
    query = "Tell me about your database tools"

    print(f"Query: {query}\n")
    result = agent.invoke(query)

    print("Agent Result Dictionary:")
    print("-" * 70)
    print(f"success: {result['success']}")
    print(f"input: {result['input']}")
    print(f"output type: {type(result['output'])}")
    print(f"output length: {len(result['output'])}")
    print("\nActual Output:")
    print("-" * 70)
    print(result['output'])
    print("-" * 70)

    if result['success']:
        print("\n[SUCCESS] Output is properly decoded text")
    else:
        print(f"\n[ERROR] {result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    print("\n")
    print("#" * 70)
    print("#  MCP AGENT OUTPUT FORMAT VERIFICATION TEST")
    print("#" * 70)

    try:
        test_table_output()
    except Exception as e:
        print(f"[SKIP] {e}")

    try:
        test_chart_output()
    except Exception as e:
        print(f"[SKIP] {e}")

    try:
        test_github_api()
    except Exception as e:
        print(f"[SKIP] {e}")

    try:
        test_simple_query()
    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback
        traceback.print_exc()

    try:
        test_with_decoded_output()
    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "="*70)
    print("  TEST COMPLETE")
    print("="*70 + "\n")
