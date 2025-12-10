import re

DENY = [
    r"\bINSERT\b", r"\bUPDATE\b", r"\bDELETE\b",
    r"\bDROP\b", r"\bALTER\b", r"\bTRUNCATE\b",
    r"\bMERGE\b", r"\bCREATE\b", r"\bGRANT\b"
]

def allow_only_select(sql):
    s = sql.strip().upper()
    if not (s.startswith("SELECT") or s.startswith("WITH")):
        return False, "❌ Only SELECT / WITH queries are allowed."
    for p in DENY:
        if re.search(p, sql, flags=re.IGNORECASE):
            return False, f"❌ Unsafe SQL detected: {p}"
    return True, "VALID"

def enforce_row_limit(sql, n=200):
    # if query already uses FETCH or ROWNUM, don't modify
    if re.search(r"FETCH\s+FIRST", sql, re.IGNORECASE) or "ROWNUM" in sql.upper():
        return sql

    # Oracle safe limit wrapper
    return f"""
SELECT * FROM (
    {sql}
) WHERE ROWNUM <= {n}
"""
