import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def clean_sql_query(query: str) -> str:
    query = query.strip()
    # Remove trailing semicolon
    if query.endswith(";"):
        query = query[:-1]
    # Remove backticks, accidental formatting artifacts
    query = query.replace("```sql", "").replace("```", "").strip()
    return query

def enforce_oracle_limit(query: str, max_rows: int) -> str:
    q_upper = query.upper()
    
    # If LLM incorrectly uses LIMIT
    if "LIMIT" in q_upper:
        query = query.split("LIMIT")[0].strip()
        query += f" FETCH FIRST {max_rows} ROWS ONLY"
        return query
    
    # If SELECT without FETCH or ROWNUM, add limit safely
    if "FETCH FIRST" not in q_upper and "ROWNUM" not in q_upper:
        query += f" FETCH FIRST {max_rows} ROWS ONLY"

    return query

def generate_sql(nl, schema, max_rows=10):
    prompt = f"""
You are an Oracle SQL expert.
Convert the following natural language to Oracle SQL.

RULES:
- Oracle syntax only ✅
- SELECT statements only (NO INSERT/UPDATE/DELETE/DROP/TRUNCATE)
- Must reference only schema tables and columns given below
- Do NOT hallucinate columns or tables
- No explanation — return pure SQL only
- DO NOT add semicolon at end
- If user doesn't request limit, cap rows to {max_rows} using FETCH FIRST or ROWNUM
- If the model tries to use LIMIT, replace with Oracle equivalent

DATABASE SCHEMA:
{schema}

REQUEST:
{nl}
"""

    res = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}]
    )

    sql = res.choices[0].message.content.strip()

    # Cleanup & enforce Oracle rules
    sql = clean_sql_query(sql)
    sql = enforce_oracle_limit(sql, max_rows)

    return sql
