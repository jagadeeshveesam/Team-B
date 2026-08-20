import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import requests
import os
from datetime import datetime, date
from utils import require_login, render_sidebar, MAINTENANCE_DB, LEGACY_MAINTENANCE_DB, WORKORDERS_DB, LEGACY_WORKORDERS_DB

# ----------------------------------------------------------
# PAGE CONFIGURATION & AUTH GUARD
# ----------------------------------------------------------
st.set_page_config(
    page_title="FacilityOps AI - Maintenance Schedule",
    page_icon="📅",
    layout="wide"
)

require_login()
render_sidebar()

st.title("📅 Preventive Maintenance Schedule")
st.markdown(
    "Create and manage preventive maintenance schedules, assign technicians, "
    "monitor maintenance activities, and generate AI-powered maintenance recommendations."
)

current_role = st.session_state.get("role", "Technician")
is_admin = (current_role == "Admin")

# ----------------------------------------------------------
# DATABASE CONNECTION
# ----------------------------------------------------------
def get_db_file():
    if os.path.exists(MAINTENANCE_DB):
        return MAINTENANCE_DB
    elif os.path.exists(LEGACY_MAINTENANCE_DB):
        return LEGACY_MAINTENANCE_DB
    return MAINTENANCE_DB

def get_connection():
    db_file = get_db_file()
    return sqlite3.connect(db_file, check_same_thread=False)

def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS maintenance_schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT,
            machine_type TEXT,
            maintenance_type TEXT,
            frequency TEXT,
            technician TEXT,
            scheduled_date TEXT,
            status TEXT,
            checklist TEXT,
            remarks TEXT
        )
    """)
    conn.commit()
    conn.close()

create_table()

def load_data():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM maintenance_schedule", conn)
    conn.close()
    return df

df = load_data()

# ----------------------------------------------------------
# KPI CARDS
# ----------------------------------------------------------
total = len(df)
today_date = date.today()

upcoming = len(
    df[pd.to_datetime(df["scheduled_date"], errors="coerce").dt.date >= today_date]
) if total > 0 else 0

overdue = len(
    df[
        (pd.to_datetime(df["scheduled_date"], errors="coerce").dt.date < today_date) &
        (df["status"] != "Completed")
    ]
) if total > 0 else 0

completed = len(df[df["status"] == "Completed"]) if total > 0 else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("📅 Total Schedules", total)
c2.metric("⏳ Upcoming", upcoming)
c3.metric("🔴 Overdue", overdue)
c4.metric("✅ Completed", completed)

st.divider()

# ----------------------------------------------------------
# CREATE MAINTENANCE SCHEDULE
# ----------------------------------------------------------
st.subheader("➕ Create Preventive Maintenance Schedule")

with st.form("schedule_form"):
    col1, col2 = st.columns(2)

    with col1:
        product_id = st.text_input("Product ID", placeholder="Example: M14860")
        machine_type = st.selectbox("Machine Type", ["L", "M", "H"])
        maintenance_type = st.selectbox(
            "Maintenance Type",
            ["Inspection", "Lubrication", "Calibration", "Cleaning", "Replacement", "Safety Check"]
        )
        frequency = st.selectbox(
            "Maintenance Frequency",
            ["Daily", "Weekly", "Monthly", "Quarterly", "Yearly"]
        )

    with col2:
        technician = st.text_input("Assigned Technician", placeholder="Example: technician")
        scheduled_date = st.date_input("Scheduled Date", value=today_date)
        status = st.selectbox("Status", ["Scheduled", "In Progress", "Completed"])
        checklist = st.text_area("Maintenance Checklist", placeholder="1. Check oil level\n2. Inspect bearings...")
        remarks = st.text_area("Remarks", placeholder="Additional notes...")

    submit_schedule = st.form_submit_button("Create Schedule", type="primary")

if submit_schedule:
    if not product_id.strip():
        st.error("❌ Please enter a Product ID.")
    else:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO maintenance_schedule
            (product_id, machine_type, maintenance_type, frequency, technician, scheduled_date, status, checklist, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                product_id.strip().upper(),
                machine_type,
                maintenance_type,
                frequency,
                technician.strip(),
                str(scheduled_date),
                status,
                checklist.strip(),
                remarks.strip()
            )
        )
        conn.commit()
        conn.close()
        st.success("✅ Maintenance Schedule Created Successfully")
        st.rerun()

st.divider()

# ----------------------------------------------------------
# SEARCH & FILTERS
# ----------------------------------------------------------
st.subheader("🔍 Search & Filter Maintenance Schedules")

col1, col2, col3 = st.columns(3)

with col1:
    search_query = st.text_input("Search Product ID", placeholder="Example: M14860")

with col2:
    tech_options = ["All"]
    if len(df) > 0 and "technician" in df.columns:
        tech_options += sorted(df["technician"].dropna().unique().tolist())
    technician_filter = st.selectbox("Assigned Technician", tech_options)

with col3:
    status_filter = st.selectbox("Maintenance Status", ["All", "Scheduled", "In Progress", "Completed"])

filtered = df.copy()

if search_query.strip():
    filtered = filtered[filtered["product_id"].astype(str).str.contains(search_query.strip(), case=False, na=False)]

if technician_filter != "All":
    filtered = filtered[filtered["technician"] == technician_filter]

if status_filter != "All":
    filtered = filtered[filtered["status"] == status_filter]

st.markdown("### 📅 Maintenance Directory")
if len(filtered) == 0:
    st.info("No maintenance schedules available matching filters.")
else:
    st.dataframe(filtered.sort_values("scheduled_date"), width="stretch", hide_index=True)

st.divider()

# ----------------------------------------------------------
# UPCOMING & OVERDUE
# ----------------------------------------------------------
col_up, col_over = st.columns(2)

with col_up:
    st.subheader("⏳ Upcoming Maintenance")
    if len(df) > 0:
        df_copy = df.copy()
        df_copy["scheduled_date_dt"] = pd.to_datetime(df_copy["scheduled_date"], errors="coerce")
        upcoming_df = df_copy[df_copy["scheduled_date_dt"].dt.date >= today_date].sort_values("scheduled_date_dt")
        if len(upcoming_df):
            st.dataframe(upcoming_df.drop(columns=["scheduled_date_dt"]), width="stretch", hide_index=True)
        else:
            st.success("No upcoming maintenance tasks.")
    else:
        st.info("No schedule data.")

with col_over:
    st.subheader("🔴 Overdue Maintenance")
    if len(df) > 0:
        df_copy = df.copy()
        df_copy["scheduled_date_dt"] = pd.to_datetime(df_copy["scheduled_date"], errors="coerce")
        overdue_df = df_copy[
            (df_copy["scheduled_date_dt"].dt.date < today_date) & (df_copy["status"] != "Completed")
        ]
        if len(overdue_df):
            st.error(f"🚨 {len(overdue_df)} Overdue Maintenance Tasks Found")
            st.dataframe(overdue_df.drop(columns=["scheduled_date_dt"]), width="stretch", hide_index=True)
        else:
            st.success("No overdue maintenance tasks.")
    else:
        st.info("No schedule data.")

st.divider()

# ----------------------------------------------------------
# MAINTENANCE DASHBOARD & ANALYTICS
# ----------------------------------------------------------
st.subheader("📊 Maintenance Analytics Dashboard")

INK_WASH_COLORS = ["#252525", "#7D7D7D", "#545454", "#CFCFCF"]

if len(df) > 0:
    col1, col2 = st.columns(2)
    with col1:
        status_fig = px.pie(df, names="status", title="Maintenance Status Distribution", color_discrete_sequence=INK_WASH_COLORS, template="plotly_white")
        st.plotly_chart(status_fig, width="stretch")

    with col2:
        frequency_fig = px.bar(df, x="frequency", title="Maintenance Frequency Count", color="frequency", color_discrete_sequence=INK_WASH_COLORS, template="plotly_white")
        st.plotly_chart(frequency_fig, width="stretch")

    col3, col4 = st.columns(2)
    with col3:
        technician_fig = px.histogram(df, x="technician", title="Technician Workload", color="technician", color_discrete_sequence=INK_WASH_COLORS, template="plotly_white")
        st.plotly_chart(technician_fig, width="stretch")

    with col4:
        timeline = df.groupby("scheduled_date").size().reset_index(name="Tasks")
        timeline_fig = px.line(timeline, x="scheduled_date", y="Tasks", markers=True, title="Maintenance Timeline", color_discrete_sequence=["#252525"], template="plotly_white")
        st.plotly_chart(timeline_fig, width="stretch")

st.divider()

# ----------------------------------------------------------
# UPDATE / DELETE SCHEDULE
# ----------------------------------------------------------
st.subheader("✏️ Update Maintenance Status")

if len(df) > 0:
    ids = df["id"].tolist()
    selected_id = st.selectbox("Select Maintenance ID", ids)
    selected = df[df["id"] == selected_id].iloc[0]

    col1, col2 = st.columns(2)
    with col1:
        current_status_idx = ["Scheduled", "In Progress", "Completed"].index(selected["status"]) if selected["status"] in ["Scheduled", "In Progress", "Completed"] else 0
        new_status = st.selectbox("Status", ["Scheduled", "In Progress", "Completed"], index=current_status_idx)

    with col2:
        new_remarks = st.text_input("Remarks", value=str(selected["remarks"] or ""))

    col3, col4 = st.columns(2)
    with col3:
        if st.button("💾 Update Schedule", width="stretch"):
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE maintenance_schedule SET status = ?, remarks = ? WHERE id = ?",
                (new_status, new_remarks, selected_id)
            )
            conn.commit()
            conn.close()
            st.success("✅ Schedule Updated Successfully")
            st.rerun()

    with col4:
        if is_admin:
            if st.button("🗑 Delete Schedule", width="stretch"):
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM maintenance_schedule WHERE id = ?", (selected_id,))
                conn.commit()
                conn.close()
                st.success("🗑 Schedule Deleted Successfully")
                st.rerun()
        else:
            st.warning("🔒 **Technician Notice:** Delete permission restricted to Admin users.")

st.divider()

# ----------------------------------------------------------
# GENERATE PREVENTIVE WORK ORDER
# ----------------------------------------------------------
st.subheader("🛠 Generate Preventive Work Order")

if len(df) > 0:
    work_order_sched_id = st.selectbox("Select Schedule to Convert to Work Order", df["id"].tolist())
    sched_item = df[df["id"] == work_order_sched_id].iloc[0]

    if st.button("🛠 Generate Work Order"):
        work_db = WORKORDERS_DB if os.path.exists(WORKORDERS_DB) else LEGACY_WORKORDERS_DB
        work_conn = sqlite3.connect(work_db, check_same_thread=False)
        work_cursor = work_conn.cursor()
        work_cursor.execute("""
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
        work_cursor.execute(
            """
            INSERT INTO work_orders (product_id, machine_type, issue, priority, status, assigned_engineer, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sched_item["product_id"],
                sched_item["machine_type"],
                f"Preventive Maintenance: {sched_item['maintenance_type']}",
                "Medium",
                "Open",
                sched_item["technician"],
                str(date.today())
            )
        )
        work_conn.commit()
        work_conn.close()
        st.success(f"✅ Preventive Work Order generated for Machine `{sched_item['product_id']}`!")

st.divider()

# ----------------------------------------------------------
# AI MAINTENANCE RECOMMENDATION (Ollama + Llama 3)
# ----------------------------------------------------------
st.subheader("🤖 AI Maintenance Recommendation")
st.info(
    "This AI assistant uses **Ollama + Llama 3** to analyze the preventive maintenance schedule "
    "and generate a comprehensive 12-section engineering recommendation report."
)

if len(df) > 0:
    ai_schedule_id = st.selectbox("Select Maintenance Schedule for AI Report", df["id"].tolist(), key="ai_schedule_select")
    m_item = df[df["id"] == ai_schedule_id].iloc[0]

    if st.button("🚀 Generate AI Maintenance Recommendation", type="primary"):
        ai_prompt = f"""
You are a Senior Industrial Predictive Maintenance Engineer.

Analyze the following preventive maintenance schedule.

Machine Information:
- Product ID: {m_item['product_id']}
- Machine Type: {m_item['machine_type']}
- Maintenance Type: {m_item['maintenance_type']}
- Frequency: {m_item['frequency']}
- Technician: {m_item['technician']}
- Status: {m_item['status']}
- Checklist: {m_item['checklist']}
- Remarks: {m_item['remarks']}

Generate a professional report containing:
1. Executive Summary
2. Machine Health
3. Maintenance Summary
4. Potential Risks
5. Root Cause Analysis
6. Recommended Maintenance Actions
7. Safety Precautions
8. Spare Parts Required
9. Estimated Downtime
10. Maintenance Priority
11. Future Preventive Recommendations
12. Overall Conclusion
"""

        with st.spinner("Connecting to Ollama & Generating AI Recommendation..."):
            try:
                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": "llama3",
                        "prompt": ai_prompt,
                        "stream": False
                    },
                    timeout=180
                )

                if response.status_code == 200:
                    report_text = response.json().get("response", "")
                    if not report_text.strip():
                        st.warning("AI returned an empty response.")
                    else:
                        st.success("✅ AI Maintenance Recommendation Report Generated Successfully")
                        st.markdown("## 📄 AI Maintenance Report")
                        st.markdown(report_text)

                        st.download_button(
                            label="📥 Download AI Report (.txt)",
                            data=report_text,
                            file_name=f"{m_item['product_id']}_AI_Report.txt",
                            mime="text/plain"
                        )
                else:
                    st.error("Failed to generate report from Ollama API.")
                    st.code(response.text)

            except Exception as e:
                st.error("❌ Unable to connect to Ollama.")
                st.info("""
To run local AI generation:
1. Start Ollama server:
   `ollama serve`
2. Pull Llama 3 model:
   `ollama pull llama3`
                """)

st.divider()
st.caption("FacilityOps AI Platform | Preventive Maintenance Schedule | Infosys Springboard")
