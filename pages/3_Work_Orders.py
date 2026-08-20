import streamlit as st
import pandas as pd
import sqlite3
import os
from datetime import date
from utils import require_login, render_sidebar, WORKORDERS_DB, LEGACY_WORKORDERS_DB

# ------------------------------------------------------------
# PAGE CONFIGURATION & GUARD
# ------------------------------------------------------------
st.set_page_config(
    page_title="FacilityOps AI - Work Orders",
    page_icon="🛠️",
    layout="wide"
)

require_login()
render_sidebar()

st.title("🛠️ Work Order Management")
st.caption("Create, monitor, update, and manage predictive maintenance work orders with Role-Based Access Control")

# Role check
current_role = st.session_state.get("role", "Technician")
is_admin = (current_role == "Admin")

# ------------------------------------------------------------
# DATABASE CONNECTION & TABLE INITIALIZATION
# ------------------------------------------------------------
def get_db_file():
    if os.path.exists(WORKORDERS_DB):
        return WORKORDERS_DB
    elif os.path.exists(LEGACY_WORKORDERS_DB):
        return LEGACY_WORKORDERS_DB
    return WORKORDERS_DB

def get_connection():
    db_file = get_db_file()
    return sqlite3.connect(db_file, check_same_thread=False)

def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS work_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT NOT NULL,
            machine_type TEXT,
            issue TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            assigned_engineer TEXT,
            created_date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

create_table()

def load_work_orders():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM work_orders ORDER BY id DESC", conn)
    conn.close()
    return df

work_orders = load_work_orders()

# ------------------------------------------------------------
# KPI CARDS
# ------------------------------------------------------------
st.subheader("📊 Work Order Overview")

total_orders = len(work_orders)
open_orders = len(work_orders[work_orders["status"] == "Open"]) if total_orders > 0 else 0
in_progress_orders = len(work_orders[work_orders["status"] == "In Progress"]) if total_orders > 0 else 0
completed_orders = len(work_orders[work_orders["status"] == "Completed"]) if total_orders > 0 else 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📋 Total Work Orders", total_orders)

with col2:
    st.metric("🟡 Open Orders", open_orders)

with col3:
    st.metric("🔵 In Progress", in_progress_orders)

with col4:
    st.metric("🟢 Completed", completed_orders)

st.divider()

# ------------------------------------------------------------
# CREATE MAINTENANCE WORK ORDER
# ------------------------------------------------------------
st.subheader("➕ Create Maintenance Work Order")

with st.form("create_work_order_form"):
    col1, col2 = st.columns(2)

    with col1:
        product_id = st.text_input("Product ID", placeholder="Example: M14860")
        machine_type = st.selectbox("Machine Type", ["L", "M", "H"])
        issue = st.text_area("Maintenance Issue", placeholder="Describe the machine problem...")

    with col2:
        priority = st.selectbox("Priority", ["Low", "Medium", "High"])
        status = st.selectbox("Status", ["Open", "In Progress", "Completed"])
        assigned_engineer = st.text_input("Assigned Engineer / Technician", placeholder="Example: technician")

    create_order_btn = st.form_submit_button("➕ Create Work Order", type="primary")

if create_order_btn:
    if not product_id.strip():
        st.error("❌ Please enter a Product ID.")
    elif not issue.strip():
        st.error("❌ Please enter the maintenance issue.")
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO work_orders
            (product_id, machine_type, issue, priority, status, assigned_engineer, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                product_id.strip().upper(),
                machine_type,
                issue.strip(),
                priority,
                status,
                assigned_engineer.strip(),
                str(date.today())
            )
        )
        conn.commit()
        conn.close()
        st.success("✅ Work Order created successfully.")
        st.rerun()

st.divider()

# ------------------------------------------------------------
# SEARCH AND FILTERS
# ------------------------------------------------------------
st.subheader("📋 Work Order Directory")

col1, col2, col3 = st.columns(3)

with col1:
    search_product = st.text_input("🔍 Search by Product ID", placeholder="Example: M14860")

with col2:
    filter_status = st.selectbox("Filter by Status", ["All", "Open", "In Progress", "Completed"])

with col3:
    filter_priority = st.selectbox("Filter by Priority", ["All", "Low", "Medium", "High"])

filtered_orders = work_orders.copy()

if search_product.strip():
    filtered_orders = filtered_orders[
        filtered_orders["product_id"].astype(str).str.contains(search_product.strip(), case=False, na=False)
    ]

if filter_status != "All":
    filtered_orders = filtered_orders[filtered_orders["status"] == filter_status]

if filter_priority != "All":
    filtered_orders = filtered_orders[filtered_orders["priority"] == filter_priority]

if len(filtered_orders) == 0:
    st.info("ℹ️ No work orders found matching filters.")
else:
    display_df = filtered_orders.rename(
        columns={
            "id": "Work Order ID",
            "product_id": "Product ID",
            "machine_type": "Machine Type",
            "issue": "Issue",
            "priority": "Priority",
            "status": "Status",
            "assigned_engineer": "Assigned Engineer",
            "created_date": "Created Date"
        }
    )
    st.dataframe(display_df, width="stretch", hide_index=True)

    csv_data = display_df.to_csv(index=False)
    st.download_button(
        "📥 Download Work Orders CSV",
        data=csv_data,
        file_name="facilityops_work_orders.csv",
        mime="text/csv"
    )

st.divider()

# ------------------------------------------------------------
# UPDATE & DELETE WORK ORDER (ROLE RESTRICTED)
# ------------------------------------------------------------
st.subheader("✏️ Manage / Update Work Order")

if len(work_orders) > 0:
    order_ids = work_orders["id"].tolist()
    selected_order_id = st.selectbox("Select Work Order ID to Update", order_ids)

    selected_data = work_orders[work_orders["id"] == selected_order_id].iloc[0]

    col1, col2, col3 = st.columns(3)

    with col1:
        new_status = st.selectbox(
            "Update Status",
            ["Open", "In Progress", "Completed"],
            index=["Open", "In Progress", "Completed"].index(selected_data["status"])
        )

    with col2:
        new_priority = st.selectbox(
            "Update Priority",
            ["Low", "Medium", "High"],
            index=["Low", "Medium", "High"].index(selected_data["priority"])
        )

    with col3:
        new_engineer = st.text_input(
            "Assigned Engineer",
            value=selected_data["assigned_engineer"]
        )

    update_col, delete_col = st.columns(2)

    with update_col:
        if st.button("💾 Update Work Order", width="stretch"):
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE work_orders
                SET status = ?, priority = ?, assigned_engineer = ?
                WHERE id = ?
                """,
                (new_status, new_priority, new_engineer, selected_order_id)
            )
            conn.commit()
            conn.close()
            st.success("✅ Work Order updated successfully.")
            st.rerun()

    with delete_col:
        if is_admin:
            if st.button("🗑️ Delete Work Order", width="stretch"):
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM work_orders WHERE id = ?", (selected_order_id,))
                conn.commit()
                conn.close()
                st.success("🗑️ Work Order deleted successfully.")
                st.rerun()
        else:
            st.warning("🔒 **Technician Notice:** Delete permission restricted to Admin users.")

else:
    st.info("ℹ️ No work orders are available to update.")

st.divider()
st.caption("FacilityOps AI Platform | Work Order Management & Access Control")