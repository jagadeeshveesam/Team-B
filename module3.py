# ==========================================
# Module 2: Interactive Dashboard
# ==========================================

import streamlit as st
import pandas as pd
import plotly.express as px

# ------------------------------------------
# Page Configuration
# ------------------------------------------
st.set_page_config(
    page_title="Machine Failure Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Predictive Maintenance Dashboard")

# ------------------------------------------
# Load Dataset
# ------------------------------------------
df = pd.read_csv(r"C:\Users\user\Downloads\ai4i+2020+predictive+maintenance+dataset (3)\ai4i2020.csv")      # Replace with your dataset

# ------------------------------------------
# Sidebar Filters
# ------------------------------------------
st.sidebar.header("Filters")

machine_types = st.sidebar.multiselect(
    "Select Machine Type",
    options=df["Type"].unique(),
    default=df["Type"].unique()
)

failure_filter = st.sidebar.multiselect(
    "Machine Failure",
    options=df["Machine failure"].unique(),
    default=df["Machine failure"].unique()
)

filtered_df = df[
    (df["Type"].isin(machine_types)) &
    (df["Machine failure"].isin(failure_filter))
]

# ------------------------------------------
# KPI Cards
# ------------------------------------------
total_machines = len(filtered_df)
total_failures = filtered_df["Machine failure"].sum()
failure_rate = (total_failures / total_machines) * 100
avg_rpm = filtered_df["Rotational speed [rpm]"].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Machines", total_machines)
col2.metric("Machine Failures", int(total_failures))
col3.metric("Failure Rate", f"{failure_rate:.2f}%")
col4.metric("Average RPM", f"{avg_rpm:.0f}")

st.markdown("---")

# ------------------------------------------
# Machine Failure Distribution
# ------------------------------------------
col1, col2 = st.columns(2)

with col1:
    fig_failure = px.pie(
        filtered_df,
        names="Machine failure",
        title="Machine Failure Distribution",
        color="Machine failure",
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    st.plotly_chart(fig_failure, use_container_width=True)

# ------------------------------------------
# Machine Type Distribution
# ------------------------------------------
with col2:
    fig_type = px.bar(
        filtered_df["Type"].value_counts().reset_index(),
        x="Type",
        y="count",
        title="Machine Type Distribution",
        color="Type"
    )

    st.plotly_chart(fig_type, use_container_width=True)

# ------------------------------------------
# RPM Analysis
# ------------------------------------------
col3, col4 = st.columns(2)

with col3:
    fig_rpm = px.box(
        filtered_df,
        x="Machine failure",
        y="Rotational speed [rpm]",
        color="Machine failure",
        title="RPM Analysis by Machine Failure"
    )

    st.plotly_chart(fig_rpm, use_container_width=True)

# ------------------------------------------
# Tool Wear Analysis
# ------------------------------------------
with col4:
    fig_tool = px.histogram(
        filtered_df,
        x="Tool wear [min]",
        color="Machine failure",
        nbins=30,
        title="Tool Wear Analysis"
    )

    st.plotly_chart(fig_tool, use_container_width=True)

# ------------------------------------------
# Scatter Plot
# ------------------------------------------
st.subheader("RPM vs Tool Wear")

fig_scatter = px.scatter(
    filtered_df,
    x="Rotational speed [rpm]",
    y="Tool wear [min]",
    color="Machine failure",
    symbol="Type",
    hover_data=["Air temperature [K]",
                "Process temperature [K]",
                "Torque [Nm]"],
    title="RPM vs Tool Wear"
)

st.plotly_chart(fig_scatter, use_container_width=True)

# ------------------------------------------
# Data Preview
# ------------------------------------------
st.subheader("Filtered Dataset")

st.dataframe(filtered_df)