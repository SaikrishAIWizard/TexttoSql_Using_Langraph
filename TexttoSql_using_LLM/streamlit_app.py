import streamlit as st, pandas as pd, os
from services.schema import get_schema
from services.sql_generator import generate_sql
from services.summarizer import summarize
from services.oracle_db import get_connection
from services.sql_security import allow_only_select, enforce_row_limit

MAX_ROWS = int(os.getenv("MAX_ROWS", "250"))

st.set_page_config(page_title="Text→SQL Oracle using Groq", layout="wide")
st.title("AI-Powered Oracle Analytics (Groq + Streamlit)")

# ✅ Show schema section
# with st.expander("📂 View Database Schema"):
#     st.write("These are the tables & columns available in the database.")
    
#     schema = get_schema()
#     st.dataframe(schema, use_container_width=True)
    
#     st.caption("Raw schema text reference:")
#     st.code(schema, language="text")

# st.markdown("---")

query = st.text_area("Ask your data", height=150)

if st.button("Run"):
    if not query.strip():
        st.error("Enter a query first.")
        st.stop()

    with st.spinner("Extracting schema..."):
        schema = get_schema()

    with st.spinner("Generating SQL via Groq..."):
        sql = generate_sql(query, schema, MAX_ROWS)

    st.code(sql, language="sql")

    ok, msg = allow_only_select(sql)
    if not ok:
        st.error(msg)
        st.stop()

    with st.spinner("Running SQL..."):
        conn = get_connection()
        cur = conn.cursor()
        wrapped = enforce_row_limit(sql, MAX_ROWS)
        #cur.execute(wrapped)
        try:
            cur.execute(wrapped)
        except Exception as e:
            st.error(f"❌ Oracle SQL Error: {e}")
            st.info("The model created an invalid SQL. Please rephrase your question.")
            st.stop()

        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        df = pd.DataFrame(rows, columns=cols)
        st.dataframe(df)

    with st.spinner("Summarizing..."):
        st.subheader("📊 Summary")
        st.write(summarize(query, rows))
