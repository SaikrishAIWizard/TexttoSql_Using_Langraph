import streamlit as st
import pandas as pd
from graph import build_graph
from datetime import datetime
import json, os
from IPython.display import Image, display

# -------- USER DATA STORAGE (Local AppData) --------
LOCAL_DATA_DIR = os.path.join(os.path.expanduser("~"), "AppData", "Local", "LangGraphSQLAgent")
os.makedirs(LOCAL_DATA_DIR, exist_ok=True)

USERS_FILE = os.path.join(LOCAL_DATA_DIR, "users.json")
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w") as f:
        json.dump({"users": {}}, f)

def load_users():
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(data):
    with open(USERS_FILE, "w") as f:
        json.dump(data, f, indent=4)

def signup(username, password):
    data = load_users()
    if username in data["users"]:
        return False, "User already exists"
    data["users"][username] = password
    save_users(data)
    return True, "Signup successful ✅"

def login(username, password):
    data = load_users()
    if username in data["users"] and data["users"][username] == password:
        return True, "Login successful ✅"
    return False, "Invalid credentials ❌"

# -------- STREAMLIT CONFIG --------
st.set_page_config(page_title="LangGraph SQL Agent", layout="wide")

# Maintain session
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None
if "history" not in st.session_state:
    st.session_state.history = []

# -------- SIDEBAR NAVIGATION --------
st.sidebar.title("🔐 User Access")

menu = st.sidebar.radio("Go to", ["Login", "Signup", "SQL Agent"])

if st.session_state.logged_in:
    st.sidebar.success(f"👋 Hello, {st.session_state.user}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user = None
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.title("⚙️ Controls")
theme = st.sidebar.radio("Theme Mode", ["Dark", "Light"])
show_logs = st.sidebar.checkbox("Show execution logs", value=False)

st.sidebar.markdown("---")
st.sidebar.subheader("ℹ️ Agent Info")
st.sidebar.write("LangGraph SQL Agent v1.0")

with st.sidebar.expander("🕓 Query History"):
    for h in st.session_state.history[-6:]:
        st.write(f"✅ `{h['query']}` — {h['time']}")

# -------- LOGIN --------
if menu == "Login" and not st.session_state.logged_in:
    st.title("🔑 Login to Continue")
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Login ✅"):
        ok, msg = login(u, p)
        if ok:
            st.session_state.logged_in = True
            st.session_state.user = u
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)

# -------- SIGNUP --------
elif menu == "Signup" and not st.session_state.logged_in:
    st.title("📝 Create New Account")
    u = st.text_input("Choose Username")
    p = st.text_input("Choose Password", type="password")

    if st.button("Create Account ✅"):
        ok, msg = signup(u, p)
        if ok:
            st.success(msg)
            st.info("Now login from sidebar")
        else:
            st.error(msg)

# -------- SQL AGENT UI --------
elif menu == "SQL Agent":

    if not st.session_state.logged_in:
        st.warning("⚠️ Please login first to use the agent.")
        st.stop()

    # ------ Custom CSS ------
    st.markdown("""
    <style>
    body { font-family: 'Inter', sans-serif; }
    .big-title { text-align:center;font-size:42px;font-weight:900;margin-top:-20px; }
    .sub-title { text-align:center;font-size:18px;color:#aaa;margin-bottom:25px; }
    .timeline-step { padding:10px;background:#0e2331;border-radius:8px;margin-bottom:8px;border-left:5px solid #2196f3; }
    </style>
    """, unsafe_allow_html=True)

    # Title UI
    st.markdown("<div class='big-title'>🧠 LangGraph SQL Agent</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-title'>Natural Language → SQL → Execution</div>", unsafe_allow_html=True)

    query = st.text_area("Ask anything about your data:", height=80, placeholder="e.g. Show me top 5 customers")
    run = st.button("🚀 Run Query", use_container_width=True)

    workflow = build_graph()
    display(Image(workflow.get_graph().draw_mermaid_png()))

    from PIL import Image
    from io import BytesIO

    # generate PNG bytes
    png_bytes = workflow.get_graph().draw_mermaid_png()

    # save to file
    with open("workflow_graph.png", "wb") as f:
        f.write(png_bytes)

    print("✅ Graph saved as workflow_graph.png")


    timeline_area = st.container()
    sql_box = st.container()
    res_box = st.container()
    sum_box = st.container()

    if run:
        if not query.strip():
            st.warning("Enter a query first!")
            st.stop()

        st.session_state.history.append({"query": query, "time": datetime.now().strftime("%H:%M:%S")})

        timeline_area.markdown("### ⏳ Execution Timeline")

        try:
            for event in workflow.stream({"query": query}):
                for step, output in event.items():
                    timeline_area.markdown(f"<div class='timeline-step'>✅ Step: <b>{step}</b></div>", unsafe_allow_html=True)
                    if show_logs: timeline_area.write(output)

                    if "sql" in output:
                        sql_box.markdown("### 🧠 Generated SQL")
                        sql_box.code(output["sql"])

                    if "result" in output:
                        cols, rows = output["result"]
                        df = pd.DataFrame(rows, columns=cols)
                        res_box.markdown("### 📊 Result")
                        res_box.dataframe(df, use_container_width=True)

                    if "summary" in output:
                        sum_box.markdown("### 📝 Summary")
                        sum_box.success(output["summary"])

            st.success("✅ Completed")

        except Exception as e:
            timeline_area.error(f"❌ Error: {e}")
            st.exception(e)
