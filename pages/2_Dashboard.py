"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.covid_analytics import CovidAnalytics

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
st.subheader("View key statistics and interactive charts to explore COVID-19 trends across different categories.")
st.divider()
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))

st.divider()
st.subheader("COVID-19 Individual Country Analytics")

analytics = CovidAnalytics(df)

countries = analytics.get_countries()
selected_country = st.selectbox("Select a country", countries)

details = analytics.get_country_details(selected_country)

if details is not None:
    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)

    col1.metric("Total Population", f"{details['population']:,.0f}")
    col2.metric("Total Cases", f"{details['cases']:,.0f}")
    col3.metric("Total Deaths", f"{details['deaths']:,.0f}")
    col4.metric("Death Rate", f"{details['death_rate']:.2f}%")