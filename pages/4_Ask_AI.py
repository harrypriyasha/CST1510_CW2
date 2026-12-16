
"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os
import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login


# Configure the page layout and protect it from unauthorised access.
st.set_page_config(page_title="Ask AI", layout="wide")
require_login()

def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key

    try:
        return st.secrets["AI_API_KEY"]
    except Exception:          # no secrets file, or no such key
        return None

st.title("Ask AI about your data")
st.caption(f"Provider: {AI_PROVIDER}")

# Check whether an API key is available before allowing AI interaction.
api_key = find_api_key()
if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

# Connect to the database and retrieve the COVID-19 records.
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

# Initialise an empty chat history if one does not already exist.
if "chat" not in st.session_state:
    st.session_state["chat"] = []

# Display previous messages stored in the chat history.
for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        
# Allow the user to enter a question about the COVID-19 dataset.
question = st.chat_input("Ask a question about the data")
if question:
    with st.chat_message("user"):
        st.write(question)

    # Send the question and chat history to the AI and display its response.
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state["chat"])

    with st.chat_message("assistant"):
        st.write(answer)

    # Store the user's question and the AI's response in the chat history.
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},]

# Allow the user to clear the chat history and refresh the page.
if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()
