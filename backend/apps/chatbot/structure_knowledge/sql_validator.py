# rag/sql_agent/sql_validator.py

def validate_sql(sql):
    sql_lower = sql.lower()

    # Only SELECT allowed
    if not sql_lower.startswith("select"):
        return False

    # Block dangerous keywords
    forbidden = ["drop", "delete", "update", "insert", "alter", "truncate"]

    if any(word in sql_lower for word in forbidden):
        return False

    return True