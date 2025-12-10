import os, oracledb
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    user = os.getenv("ORACLE_USER")
    pwd  = os.getenv("ORACLE_PASS")
    host = os.getenv("ORACLE_HOST")
    port = os.getenv("ORACLE_PORT")
    svc  = os.getenv("ORACLE_SVC")

    dsn = f"{host}:{port}/{svc}"

    return oracledb.connect(user=user, password=pwd, dsn=dsn)

