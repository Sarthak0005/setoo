# rag/sql_agent/sql_formatter.py

def format_sql_result(rows):
    if isinstance(rows, str):  # error case
        return rows

    if not rows:
        return "No data found."

    formatted = []
    for row in rows:
        formatted.append(" - ".join([str(col) for col in row]))

    return "\n".join(formatted)