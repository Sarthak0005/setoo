# rag/sql_agent/sql_executor.py

from django.db import connection


def execute_sql(sql):
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql)
            rows = cursor.fetchall()
        print("SQL Execution Result:", rows)
        return rows

    except Exception as e:
        return f"SQL Error: {str(e)}"