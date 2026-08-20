import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, timedelta

# -----------------------------------------
# OLLAMA
# -----------------------------------------
try:
    import ollama
    OLLAMA_AVAILABLE = True
except:
    OLLAMA_AVAILABLE = False

# -----------------------------------------
# DATABASE
# -----------------------------------------
conn = sqlite3.connect("facilityops.db", check_same_thread=False)
cursor = conn.cursor()

# Existing work order database
work_conn = sqlite3.connect("work_orders.db", check_same_thread=False)
work_cursor = work_conn.cursor()

# -----------------------------------------
# TABLES
# -----------------------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS preventive_schedule(

id INTEGER PRIMARY KEY AUTOINCREMENT,

product_id TEXT,

machine_type TEXT,

maintenance_type TEXT,

frequency TEXT,

next_date TEXT,

technician TEXT,

status TEXT,

priority TEXT,

checklist TEXT

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS maintenance_history(

id INTEGER PRIMARY KEY AUTOINCREMENT,

product_id TEXT,

maintenance_date TEXT,

maintenance_type TEXT,

technician TEXT,

status TEXT,

remarks TEXT

)
""")

conn.commit()

# -----------------------------------------
# LOAD DATASET
# -----------------------------------------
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

# -----------------------------------------
# PAGE
# -----------------------------------------
def preventive_page():

    st.title("🛠 Preventive Maintenance")

    st.caption(
        "Create preventive schedules, assign technicians, "
        "track maintenance, generate work orders and AI recommendations."
    )

    st.divider()

    # ---------------- KPI -----------------

    schedule_df = pd.read_sql(
        "SELECT * FROM preventive_schedule",
        conn
    )

    total = len(schedule_df)

    scheduled = len(
        schedule_df[schedule_df["status"] == "Scheduled"]
    )

    progress = len(
        schedule_df[schedule_df["status"] == "In Progress"]
    )

    completed = len(
        schedule_df[schedule_df["status"] == "Completed"]
    )

    overdue = len(
        schedule_df[schedule_df["status"] == "Overdue"]
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Total", total)
    c2.metric("Scheduled", scheduled)
    c3.metric("In Progress", progress)
    c4.metric("Completed", completed)
    c5.metric("Overdue", overdue)

    st.divider()

    tabs = st.tabs(
        [
            "Create Schedule",
            "Maintenance Calendar",
            "Upcoming",
            "History",
            "AI Recommendation"
        ]
    )

    # =====================================
    # TAB 1
    # =====================================

    with tabs[0]:

        st.subheader("Create Preventive Schedule")

        left, right = st.columns(2)

        with left:

            product_id = st.selectbox(
                "Product ID",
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

            maintenance_type = st.selectbox(
                "Maintenance Type",
                [
                    "Inspection",
                    "Cleaning",
                    "Lubrication",
                    "Calibration",
                    "Replacement"
                ]
            )

            frequency = st.selectbox(
                "Frequency",
                [
                    "Daily",
                    "Weekly",
                    "Monthly",
                    "Quarterly",
                    "Yearly"
                ]
            )

        with right:

            technician = st.selectbox(
                "Assign Technician",
                engineers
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

            next_date = st.date_input(
                "Next Maintenance Date"
            )

            status = "Scheduled"

        st.subheader("Maintenance Checklist")

        oil = st.checkbox("Check Lubrication")
        bearing = st.checkbox("Inspect Bearings")
        belt = st.checkbox("Inspect Belt")
        bolt = st.checkbox("Tighten Bolts")
        temp = st.checkbox("Temperature Inspection")
        vibration = st.checkbox("Vibration Check")
        sensor = st.checkbox("Sensor Calibration")
        electrical = st.checkbox("Electrical Inspection")

        checklist = []

        if oil:
            checklist.append("Lubrication")

        if bearing:
            checklist.append("Bearing Inspection")

        if belt:
            checklist.append("Belt Inspection")

        if bolt:
            checklist.append("Bolt Tightening")

        if temp:
            checklist.append("Temperature Check")

        if vibration:
            checklist.append("Vibration Analysis")

        if sensor:
            checklist.append("Sensor Calibration")

        if electrical:
            checklist.append("Electrical Inspection")

        remarks = st.text_area(
            "Additional Notes"
        )

        if st.button(
            "Create Preventive Schedule",
            use_container_width=True
        ):

            cursor.execute(
                """
                INSERT INTO preventive_schedule
                (
                    product_id,
                    machine_type,
                    maintenance_type,
                    frequency,
                    next_date,
                    technician,
                    status,
                    priority,
                    checklist
                )

                VALUES
                (?,?,?,?,?,?,?,?,?)
                """,
                (
                    product_id,
                    machine_type,
                    maintenance_type,
                    frequency,
                    str(next_date),
                    technician,
                    status,
                    priority,
                    ",".join(checklist)
                )
            )

            conn.commit()

            # Auto Create Work Order

            work_cursor.execute(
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
                    f"Preventive Maintenance ({maintenance_type})",
                    priority,
                    technician,
                    "Open",
                    datetime.now().strftime("%d-%m-%Y %H:%M")
                )
            )

            work_conn.commit()

            st.success(
                "Preventive Schedule Created Successfully."
            )

            st.success(
                "Work Order Generated Automatically."
            )

            st.rerun()
                # =====================================
    # TAB 2 - MAINTENANCE CALENDAR
    # =====================================

    with tabs[1]:

        st.subheader("📅 Maintenance Calendar")

        calendar_df = pd.read_sql(
            "SELECT * FROM preventive_schedule ORDER BY next_date",
            conn
        )

        if calendar_df.empty:

            st.info("No preventive maintenance schedules available.")

        else:

            calendar_df["next_date"] = pd.to_datetime(
                calendar_df["next_date"]
            )

            st.dataframe(
                calendar_df,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Manage Schedule")

            selected_id = st.selectbox(
                "Select Schedule",
                calendar_df["id"]
            )

            selected = calendar_df[
                calendar_df["id"] == selected_id
            ].iloc[0]

            col1, col2 = st.columns(2)

            with col1:

                new_status = st.selectbox(
                    "Update Status",
                    [
                        "Scheduled",
                        "In Progress",
                        "Completed",
                        "Overdue"
                    ]
                )

                if st.button("Update Status"):

                    cursor.execute(
                        """
                        UPDATE preventive_schedule
                        SET status=?
                        WHERE id=?
                        """,
                        (
                            new_status,
                            selected_id
                        )
                    )

                    conn.commit()

                    if new_status == "Completed":

                        cursor.execute(
                            """
                            INSERT INTO maintenance_history
                            (
                                product_id,
                                maintenance_date,
                                maintenance_type,
                                technician,
                                status,
                                remarks
                            )

                            VALUES
                            (?,?,?,?,?,?)
                            """,
                            (
                                selected["product_id"],
                                datetime.now().strftime("%d-%m-%Y %H:%M"),
                                selected["maintenance_type"],
                                selected["technician"],
                                "Completed",
                                "Preventive maintenance completed"
                            )
                        )

                        conn.commit()

                    st.success("Status Updated Successfully")

                    st.rerun()

            with col2:

                if st.button(
                    "Delete Schedule",
                    use_container_width=True
                ):

                    cursor.execute(
                        """
                        DELETE FROM preventive_schedule
                        WHERE id=?
                        """,
                        (
                            selected_id,
                        )
                    )

                    conn.commit()

                    st.success("Schedule Deleted")

                    st.rerun()

    # =====================================
    # TAB 3 - UPCOMING
    # =====================================

    with tabs[2]:

        st.subheader("Upcoming Maintenance")

        upcoming_df = pd.read_sql(
            "SELECT * FROM preventive_schedule",
            conn
        )

        if upcoming_df.empty:

            st.info("No schedules available.")

        else:

            upcoming_df["next_date"] = pd.to_datetime(
                upcoming_df["next_date"]
            )

            today = pd.Timestamp.today()

            next7 = today + timedelta(days=7)

            upcoming = upcoming_df[
                (upcoming_df["next_date"] >= today) &
                (upcoming_df["next_date"] <= next7)
            ]

            overdue = upcoming_df[
                upcoming_df["next_date"] < today
            ]

            col1, col2 = st.columns(2)

            with col1:

                st.success(
                    f"Upcoming Maintenance : {len(upcoming)}"
                )

                st.dataframe(
                    upcoming,
                    use_container_width=True
                )

            with col2:

                st.error(
                    f"Overdue Maintenance : {len(overdue)}"
                )

                st.dataframe(
                    overdue,
                    use_container_width=True
                )

    # =====================================
    # TAB 4 - HISTORY
    # =====================================

    with tabs[3]:

        st.subheader("Maintenance History")

        history = pd.read_sql(
            "SELECT * FROM maintenance_history ORDER BY id DESC",
            conn
        )

        if history.empty:

            st.info("No maintenance history found.")

        else:

            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True
            )

            csv = history.to_csv(index=False)

            st.download_button(
                "Download History",
                csv,
                "maintenance_history.csv",
                "text/csv",
                use_container_width=True
            )

    # =====================================
    # ANALYTICS
    # =====================================

    st.divider()

    st.header("📊 Preventive Maintenance Analytics")

    analytics = pd.read_sql(
        "SELECT * FROM preventive_schedule",
        conn
    )

    if not analytics.empty:

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Maintenance Status")

            st.bar_chart(
                analytics["status"].value_counts()
            )

        with col2:

            st.subheader("Maintenance Frequency")

            st.bar_chart(
                analytics["frequency"].value_counts()
            )

        st.divider()

        col3, col4 = st.columns(2)

        with col3:

            st.subheader("Engineer Workload")

            st.bar_chart(
                analytics["technician"].value_counts()
            )

        with col4:

            st.subheader("Maintenance Type")

            st.bar_chart(
                analytics["maintenance_type"].value_counts()
            )

        st.divider()

        st.success(f"""

Total Schedules : {len(analytics)}

Scheduled : {len(analytics[analytics['status']=='Scheduled'])}

Completed : {len(analytics[analytics['status']=='Completed'])}

Overdue : {len(analytics[analytics['status']=='Overdue'])}

In Progress : {len(analytics[analytics['status']=='In Progress'])}

""")
            # =====================================
    # TAB 5 - AI RECOMMENDATION
    # =====================================

    with tabs[4]:

        st.subheader("🤖 AI Preventive Maintenance Assistant")

        product_id = st.selectbox(
            "Select Product ID for AI Analysis",
            product_ids,
            key="ai_product"
        )

        machine = machine_df[
            machine_df["Product ID"] == product_id
        ].iloc[0]

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Machine Type",
                machine["Type"]
            )

            st.metric(
                "RPM",
                machine["Rotational speed [rpm]"]
            )

            st.metric(
                "Torque",
                machine["Torque [Nm]"]
            )

            st.metric(
                "Tool Wear",
                machine["Tool wear [min]"]
            )

        with col2:

            st.metric(
                "Air Temp",
                machine["Air temperature [K]"]
            )

            st.metric(
                "Process Temp",
                machine["Process temperature [K]"]
            )

            failure = "YES" if machine["Machine failure"] == 1 else "NO"

            st.metric(
                "Failure",
                failure
            )

        st.divider()

        # -------------------------
        # Risk Calculation
        # -------------------------

        risk = "LOW"

        if machine["Tool wear [min]"] > 200:
            risk = "MEDIUM"

        if machine["Tool wear [min]"] > 240:
            risk = "HIGH"

        if machine["Machine failure"] == 1:
            risk = "CRITICAL"

        if risk == "LOW":
            st.success("🟢 Low Risk Machine")

        elif risk == "MEDIUM":
            st.warning("🟡 Medium Risk")

        elif risk == "HIGH":
            st.error("🟠 High Risk")

        else:
            st.error("🔴 Critical Risk")

        st.divider()

        if st.button(
            "Generate AI Recommendation",
            use_container_width=True
        ):

            if not OLLAMA_AVAILABLE:

                st.error(
                    "Ollama is not installed."
                )

            else:

                prompt = f"""
You are an Industrial Preventive Maintenance Engineer.

Machine Details

Product ID : {product_id}

Machine Type : {machine["Type"]}

Air Temperature : {machine["Air temperature [K]"]}

Process Temperature : {machine["Process temperature [K]"]}

RPM : {machine["Rotational speed [rpm]"]}

Torque : {machine["Torque [Nm]"]}

Tool Wear : {machine["Tool wear [min]"]}

Machine Failure : {machine["Machine failure"]}

Generate

1. Machine Health

2. Failure Probability

3. Preventive Maintenance Recommendation

4. Spare Parts Needed

5. Maintenance Checklist

6. Estimated Downtime

7. Safety Precautions

8. Technician Notes

9. Final Conclusion

Use markdown headings.
"""

                with st.spinner(
                    "Generating AI Recommendation..."
                ):

                    try:

                        response = ollama.chat(

                            model="llama3.2",

                            messages=[

                                {
                                    "role":"user",
                                    "content":prompt
                                }

                            ]

                        )

                        report = response["message"]["content"]

                        st.success(
                            "AI Recommendation Generated"
                        )

                        st.markdown(report)

                        st.divider()

                        # -----------------------
                        # Automatic Next Date
                        # -----------------------

                        if frequency == "Daily":
                            next_service = datetime.now() + timedelta(days=1)

                        elif frequency == "Weekly":
                            next_service = datetime.now() + timedelta(days=7)

                        elif frequency == "Monthly":
                            next_service = datetime.now() + timedelta(days=30)

                        elif frequency == "Quarterly":
                            next_service = datetime.now() + timedelta(days=90)

                        else:
                            next_service = datetime.now() + timedelta(days=365)

                        st.info(
                            f"Suggested Next Maintenance : {next_service.strftime('%d-%m-%Y')}"
                        )

                        report_text = f"""

=====================================

AGENTIC FACILITYOPS AI PLATFORM

PREVENTIVE MAINTENANCE REPORT

=====================================

Generated On

{datetime.now()}

-------------------------------------

Product ID

{product_id}

Machine Type

{machine["Type"]}

Risk Level

{risk}

-------------------------------------

AI REPORT

-------------------------------------

{report}

-------------------------------------

Recommended Next Maintenance

{next_service.strftime('%d-%m-%Y')}

"""

                        st.download_button(

                            "Download Preventive Report",

                            report_text,

                            f"Preventive_Report_{product_id}.txt",

                            "text/plain",

                            use_container_width=True

                        )

                    except Exception as e:

                        st.error(str(e))