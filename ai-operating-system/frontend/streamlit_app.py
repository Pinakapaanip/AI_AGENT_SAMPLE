import os
import requests
import streamlit as st

API_URL = os.getenv("AIOS_API_URL", "http://localhost:8000")
API_TOKEN = os.getenv("API_TOKEN", "change-me")

st.set_page_config(page_title="AI Operating System", layout="wide")
st.title("Autonomous AI Operating System")

headers = {"Authorization": f"Bearer {API_TOKEN}"}

with st.sidebar:
    st.subheader("Running Agents")
    st.write("Orchestrator, Browser, Desktop, Jobs, Memory, Research, Email, Calendar, Coding, Analytics, Voice")
    st.toggle("Dark mode", value=True)
    uploaded_file = st.file_uploader("Upload file")

command = st.chat_input("Tell the operating system what to do")
if command:
    with st.chat_message("user"):
        st.write(command)
    response = requests.post(f"{API_URL}/api/commands/sync", json={"command": command, "require_approval": True}, headers=headers, timeout=180)
    response.raise_for_status()
    data = response.json()
    with st.chat_message("assistant"):
        st.write(data["status"])
        for result in data.get("results", []):
            st.markdown(f"**{result['agent']}**: {result['message']}")
            if result.get("data"):
                st.json(result["data"])

col1, col2, col3 = st.columns(3)
with col1:
    st.subheader("Task Execution Logs")
with col2:
    st.subheader("Active Workflows")
with col3:
    st.subheader("Memory / History")

try:
    tasks = requests.get(f"{API_URL}/api/tasks", headers=headers, timeout=10).json()
    st.dataframe(tasks, use_container_width=True)
except Exception as exc:
    st.info(f"Backend not reachable yet: {exc}")

