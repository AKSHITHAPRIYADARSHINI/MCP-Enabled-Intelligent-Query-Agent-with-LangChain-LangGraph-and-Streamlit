#!/usr/bin/env python3
"""
Diagnostic script to test each MCP tool in isolation
"""
import time
import sys
import json
from dotenv import load_dotenv

load_dotenv()

def test_postgres():
    """Test PostgreSQL connection"""
    print("\n[TEST 1] PostgreSQL Connection...")
    try:
        from mcp_postgres_tool import postgres_get_schema
        start = time.time()
        result = postgres_get_schema()
        elapsed = time.time() - start
        print(f"[OK] PostgreSQL schema query: {elapsed:.2f}s")
        print(f"  Result: {result[:100]}...")
        return True
    except Exception as e:
        print(f"[FAIL] PostgreSQL FAILED: {e}")
        return False

def test_github_api():
    """Test GitHub API"""
    print("\n[TEST 2] GitHub API (Repo Stats)...")
    try:
        from mcp_csv_etl_tool import csv_etl_fetch_repo_stats
        start = time.time()
        result = csv_etl_fetch_repo_stats("python", "cpython")
        elapsed = time.time() - start
        print(f"[OK] GitHub API repo stats: {elapsed:.2f}s")
        print(f"  Result: {result[:100]}...")
        return True
    except Exception as e:
        print(f"[FAIL] GitHub API FAILED: {e}")
        return False

def test_llm():
    """Test LLM initialization"""
    print("\n[TEST 3] LLM (ChatOpenAI)...")
    try:
        from langchain_openai import ChatOpenAI
        start = time.time()
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        elapsed = time.time() - start
        print(f"[OK] LLM initialization: {elapsed:.2f}s")

        # Try a simple invocation
        start = time.time()
        response = llm.invoke("Say hello")
        elapsed = time.time() - start
        print(f"[OK] LLM inference: {elapsed:.2f}s")
        print(f"  Response: {response.content[:50]}...")
        return True
    except Exception as e:
        print(f"[FAIL] LLM FAILED: {e}")
        return False

def test_mcp_agent():
    """Test full MCP agent"""
    print("\n[TEST 4] Full MCP Agent...")
    try:
        from mcp_agent import create_mcp_agent
        start = time.time()
        agent = create_mcp_agent()
        elapsed = time.time() - start
        print(f"[OK] Agent initialization: {elapsed:.2f}s")

        # Try simple query
        start = time.time()
        result = agent.invoke("Hello, what can you do?")
        elapsed = time.time() - start
        print(f"[OK] Agent simple query: {elapsed:.2f}s")
        print(f"  Success: {result['success']}")
        if result['success']:
            print(f"  Output: {result['output'][:100]}...")
        else:
            print(f"  Error: {result.get('error', 'Unknown')[:100]}...")
        return result['success']
    except Exception as e:
        print(f"[FAIL] MCP Agent FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_prophet():
    """Test Prophet forecasting (SLOW)"""
    print("\n[TEST 5] Prophet Forecasting (WARNING: SLOW)...")
    try:
        import json
        import pandas as pd
        from prophet import Prophet

        # Create sample data
        data = [
            {"ds": "2024-01-01", "y": 10},
            {"ds": "2024-01-02", "y": 15},
            {"ds": "2024-01-03", "y": 12},
            {"ds": "2024-01-04", "y": 20},
            {"ds": "2024-01-05", "y": 18},
        ]

        start = time.time()
        df = pd.DataFrame(data)
        df['ds'] = pd.to_datetime(df['ds'])

        model = Prophet(interval_width=0.95)
        model.fit(df)

        future = model.make_future_dataframe(periods=3)
        forecast = model.predict(future)

        elapsed = time.time() - start
        print(f"[OK] Prophet forecast (5-day data, 3-day prediction): {elapsed:.2f}s")
        print(f"  Forecast rows: {len(forecast)}")
        return True
    except Exception as e:
        print(f"[FAIL] Prophet FAILED: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("MCP TOOLS DIAGNOSTIC TEST")
    print("=" * 60)

    results = {}

    # Run tests
    results['postgres'] = test_postgres()
    results['github'] = test_github_api()
    results['llm'] = test_llm()
    results['prophet'] = test_prophet()
    results['agent'] = test_mcp_agent()

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    print(f"Passed: {passed}/{total}")

    for test, result in results.items():
        status = "OK" if result else "FAIL"
        print(f"  [{status}] {test.upper()}")

    print("\n" + "=" * 60)
    if passed == total:
        print("ALL TESTS PASSED!")
    else:
        print("SOME TESTS FAILED - Check errors above")
    print("=" * 60)
