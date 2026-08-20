import streamlit as st
import pandas as pd
import plotly.express as px


def dashboard_page():

    st.title("📊 Agentic FacilityOps AI Platform Dashboard")

    df = pd.read_csv("ai4i2020.csv")
    df.columns = df.columns.str.strip()

    st.sidebar.header("Filters")

    machine_type = st.sidebar.multiselect(
        "Select Machine Type",
        options=df["Type"].unique(),
        default=df["Type"].unique(),
        key="machine_type"
    )

    failure = st.sidebar.multiselect(
        "Machine Failure",
        options=df["Machine failure"].unique(),
        default=df["Machine failure"].unique(),
        key="failure"
    )

    filtered_df = df[
        (df["Type"].isin(machine_type))
        &
        (df["Machine failure"].isin(failure))
    ]

    total_machine = len(filtered_df)
    total_failure = filtered_df["Machine failure"].sum()

    failure_rate = (
        total_failure / total_machine * 100
        if total_machine > 0
        else 0
    )

    avg_rpm = filtered_df["Rotational speed [rpm]"].mean()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Machines", total_machine)
    c2.metric("Failures", int(total_failure))
    c3.metric("Failure Rate", f"{failure_rate:.2f}%")
    c4.metric("Average RPM", f"{avg_rpm:.0f}")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        fig = px.pie(
            filtered_df,
            names="Machine failure",
            title="Machine Failure Distribution",
            hole=0.4
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.histogram(
            filtered_df,
            x="Type",
            color="Type",
            title="Machine Type Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    col3, col4 = st.columns(2)

    with col3:

        fig = px.box(
            filtered_df,
            x="Type",
            y="Rotational speed [rpm]",
            color="Type",
            title="RPM Analysis"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col4:

        fig = px.scatter(
            filtered_df,
            x="Tool wear [min]",
            y="Rotational speed [rpm]",
            color="Machine failure",
            title="Tool Wear vs RPM"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    col5, col6 = st.columns(2)

    with col5:

        fig = px.histogram(
            filtered_df,
            x="Air temperature [K]",
            color="Machine failure",
            nbins=30,
            title="Air Temperature"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col6:

        fig = px.histogram(
            filtered_df,
            x="Process temperature [K]",
            color="Machine failure",
            nbins=30,
            title="Process Temperature"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    fig = px.box(
        filtered_df,
        x="Machine failure",
        y="Torque [Nm]",
        color="Machine failure",
        title="Torque Analysis"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Dataset")

    st.dataframe(filtered_df, use_container_width=True)