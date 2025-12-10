from groq import Groq
import os

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_tables(user_query, table_list):
    prompt = f"""
User question: "{user_query}"

Available tables: {", ".join(table_list)}

Return ONLY the relevant table names in Python list format.
Example: ["EMPLOYEES", "DEPARTMENTS"]
"""
    res = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[{"role":"user","content":prompt}]
    )
    text = res.choices[0].message.content.strip()
    try: return eval(text)
    except: return []
