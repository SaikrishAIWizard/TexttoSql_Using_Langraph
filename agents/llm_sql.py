from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def nl_to_sql(question, schema):
    prompt = f"""
You convert natural language to **Oracle SQL**.

Rules:
- Return ONLY SELECT query.
- No semicolons.
- No LIMIT keyword.
- Use FETCH FIRST n ROWS ONLY or ROWNUM filters.
- Only use columns/tables from schema.
- No DDL/DML (no create, drop, update, delete).

Schema:
{schema}

User Question: {question}

SQL:
"""

    r = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}]
    )

    sql = r.choices[0].message.content.strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()

    if sql.endswith(";"):
        sql = sql[:-1]

    return sql
