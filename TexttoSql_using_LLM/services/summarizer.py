import os, pandas as pd
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def summarize(nl, rows):
    df = pd.DataFrame(rows).head(20)
    csv_preview = df.to_csv(index=False) if not df.empty else "No data"

    prompt = f"""
User question: {nl}

Sample results (CSV):
{csv_preview}

Write:
1) 2-4 sentence summary
2) 3 bullet insights
"""

    res = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role":"user","content":prompt}]
    )

    return res.choices[0].message.content
