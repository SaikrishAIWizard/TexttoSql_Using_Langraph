import streamlit as st, pandas as pd, os

from services.oracle_db import get_connection
from services.table_extractor import extract_tables
from services.schema import get_all_tables_cached, get_table_schema
from services.sql_generator import generate_sql
from services.sql_security import allow_only_select, enforce_row_limit
from services.summarizer import summarize

MAX_ROWS = int(os.getenv("MAX_ROWS", "250"))

st.set_page_config(page_title="Text→SQL Oracle using Groq", layout="wide")
st.title("AI-Powered Oracle SQL Assistant (Groq)")

query = st.text_area("Ask your data 👇 (e.g., 'Show top 5 employees by salary')", height=120)

# Show tables
with st.expander("📂 Available Tables"):
    all_tables = get_all_tables_cached()
    st.write(pd.DataFrame(all_tables, columns=["TABLES"]))

if st.button("Run"):
    if not query.strip():
        st.error("Enter a query first.")
        st.stop()

    with st.spinner("🔎 Detecting relevant tables..."):
        selected_tables = extract_tables(query, [t[0] for t in all_tables])

    st.write(f"🧠 LLM selected tables: `{selected_tables}`")

    if not selected_tables:
        st.error("LLM couldn't identify relevant tables. Please mention table names.")
        st.stop()

    with st.spinner("📄 Fetching table schema..."):
        schema = get_table_schema(selected_tables)
        st.code(schema, language="text")

    with st.spinner("🤖 Generating SQL (Groq)..."):
        sql = generate_sql(query, schema, MAX_ROWS)

    st.code(sql, language="sql")

    ok, msg = allow_only_select(sql)
    if not ok:
        st.error(msg)
        st.stop()

    wrapped = enforce_row_limit(sql, MAX_ROWS)

    with st.spinner("🛢️ Executing on Oracle..."):
        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute(wrapped)
        except Exception as e:
            st.error(f"❌ Oracle SQL Error: {e}")
            st.info("The model produced invalid SQL. Rephrase your question.")
            st.stop()

        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()
        df = pd.DataFrame(rows, columns=cols)

    st.dataframe(df, use_container_width=True)

    with st.spinner("📊 Creating Summary..."):
        st.write(summarize(query, rows))
