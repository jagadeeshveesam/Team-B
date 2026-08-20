import sqlite3
import pandas as pd
from datetime import datetime

# ----------------------------------------
# DATABASE CONNECTION
# ----------------------------------------

conn = sqlite3.connect("facilityops.db", check_same_thread=False)
cursor = conn.cursor()

# ----------------------------------------
# CREATE TABLES
# ----------------------------------------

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

# ----------------------------------------
# INSERT PREVENTIVE SCHEDULE
# ----------------------------------------

def add_schedule(
        product_id,
        machine_type,
        maintenance_type,
        frequency,
        next_date,
        technician,
        status,
        priority,
        checklist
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
            next_date,
            technician,
            status,
            priority,
            checklist
        )
    )

    conn.commit()

# ----------------------------------------
# GET ALL SCHEDULES
# ----------------------------------------

def get_schedules():

    return pd.read_sql(
        "SELECT * FROM preventive_schedule ORDER BY next_date",
        conn
    )

# ----------------------------------------
# UPDATE STATUS
# ----------------------------------------

def update_status(schedule_id, status):

    cursor.execute(
        """
        UPDATE preventive_schedule
        SET status=?
        WHERE id=?
        """,
        (
            status,
            schedule_id
        )
    )

    conn.commit()

# ----------------------------------------
# DELETE SCHEDULE
# ----------------------------------------

def delete_schedule(schedule_id):

    cursor.execute(
        """
        DELETE FROM preventive_schedule
        WHERE id=?
        """,
        (
            schedule_id,
        )
    )

    conn.commit()

# ----------------------------------------
# ADD MAINTENANCE HISTORY
# ----------------------------------------

def add_history(
        product_id,
        maintenance_type,
        technician,
        status,
        remarks
):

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
            product_id,
            datetime.now().strftime("%d-%m-%Y %H:%M"),
            maintenance_type,
            technician,
            status,
            remarks
        )
    )

    conn.commit()

# ----------------------------------------
# GET HISTORY
# ----------------------------------------

def get_history():

    return pd.read_sql(
        "SELECT * FROM maintenance_history ORDER BY id DESC",
        conn
    )

# ----------------------------------------
# UPCOMING MAINTENANCE
# ----------------------------------------

def upcoming():

    return pd.read_sql(
        """
        SELECT *
        FROM preventive_schedule
        WHERE status='Scheduled'
        ORDER BY next_date
        """,
        conn
    )

# ----------------------------------------
# COMPLETED MAINTENANCE
# ----------------------------------------

def completed():

    return pd.read_sql(
        """
        SELECT *
        FROM preventive_schedule
        WHERE status='Completed'
        """,
        conn
    )

# ----------------------------------------
# OVERDUE MAINTENANCE
# ----------------------------------------

def overdue():

    return pd.read_sql(
        """
        SELECT *
        FROM preventive_schedule
        WHERE status='Overdue'
        """,
        conn
    )

# ----------------------------------------
# KPI COUNTS
# ----------------------------------------

def kpi():

    df = get_schedules()

    return {
        "total": len(df),
        "scheduled": len(df[df["status"] == "Scheduled"]),
        "progress": len(df[df["status"] == "In Progress"]),
        "completed": len(df[df["status"] == "Completed"]),
        "overdue": len(df[df["status"] == "Overdue"])
    }

# ----------------------------------------
# CLOSE DATABASE
# ----------------------------------------

def close():

    conn.close()