from .oracle_tools import get_tables, get_schema_for_tables
from .table_detect import detect_tables

def fetch_schema_for_query(query):
    all_tables = get_tables()
    selected = detect_tables(query, all_tables)
    return selected, get_schema_for_tables(selected)
