# rag/sql_agent/sql_agent.py

from .sql_generator import generate_sql
from .sql_validator import validate_sql
from .sql_executor import execute_sql
from .sql_formatter import format_sql_result


def sql_agent(query):
    # 1. Generate SQL
    sql = generate_sql(query)

    

    # 2. Validate SQL
    if not validate_sql(sql):
        return {
            "type": "sql",
            "content": "No structured data found"
        }

    # 3. Execute SQL
    rows = execute_sql(sql)

    # 4. Format result
    result = format_sql_result(rows)
    print("Formatted SQL Result:", result)
    return {
        "type": "sql",
        "content": result
    }
