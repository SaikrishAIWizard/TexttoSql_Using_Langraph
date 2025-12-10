import os
import oracledb
from dotenv import load_dotenv

load_dotenv()

def get_conn():
    dsn = oracledb.makedsn(
        os.getenv("ORACLE_HOST"),
        os.getenv("ORACLE_PORT"),
        sid=os.getenv("ORACLE_SID")  # or service_name="XE"
    )

    return oracledb.connect(
        user=os.getenv("ORACLE_USER"),
        password=os.getenv("ORACLE_PASSWORD"),
        dsn=dsn
    )

def get_tables():
    conn = get_conn()
    q = "SELECT table_name FROM user_tables order by table_name"
    return [r[0] for r in conn.cursor().execute(q).fetchall()]

def get_schema_for_tables(tables):
    if not tables: return ""
    conn = get_conn()
    placeholders = ",".join(f"'{t}'" for t in tables)
    q = f"""SELECT table_name, column_name, data_type 
            FROM user_tab_columns 
            WHERE table_name IN ({placeholders}) 
            ORDER BY table_name, column_id"""
    rows = conn.cursor().execute(q).fetchall()
    schema = ""
    for t, c, d in rows:
        schema += f"{t}.{c} ({d})\n"
    return schema

# def execute_sql(sql, limit=1000):
#     conn = get_conn()
#     wrapped = f"SELECT * FROM ({sql}) WHERE ROWNUM <= {limit}"
#     cur = conn.cursor()
#     cur.execute(wrapped)
#     cols = [c[0] for c in cur.description]
#     return cols, cur.fetchall()

def execute_sql(sql):
    conn = get_conn()
    cur = conn.cursor()

    sql = sql.strip().rstrip(";")

    # Preview result metadata
    meta_sql = f"SELECT * FROM ({sql}) WHERE ROWNUM = 1"
    cur.execute(meta_sql)
    desc = cur.description

    date_types = {
        getattr(oracledb, "DB_TYPE_DATE", None),
        getattr(oracledb, "DB_TYPE_TIMESTAMP", None),
        getattr(oracledb, "DB_TYPE_TIMESTAMP_TZ", None),
        getattr(oracledb, "DB_TYPE_TIMESTAMP_LTZ", None),
    }

    select_cols = []
    for col, dbtype, *_ in desc:

        # python-oracledb thin: dbtype has no __name__ or code, so check object identity
        is_date = dbtype in date_types

        # cx_Oracle fallback based on type.__name__
        if hasattr(dbtype, "__name__") and dbtype.__name__ in ("Date", "Datetime"):
            is_date = True
        
        if is_date:
            select_cols.append(f"TO_CHAR({col}, 'YYYY-MM-DD HH24:MI:SS') AS {col}")
        else:
            select_cols.append(col)

    wrapped_sql = f"""
    SELECT {', '.join(select_cols)}
    FROM ({sql})
    WHERE ROWNUM <= 1000
    """

    cur.execute(wrapped_sql)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description]

    return cols, rows
