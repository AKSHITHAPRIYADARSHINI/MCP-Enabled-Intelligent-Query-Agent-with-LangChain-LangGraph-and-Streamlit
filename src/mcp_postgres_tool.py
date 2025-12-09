"""
PostgreSQL MCP Tool Server

This MCP tool server exposes PostgreSQL database operations (queries, metadata, etc.)
as callable tools for LangChain/LangGraph agents.
"""

import json
import os
from typing import Any, Optional
import psycopg
from psycopg.rows import dict_row


class PostgresMCPTool:
    """PostgreSQL MCP Tool for database operations."""

    def __init__(self, db_url: Optional[str] = None):
        """Initialize PostgreSQL connection."""
        self.db_url = db_url or os.getenv("DATABASE_URL", 
                                          "postgresql://user:password@localhost:5432/bonus_assignment")
        
    def _get_connection(self):
        """Create a database connection."""
        try:
            conn = psycopg.connect(self.db_url)
            return conn
        except Exception as e:
            raise Exception(f"Database connection failed: {str(e)}")

    def execute_query(self, query: str) -> list[dict]:
        """Execute a SELECT query and return results as list of dicts."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(row_factory=dict_row)
            cursor.execute(query)
            results = cursor.fetchall()
            cursor.close()
            conn.close()

            return results if results else []
        except Exception as e:
            return [{"error": str(e)}]

    def execute_mutation(self, query: str, params: tuple = ()) -> dict:
        """Execute INSERT/UPDATE/DELETE and return result."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            rows_affected = cursor.rowcount
            cursor.close()
            conn.close()
            
            return {
                "success": True,
                "rows_affected": rows_affected,
                "message": f"Operation completed. Rows affected: {rows_affected}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_schema_info(self) -> dict:
        """Get database schema information."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Get table names
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
            tables = [row[0] for row in cursor.fetchall()]
            
            schema_info = {}
            for table in tables:
                cursor.execute(f"""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = '{table}'
                """)
                columns = {row[0]: row[1] for row in cursor.fetchall()}
                schema_info[table] = columns
            
            cursor.close()
            conn.close()
            return schema_info
        except Exception as e:
            return {"error": str(e)}

    def get_table_stats(self, table_name: str) -> dict:
        """Get row count and basic stats for a table."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            
            return {
                "table": table_name,
                "row_count": count,
                "status": "success"
            }
        except Exception as e:
            return {"error": str(e)}


# Global tool instance
postgres_tool = PostgresMCPTool()


def postgres_execute_query(query: str) -> str:
    """Tool function for LangChain to execute SELECT queries."""
    results = postgres_tool.execute_query(query)
    return json.dumps(results, default=str)


def postgres_get_schema() -> str:
    """Tool function to get database schema."""
    schema = postgres_tool.get_schema_info()
    return json.dumps(schema, default=str)


def postgres_get_stats(table_name: str) -> str:
    """Tool function to get table statistics."""
    stats = postgres_tool.get_table_stats(table_name)
    return json.dumps(stats, default=str)
