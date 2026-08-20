# ==========================================
# Module 1: Interactive Dashboard (Ink Wash Palette)
# ==========================================

import streamlit as st
import pandas as pd
import plotly.express as px
import os
from utils import require_login, render_sidebar

# Ink Wash Color Palette Sequence
INK_WASH_COLORS = ["#252525", "#7D7D7D", "#545454", "#CFCFCF"]

# ------------------------------------------
# Page Setup & Authentication Guard
# ------------------------------------------
st.set_page_config(
    page_title="FacilityOps AI - Dashboard",
    page_icon="📊",
    layout="wide"
)

require_login()
render_sidebar()

st.title("📊 Predictive Maintenance Dashboard")
st.caption("Real-time monitoring of industrial machine telemetry and failure distribution")

# ------------------------------------------
# Load Dataset
# ------------------------------------------
DATA_PATH = "data/ai4i2020.csv"

if not os.path.exists(DATA_PATH):
    st.error(f"❌ Dataset file not found at path: `{DATA_PATH}`")
    st.stop()

@st.cache_data
def load_data(path):
    return pd.read_csv(path)

df = load_data(DATA_PATH)

# ------------------------------------------
# Sidebar Filters
# ------------------------------------------
st.sidebar.markdown("### ⚙ Dashboard Filters")

machine_types = st.sidebar.multiselect(
    "Select Machine Type",
    options=df["Type"].unique(),
    default=df["Type"].unique()
)

failure_filter = st.sidebar.multiselect(
    "Machine Failure Status",
    options=df["Machine failure"].unique(),
    default=df["Machine failure"].unique()
)

filtered_df = df[
    (df["Type"].isin(machine_types)) &
    (df["Machine failure"].isin(failure_filter))
]

if filtered_df.empty:
    st.warning("⚠️ No data matches the selected filters.")
    st.stop()

# ------------------------------------------
# KPI Cards
# ------------------------------------------
total_machines = len(filtered_df)
total_failures = filtered_df["Machine failure"].sum()
failure_rate = (total_failures / total_machines) * 100 if total_machines > 0 else 0
avg_rpm = filtered_df["Rotational speed [rpm]"].mean() if total_machines > 0 else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("🏭 Total Machines", f"{total_machines:,}")

with col2:
    st.metric("🚨 Machine Failures", f"{int(total_failures):,}")

with col3:
    st.metric("📈 Failure Rate", f"{failure_rate:.2f}%")

with col4:
    st.metric("⚙ Average RPM", f"{avg_rpm:.0f} RPM")

st.markdown("---")

# ------------------------------------------
# Failure & Type Distributions (Monochrome Plotly)
# ------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 🚨 Machine Failure Distribution")
    fig_failure = px.pie(
        filtered_df,
        names="Machine failure",
        color="Machine failure",
        color_discrete_sequence=["#7D7D7D", "#252525"],
        template="plotly_white"
    )
    st.plotly_chart(fig_failure, width="stretch")

with col2:
    st.markdown("### ⚙ Machine Type Distribution")
    fig_type = px.bar(
        filtered_df["Type"].value_counts().reset_index(),
        x="Type",
        y="count",
        color="Type",
        color_discrete_sequence=INK_WASH_COLORS,
        template="plotly_white"
    )
    st.plotly_chart(fig_type, width="stretch")

st.markdown("---")

# ------------------------------------------
# RPM & Tool Wear Analysis
# ------------------------------------------
col3, col4 = st.columns(2)

with col3:
    st.markdown("### 🔄 RPM Analysis by Failure")
    fig_rpm = px.box(
        filtered_df,
        x="Machine failure",
        y="Rotational speed [rpm]",
        color="Machine failure",
        color_discrete_sequence=["#7D7D7D", "#252525"],
        template="plotly_white"
    )
    st.plotly_chart(fig_rpm, width="stretch")

with col4:
    st.markdown("### 🛠 Tool Wear Analysis")
    fig_tool = px.histogram(
        filtered_df,
        x="Tool wear [min]",
        color="Machine failure",
        color_discrete_sequence=["#7D7D7D", "#252525"],
        nbins=30,
        template="plotly_white"
    )
    st.plotly_chart(fig_tool, width="stretch")

st.markdown("---")

# ------------------------------------------
# Temperature & Torque Scatter Analysis
# ------------------------------------------
col5, col6 = st.columns(2)

with col5:
    st.markdown("### 🌡 Temperature Analysis")
    fig_temp = px.scatter(
        filtered_df,
        x="Air temperature [K]",
        y="Process temperature [K]",
        color="Machine failure",
        color_discrete_sequence=["#7D7D7D", "#252525"],
        template="plotly_white"
    )
    st.plotly_chart(fig_temp, width="stretch")

with col6:
    st.markdown("### ⚡ Torque Analysis")
    fig_torque = px.histogram(
        filtered_df,
        x="Torque [Nm]",
        color="Machine failure",
        color_discrete_sequence=["#7D7D7D", "#252525"],
        template="plotly_white"
    )
    st.plotly_chart(fig_torque, width="stretch")

st.markdown("---")

# ------------------------------------------
# Data Preview & Export
# ------------------------------------------
st.subheader("📋 Filtered Dataset")
st.dataframe(filtered_df, width="stretch")

csv_data = filtered_df.to_csv(index=False)
st.download_button(
    "📥 Download Filtered Data",
    data=csv_data,
    file_name="facilityops_filtered_telemetry.csv",
    mime="text/csv"
)

st.caption("<center>FacilityOps AI Platform | Infosys Springboard Project</center>", unsafe_allow_html=True)