from groq import Groq
import os, ast, re
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def detect_tables(query, table_list):
    prompt = f"""
You are a strict Python function that ONLY returns a Python list of table names.

Task: Identify which tables from the AVAILABLE TABLE LIST are relevant to the user query.

IMPORTANT RULES:
- Output MUST be a valid Python list ONLY (e.g., ["EMP", "DEPT"])
- ONLY choose table names EXACTLY from the provided list below
- If the query mentions something similar but not an exact match — DO NOT include it
- If unsure, return []
- Do NOT invent, guess, or hallucinate new tables
- Do NOT explain anything
- Do NOT include quotes or text outside the list

User Query: {query}

AVAILABLE TABLES:
{table_list}

Return ONLY the Python list of selected table names:
"""


    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}]
    )
    
    output = response.choices[0].message.content.strip()

    # clean accidental semicolons / code block wrappers
    output = re.sub(r"[`;]", "", output)      # remove semicolons
    output = re.sub(r"^```.*?\n|```$", "", output)  # remove ```python blocks

    try:
        result = ast.literal_eval(output)
        if isinstance(result, list):
            return result
    except:
        pass
    
    return []
