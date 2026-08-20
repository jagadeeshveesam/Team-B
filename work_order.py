import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# -----------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------

st.set_page_config(layout="wide")

# -----------------------------------------------------
# DATABASE
# -----------------------------------------------------

conn = sqlite3.connect("work_orders.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS work_orders(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT,
    machine_type TEXT,
    issue TEXT,
    priority TEXT,
    assigned_to TEXT,
    status TEXT,
    date_created TEXT
)
""")

conn.commit()

# -----------------------------------------------------
# LOAD DATASET
# -----------------------------------------------------

machine_df = pd.read_csv("ai4i2020.csv")
machine_df.columns = machine_df.columns.str.strip()

product_ids = sorted(machine_df["Product ID"].unique())

engineers = [
    "Rahul Sharma",
    "Priya Patel",
    "Amit Verma",
    "Sneha Kulkarni",
    "Rohan Singh",
    "Neha Joshi",
    "Vikram Mehta",
    "Anjali Deshmukh"
]


# -----------------------------------------------------
# MAIN FUNCTION
# -----------------------------------------------------

def work_order_page():

    st.title("🛠 Work Order Management")
    st.caption("Create and manage maintenance work orders")

    # -----------------------------------------
    # KPI CARDS
    # -----------------------------------------

    work_df = pd.read_sql(
        "SELECT * FROM work_orders",
        conn
    )

    total = len(work_df)

    open_orders = len(
        work_df[work_df["status"] == "Open"]
    )

    progress_orders = len(
        work_df[work_df["status"] == "In Progress"]
    )

    completed = len(
        work_df[work_df["status"] == "Completed"]
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("📋 Total Orders", total)
    col2.metric("🟡 Open", open_orders)
    col3.metric("🔵 In Progress", progress_orders)
    col4.metric("🟢 Completed", completed)

    st.divider()

    # -----------------------------------------
    # CREATE WORK ORDER
    # -----------------------------------------

    st.subheader("➕ Create Work Order")

    left, right = st.columns(2)

    with left:

        product_id = st.selectbox(
            "Select Product ID",
            product_ids
        )

        machine = machine_df[
            machine_df["Product ID"] == product_id
        ].iloc[0]

        machine_type = machine["Type"]

        st.text_input(
            "Machine Type",
            value=machine_type,
            disabled=True
        )

        priority = st.selectbox(
            "Priority",
            [
                "Low",
                "Medium",
                "High",
                "Critical"
            ]
        )

    with right:

        assigned_to = st.selectbox(
            "Assign Engineer",
            engineers
        )

        issue = st.text_area(
            "Issue Description",
            height=120
        )

    st.markdown("### Machine Information")

    c1, c2, c3 = st.columns(3)

    c1.info(
        f"""
**Air Temperature**

{machine['Air temperature [K]']} K
"""
    )

    c2.info(
        f"""
**Process Temperature**

{machine['Process temperature [K]']} K
"""
    )

    c3.info(
        f"""
**RPM**

{machine['Rotational speed [rpm]']}
"""
    )

    c4, c5 = st.columns(2)

    c4.info(
        f"""
**Torque**

{machine['Torque [Nm]']} Nm
"""
    )

    c5.info(
        f"""
**Tool Wear**

{machine['Tool wear [min]']} min
"""
    )

    st.divider()

    if st.button(
        "✅ Create Work Order",
        use_container_width=True
    ):

        if issue.strip() == "":

            st.warning("Please enter issue description.")

        else:

            cursor.execute(
                """
                INSERT INTO work_orders
                (
                    product_id,
                    machine_type,
                    issue,
                    priority,
                    assigned_to,
                    status,
                    date_created
                )

                VALUES
                (?,?,?,?,?,?,?)
                """,
                (
                    product_id,
                    machine_type,
                    issue,
                    priority,
                    assigned_to,
                    "Open",
                    datetime.now().strftime("%d-%m-%Y %H:%M")
                )
            )

            conn.commit()

            st.success("✅ Work Order Created Successfully")

            st.rerun()
                # -----------------------------------------------------
    # SEARCH & FILTERS
    # -----------------------------------------------------

    st.divider()
    st.subheader("📋 Work Order Dashboard")

    work_df = pd.read_sql(
        "SELECT * FROM work_orders ORDER BY id DESC",
        conn
    )

    if work_df.empty:
        st.info("No work orders available.")
        return

    search_col, status_col, priority_col = st.columns(3)

    with search_col:
        search = st.text_input(
            "🔍 Search Product ID"
        )

    with status_col:
        status_filter = st.selectbox(
            "Filter Status",
            [
                "All",
                "Open",
                "In Progress",
                "Completed",
                "Cancelled"
            ]
        )

    with priority_col:
        priority_filter = st.selectbox(
            "Filter Priority",
            [
                "All",
                "Low",
                "Medium",
                "High",
                "Critical"
            ]
        )

    filtered_df = work_df.copy()

    if search:
        filtered_df = filtered_df[
            filtered_df["product_id"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if status_filter != "All":
        filtered_df = filtered_df[
            filtered_df["status"] == status_filter
        ]

    if priority_filter != "All":
        filtered_df = filtered_df[
            filtered_df["priority"] == priority_filter
        ]

    st.write(f"### Total Results : {len(filtered_df)}")

    # -----------------------------------------------------
    # STATUS COLOURS
    # -----------------------------------------------------

    display_df = filtered_df.copy()

    def colour_status(status):

        if status == "Completed":
            return "🟢 Completed"

        elif status == "Open":
            return "🟡 Open"

        elif status == "In Progress":
            return "🔵 In Progress"

        else:
            return "🔴 Cancelled"

    display_df["status"] = display_df["status"].apply(colour_status)

    display_df = display_df.rename(
        columns={
            "id":"Work Order ID",
            "product_id":"Product ID",
            "machine_type":"Machine",
            "issue":"Issue",
            "priority":"Priority",
            "assigned_to":"Engineer",
            "status":"Status",
            "date_created":"Created On"
        }
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # -----------------------------------------------------
    # DOWNLOAD CSV
    # -----------------------------------------------------

    csv = filtered_df.to_csv(index=False)

    st.download_button(
        "📥 Download Work Orders",
        data=csv,
        file_name="work_orders.csv",
        mime="text/csv",
        use_container_width=True
    )
        # -----------------------------------------------------
    # UPDATE / DELETE WORK ORDER
    # -----------------------------------------------------

    st.divider()
    st.subheader("⚙️ Manage Work Orders")

    latest_df = pd.read_sql(
        "SELECT * FROM work_orders ORDER BY id DESC",
        conn
    )

    if not latest_df.empty:

        order_id = st.selectbox(
            "Select Work Order ID",
            latest_df["id"]
        )

        selected = latest_df[
            latest_df["id"] == order_id
        ].iloc[0]

        st.markdown("### 📄 Work Order Details")

        col1, col2 = st.columns(2)

        with col1:
            st.write(f"**Product ID:** {selected['product_id']}")
            st.write(f"**Machine Type:** {selected['machine_type']}")
            st.write(f"**Priority:** {selected['priority']}")
            st.write(f"**Current Status:** {selected['status']}")

        with col2:
            st.write(f"**Assigned Engineer:** {selected['assigned_to']}")
            st.write(f"**Created On:** {selected['date_created']}")
            st.write(f"**Issue:** {selected['issue']}")

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            new_status = st.selectbox(
                "Update Status",
                [
                    "Open",
                    "In Progress",
                    "Completed",
                    "Cancelled"
                ]
            )

            if st.button(
                "✅ Update Status",
                use_container_width=True
            ):

                cursor.execute(
                    """
                    UPDATE work_orders
                    SET status=?
                    WHERE id=?
                    """,
                    (
                        new_status,
                        order_id
                    )
                )

                conn.commit()

                st.success("Status Updated Successfully")

                st.rerun()

        with col2:

            new_engineer = st.selectbox(
                "Reassign Engineer",
                engineers
            )

            if st.button(
                "👨‍🔧 Assign Engineer",
                use_container_width=True
            ):

                cursor.execute(
                    """
                    UPDATE work_orders
                    SET assigned_to=?
                    WHERE id=?
                    """,
                    (
                        new_engineer,
                        order_id
                    )
                )

                conn.commit()

                st.success("Engineer Assigned Successfully")

                st.rerun()

        st.divider()

        st.subheader("🗑 Delete Work Order")

        st.warning(
            "Deleting a work order is permanent."
        )

        if st.button(
            "❌ Delete Selected Work Order",
            use_container_width=True
        ):

            cursor.execute(
                """
                DELETE FROM work_orders
                WHERE id=?
                """,
                (
                    order_id,
                )
            )

            conn.commit()

            st.success("Work Order Deleted Successfully")

            st.rerun()
                # -----------------------------------------------------
    # ANALYTICS DASHBOARD
    # -----------------------------------------------------

    st.divider()
    st.header("📊 Work Order Analytics")

    analytics_df = pd.read_sql(
        "SELECT * FROM work_orders",
        conn
    )

    if analytics_df.empty:
        st.info("No work orders available for analytics.")
        return

    # ---------------------------------
    # STATUS DISTRIBUTION
    # ---------------------------------

    col1, col2 = st.columns(2)

    with col1:

        status_count = analytics_df["status"].value_counts()

        st.subheader("Work Orders by Status")

        st.bar_chart(status_count)

    with col2:

        priority_count = analytics_df["priority"].value_counts()

        st.subheader("Work Orders by Priority")

        st.bar_chart(priority_count)

    st.divider()

    # ---------------------------------
    # ENGINEER WORKLOAD
    # ---------------------------------

    st.subheader("👨‍🔧 Engineer Workload")

    engineer_count = analytics_df["assigned_to"].value_counts()

    st.bar_chart(engineer_count)

    st.divider()

    # ---------------------------------
    # RECENT WORK ORDERS
    # ---------------------------------

    st.subheader("🕒 Recent Work Orders")

    recent = analytics_df.sort_values(
        by="id",
        ascending=False
    ).head(5)

    st.dataframe(
        recent,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ---------------------------------
    # SUMMARY
    # ---------------------------------

    st.success(
        f"""
Total Work Orders : {len(analytics_df)}

Open : {len(analytics_df[analytics_df['status']=='Open'])}

In Progress : {len(analytics_df[analytics_df['status']=='In Progress'])}

Completed : {len(analytics_df[analytics_df['status']=='Completed'])}

Cancelled : {len(analytics_df[analytics_df['status']=='Cancelled'])}
"""
    )