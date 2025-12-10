from .oracle_db import get_connection


def get_schema(limit_tables=30):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT table_name,column_name,data_type
        FROM user_tab_columns
        ORDER BY table_name, column_id
    """)

    schema = {}
    for table, col, dtype in cur.fetchall():
        schema.setdefault(table, []).append(f"{col}({dtype})")

    parts = []
    for i, (table, cols) in enumerate(schema.items()):
        if i >= limit_tables:
            break
        parts.append(f"Table {table}:\n" + "\n".join(f" - {c}" for c in cols))

    return "\n".join(parts)
