"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
st.subheader("Explore, search and sort the COVID-19 dataset to find specific records and information.")
st.divider()
conn = connect_database()

# Retrieve all records and handle errors if the records table is unavailable.
try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# Allow users to choose a column and search for matching records.
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# Allow users to choose a column and sorting direction for the records.
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

# Display the number of matching records and the total number of database records.
st.caption(f"Showing {len(df)} of {count_records(conn)} rows")

st.dataframe(df, hide_index=True)
conn.close()