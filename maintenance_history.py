import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

# ------------------------------------------
# DATABASE
# ------------------------------------------

conn = sqlite3.connect("facilityops.db", check_same_thread=False)

# ------------------------------------------
# PAGE
# ------------------------------------------

def maintenance_history_page():

    st.title("📜 Maintenance History")

    history = pd.read_sql(
        "SELECT * FROM maintenance_history ORDER BY id DESC",
        conn
    )

    if history.empty:
        st.info("No maintenance history available.")
        return

    # ------------------------------------------
    # KPI CARDS
    # ------------------------------------------

    total = len(history)

    completed = len(
        history[history["status"] == "Completed"]
    )

    pending = len(
        history[history["status"] != "Completed"]
    )

    technicians = history["technician"].nunique()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Records", total)
    c2.metric("Completed", completed)
    c3.metric("Pending", pending)
    c4.metric("Technicians", technicians)

    st.divider()

    # ------------------------------------------
    # SEARCH
    # ------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        search = st.text_input(
            "🔍 Search Product ID"
        )

    with col2:

        status = st.selectbox(
            "Filter Status",
            [
                "All",
                "Completed",
                "Scheduled",
                "In Progress",
                "Overdue"
            ]
        )

    filtered = history.copy()

    if search:

        filtered = filtered[
            filtered["product_id"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if status != "All":

        filtered = filtered[
            filtered["status"] == status
        ]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ------------------------------------------
    # DOWNLOAD
    # ------------------------------------------

    csv = filtered.to_csv(index=False)

    st.download_button(
        "📥 Download History",
        csv,
        "maintenance_history.csv",
        "text/csv",
        use_container_width=True
    )

    st.divider()

    # ------------------------------------------
    # ANALYTICS
    # ------------------------------------------

    st.header("📊 Maintenance Analytics")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            filtered,
            x="technician",
            color="status",
            title="Technician Performance"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        fig = px.pie(
            filtered,
            names="maintenance_type",
            title="Maintenance Type Distribution",
            hole=0.45
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    col3, col4 = st.columns(2)

    with col3:

        fig = px.histogram(
            filtered,
            x="status",
            color="status",
            title="Maintenance Status"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col4:

        engineer = (
            filtered["technician"]
            .value_counts()
            .reset_index()
        )

        engineer.columns = [
            "Technician",
            "Count"
        ]

        fig = px.bar(
            engineer,
            x="Technician",
            y="Count",
            title="Engineer Workload"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # ------------------------------------------
    # RECENT RECORDS
    # ------------------------------------------

    st.subheader("🕒 Recent Maintenance")

    recent = filtered.head(10)

    st.dataframe(
        recent,
        use_container_width=True,
        hide_index=True
    )

    st.success(f"""

Total Records : {len(filtered)}

Completed : {len(filtered[filtered['status']=='Completed'])}

Scheduled : {len(filtered[filtered['status']=='Scheduled'])}

In Progress : {len(filtered[filtered['status']=='In Progress'])}

Overdue : {len(filtered[filtered['status']=='Overdue'])}

""")