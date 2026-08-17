import sys
import asyncio
import hashlib

# Fix Windows asyncio event loop policy for Streamlit / Ollama socket connections
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(
        asyncio.WindowsSelectorEventLoopPolicy()
    )

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import requests
import json
import sqlite3
from datetime import datetime, timedelta, date

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------
st.set_page_config(
    page_title="AGENTIC AI FOR SMART FACILITY OPERATIONS AND OPTIMIZATION",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------
# ENTERPRISE CUSTOM STYLING (CSS)
# -------------------------------
st.markdown("""
<style>
    /* Dark Theme Core */
    .stApp {
        background-color: #0B0F19;
        color: #F1F5F9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Top Hero Header Bar */
    .hero-header {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 24px 32px;
        margin-bottom: 24px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.4);
    }
    .hero-title {
        font-size: 26px;
        font-weight: 800;
        letter-spacing: 0.5px;
        background: linear-gradient(90deg, #38BDF8 0%, #818CF8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 6px;
        text-transform: uppercase;
    }
    .hero-subtitle {
        color: #94A3B8;
        font-size: 14px;
        font-weight: 400;
        margin: 0;
    }

    /* Modern Metric Containers */
    div[data-testid="stMetric"] {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 16px 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
    }
    
    /* Input Form Clean Containers */
    div[data-testid="stForm"] {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 24px;
    }

    /* Primary & Secondary Buttons */
    div.stButton > button:first-child {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------
# HELPER: OLLAMA API AUTO-FALLBACK REQUEST
# -------------------------------
def query_ollama_with_fallback(primary_url, model, prompt, timeout=120):
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    urls_to_try = [primary_url]
    if "127.0.0.1" in primary_url:
        urls_to_try.append(primary_url.replace("127.0.0.1", "localhost"))
    elif "localhost" in primary_url:
        urls_to_try.append(primary_url.replace("localhost", "127.0.0.1"))

    last_exception = None
    for url in urls_to_try:
        try:
            response = requests.post(url, json=payload, timeout=timeout)
            return response
        except requests.exceptions.RequestException as e:
            last_exception = e
            continue

    raise last_exception

# -------------------------------
# DATABASE INITIALIZATION (SQLite)
# -------------------------------
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def check_hashes(password, hashed_text):
    if make_hashes(password) == hashed_text:
        return hashed_text
    return False

def init_db():
    conn = sqlite3.connect("work_orders.db")
    c = conn.cursor()
    
    # Users Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'Operator',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Work Orders Table (Modules 5 & 6)
    c.execute('''
        CREATE TABLE IF NOT EXISTS work_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id TEXT NOT NULL,
            title TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            description TEXT,
            assigned_to TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Preventive Maintenance Schedules Table (Module 7)
    c.execute('''
        CREATE TABLE IF NOT EXISTS pm_schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id TEXT NOT NULL,
            task_name TEXT NOT NULL,
            frequency_days INTEGER NOT NULL,
            last_performed_date DATE NOT NULL,
            next_due_date DATE NOT NULL,
            assigned_tech TEXT NOT NULL,
            checklist TEXT,
            status TEXT DEFAULT 'Scheduled',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

init_db()

# Initialize Session State
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'username' not in st.session_state:
    st.session_state['username'] = ""

# -------------------------------
# AUTHENTICATION LOGIC
# -------------------------------
def login_user(username, password):
    conn = sqlite3.connect("work_orders.db")
    c = conn.cursor()
    c.execute("SELECT password FROM users WHERE username = ?", (username,))
    data = c.fetchall()
    conn.close()
    if data:
        return check_hashes(password, data[0][0])
    return False

def add_user(username, password, role="Operator"):
    conn = sqlite3.connect("work_orders.db")
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, make_hashes(password), role))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

# -------------------------------
# CENTERED COMPACT AUTHENTICATION PORTAL
# -------------------------------
if not st.session_state['logged_in']:
    # Top Banner for Unauthenticated View
    st.markdown("""
    <div class="hero-header" style="text-align: center;">
        <div class="hero-title">AGENTIC AI FOR SMART FACILITY OPERATIONS AND OPTIMIZATION</div>
        <p class="hero-subtitle">Autonomous Predictive Intelligence, Telemetry Analytics & Asset Maintenance Control</p>
    </div>
    """, unsafe_allow_html=True)

    # Centered Box layout
    _, center_col, _ = st.columns([1, 1.6, 1])

    with center_col:
        with st.container(border=True):
            st.markdown("""
            <div style="text-align: center; padding: 8px 0 16px 0;">
                <h3 style="margin: 0; color: #F8FAFC; font-weight: 700; font-size: 20px;">🔐 User Access Control</h3>
                <p style="margin: 4px 0 0 0; color: #94A3B8; font-size: 13px;">Sign in with authorized credentials or set up a new account</p>
            </div>
            """, unsafe_allow_html=True)

            auth_tab1, auth_tab2 = st.tabs(["🔑 Log In", "📝 Create Account"])

            with auth_tab1:
                login_user_input = st.text_input("Username", key="login_user", placeholder="Enter username")
                login_pass_input = st.text_input("Password", type="password", key="login_pass", placeholder="••••••••")
                
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Sign In to Portal", use_container_width=True, type="primary"):
                    if login_user(login_user_input, login_pass_input):
                        st.session_state['logged_in'] = True
                        st.session_state['username'] = login_user_input
                        st.success(f"Authenticated as {login_user_input}")
                        st.rerun()
                    else:
                        st.error("Invalid Username or Password.")

            with auth_tab2:
                new_user = st.text_input("New Username", key="reg_user", placeholder="Choose username")
                new_pass = st.text_input("New Password", type="password", key="reg_pass", placeholder="Choose password")
                confirm_pass = st.text_input("Confirm Password", type="password", key="reg_confirm_pass", placeholder="Re-enter password")
                user_role = st.selectbox("Role Assignment", ["Operator", "Maintenance Engineer", "Facility Manager"])

                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Create Account", use_container_width=True):
                    if not new_user or not new_pass:
                        st.warning("Please fill in all fields.")
                    elif new_pass != confirm_pass:
                        st.error("Passwords do not match.")
                    else:
                        if add_user(new_user, new_pass, user_role):
                            st.success("Account created! Switch to Log In tab to continue.")
                        else:
                            st.error("Username is already taken.")

else:
    # -------------------------------
    # MAIN APPLICATION (AUTHENTICATED)
    # -------------------------------
    st.sidebar.markdown(f"### 👤 Operational Session")
    st.sidebar.markdown(f"**Operator:** `{st.session_state['username']}`")
    if st.sidebar.button("🚪 Logout Session", use_container_width=True):
        st.session_state['logged_in'] = False
        st.session_state['username'] = ""
        st.rerun()

    st.sidebar.markdown("---")

    # Main Hero Title Header
    st.markdown("""
    <div class="hero-header">
        <div class="hero-title">AGENTIC AI FOR SMART FACILITY OPERATIONS AND OPTIMIZATION</div>
        <p class="hero-subtitle">Autonomous Predictive Intelligence, Telemetry Analytics & Asset Maintenance Control Platform</p>
    </div>
    """, unsafe_allow_html=True)

    # -------------------------------
    # LOAD DATA
    # -------------------------------
    uploaded_file = st.sidebar.file_uploader(
        "Upload Telemetry Data (.CSV)",
        type=["csv"]
    )

    if uploaded_file:
        df_raw = pd.read_csv(uploaded_file)

        # -------------------------------
        # SIDEBAR FILTERS
        # -------------------------------
        st.sidebar.header("Filter Telemetry")
        filtered_df = df_raw.copy()

        if "Type" in df_raw.columns:
            machine_type = st.sidebar.multiselect(
                "Machine Class / Type",
                df_raw["Type"].unique(),
                default=df_raw["Type"].unique()
            )
            filtered_df = filtered_df[filtered_df["Type"].isin(machine_type)]

        if "Machine failure" in df_raw.columns:
            failure_filter = st.sidebar.multiselect(
                "Health State",
                df_raw["Machine failure"].unique(),
                default=df_raw["Machine failure"].unique()
            )
            filtered_df = filtered_df[filtered_df["Machine failure"].isin(failure_filter)]

        df = filtered_df

        # -------------------------------
        # NAVIGATION TABS (Modules 1 - 7)
        # -------------------------------
        tab1, tab2, tab3, tab5, tab6, tab7 = st.tabs([
            "📊 EDA & Analytics", 
            "🔍 Machine Explorer", 
            "🤖 AI Diagnostics",
            "📝 Create Work Order",
            "📋 Work Order Management",
            "🗓️ Preventive Maintenance"
        ])

        # =========================================================================
        # TAB 1: EDA & PERFORMANCE ANALYTICS
        # =========================================================================
        with tab1:
            st.header("Dataset Overview")
            st.dataframe(df.head(), use_container_width=True)

            st.header("Fleet Health Indicators")
            total_machines = len(df)

            if "Machine failure" in df.columns and total_machines > 0:
                failed = df["Machine failure"].sum()
                healthy = total_machines - failed
                failure_rate = (failed / total_machines) * 100

                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Total Tracked Fleet", total_machines)
                col2.metric("Healthy Units", healthy)
                col3.metric("Failed / Critical Units", failed, delta=f"{failed} Active" if failed > 0 else "0", delta_color="inverse")
                col4.metric("Failure Rate", f"{failure_rate:.2f}%")

            st.markdown("---")
            st.header("Exploratory Data Analysis")

            col_eda1, col_eda2 = st.columns(2)
            with col_eda1:
                st.subheader("Missing Sensor Values")
                st.write(df.isnull().sum())
            with col_eda2:
                st.subheader("Sensor Parameter Summary")
                st.write(df.describe())

            numeric_df = df.select_dtypes(include=np.number)
            if not numeric_df.empty:
                st.subheader("Feature Correlation Matrix")
                fig, ax = plt.subplots(figsize=(10, 4))
                sns.heatmap(numeric_df.corr(), annot=True, cmap="Blues", ax=ax)
                st.pyplot(fig)

            st.header("Operational Distribution & Bounds")

            if "Machine failure" in df.columns and total_machines > 0:
                st.subheader("Failure Proportion")
                fig = px.pie(df, names="Machine failure", title="Healthy (0) vs Critical (1) Units", color_discrete_sequence=px.colors.qualitative.Pastel)
                st.plotly_chart(fig, use_container_width=True)

            if "Type" in df.columns and total_machines > 0:
                st.subheader("Distribution by Machine Type")
                fig = px.histogram(df, x="Type", color="Type")
                st.plotly_chart(fig, use_container_width=True)

            temp_columns = [col for col in df.columns if "temperature" in col.lower()]
            for col in temp_columns:
                st.subheader(f"{col} Monitoring")
                fig = px.histogram(df, x=col)
                st.plotly_chart(fig, use_container_width=True)

            if "Rotational speed [rpm]" in df.columns:
                st.subheader("Rotational Speed (RPM) Variation")
                fig = px.box(df, y="Rotational speed [rpm]")
                st.plotly_chart(fig, use_container_width=True)

            if "Torque [Nm]" in df.columns and "Rotational speed [rpm]" in df.columns:
                st.subheader("Torque vs Rotational Speed Profile")
                color_param = "Machine failure" if "Machine failure" in df.columns else None
                fig = px.scatter(df, x="Torque [Nm]", y="Rotational speed [rpm]", color=color_param)
                st.plotly_chart(fig, use_container_width=True)

            if "Tool wear [min]" in df.columns:
                st.subheader("Tool Wear Accumulation")
                color_param = "Machine failure" if "Machine failure" in df.columns else None
                fig = px.histogram(df, x="Tool wear [min]", color=color_param)
                st.plotly_chart(fig, use_container_width=True)

            if "Tool wear [min]" in df.columns and total_machines > 0:
                high_wear = df[df["Tool wear [min]"] > df["Tool wear [min]"].mean()]
                st.warning(f"⚠️ {len(high_wear)} units exceed average tool wear thresholds and require preventative inspection.")

        # =========================================================================
        # TAB 2: MODULE 3 - MACHINE EXPLORER
        # =========================================================================
        with tab2:
            st.header("🔍 Individual Machine Inspector")
            
            id_column = None
            for col in ["UDI", "Product ID", "id", "ID"]:
                if col in df.columns:
                    id_column = col
                    break
                    
            if id_column:
                selected_id = st.selectbox("Search / Select Machine ID", df[id_column].unique())
                machine_data = df[df[id_column] == selected_id].iloc[0]
                
                col_info, col_status = st.columns([2, 1])
                
                with col_info:
                    st.subheader("📋 Machine Parameters")
                    info_df = pd.DataFrame({
                        "Attribute": machine_data.index,
                        "Value": [str(val) for val in machine_data.values]
                    })
                    st.dataframe(info_df, hide_index=True, use_container_width=True)
                    
                with col_status:
                    st.subheader("🏥 Operational Status")
                    is_failed = machine_data.get("Machine failure", 0)
                    
                    has_high_wear = False
                    if "Tool wear [min]" in df.columns:
                        has_high_wear = machine_data["Tool wear [min]"] > df["Tool wear [min]"].mean()
                    
                    if is_failed == 1:
                        st.error("🚨 CRITICAL: FAILURE DETECTED")
                        st.write("Machine has logged a critical failure event. Shut down and check logs.")
                    elif has_high_wear:
                        st.warning("⚠️ WARNING: HIGH TOOL WEAR")
                        st.write("Machine active, but tool wear levels are higher than average parameters.")
                    else:
                        st.success("✅ HEALTHY: STABLE OPERATION")
                        st.write("All telemetry values fall within standard operational bounds.")
                
                st.subheader("🔌 Real-Time Gauge Sensors")
                sensor_cols = st.columns(3)
                
                if "Rotational speed [rpm]" in df.columns:
                    rpm_val = float(machine_data["Rotational speed [rpm]"])
                    fig_rpm = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=rpm_val,
                        title={'text': "Speed (RPM)"},
                        gauge={'axis': {'range': [df["Rotational speed [rpm]"].min(), df["Rotational speed [rpm]"].max()]}}
                    ))
                    fig_rpm.update_layout(height=240, margin=dict(l=20, r=20, t=40, b=20))
                    sensor_cols[0].plotly_chart(fig_rpm, use_container_width=True)
                    
                if "Torque [Nm]" in df.columns:
                    torque_val = float(machine_data["Torque [Nm]"])
                    fig_trq = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=torque_val,
                        title={'text': "Torque (Nm)"},
                        gauge={'axis': {'range': [df["Torque [Nm]"].min(), df["Torque [Nm]"].max()]}}
                    ))
                    fig_trq.update_layout(height=240, margin=dict(l=20, r=20, t=40, b=20))
                    sensor_cols[1].plotly_chart(fig_trq, use_container_width=True)
                    
                t_col = temp_columns[0] if temp_columns else None
                if t_col:
                    temp_val = float(machine_data[t_col])
                    fig_tmp = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=temp_val,
                        title={'text': f"{t_col}"},
                        gauge={'axis': {'range': [df[t_col].min(), df[t_col].max()]}}
                    ))
                    fig_tmp.update_layout(height=240, margin=dict(l=20, r=20, t=40, b=20))
                    sensor_cols[2].plotly_chart(fig_tmp, use_container_width=True)
                    
                # Structural Failure Analysis
                st.subheader("📉 Specific Failure Mode Diagnostics")
                failure_modes = [col for col in df.columns if col in ['TWF', 'HDF', 'PWF', 'OSF', 'RNF']]
                
                if failure_modes:
                    fail_values = [int(machine_data[col]) for col in failure_modes]
                    
                    if sum(fail_values) == 0:
                        st.info("✅ No specific failure triggers active for this unit (All modes = 0).")
                    
                    fig_fail = px.bar(
                        x=failure_modes, 
                        y=fail_values, 
                        labels={'x': 'Failure Mode Type', 'y': 'Triggered State (0 or 1)'},
                        title="Active Specific Failure Mode Triggers"
                    )
                    fig_fail.update_yaxes(range=[0, 1.1], dtick=1)
                    st.plotly_chart(fig_fail, use_container_width=True)
                else:
                    st.info("No specific operational binary failure mode columns found in dataset.")
            else:
                st.warning("Could not locate index column ('Product ID' or 'UDI') in the uploaded CSV.")

        # =========================================================================
        # TAB 3: MODULE 4 - AI MAINTENANCE ASSISTANT
        # =========================================================================
        with tab3:
            st.header("🤖 Local AI Maintenance Diagnostics (Ollama)")
            st.write("Generate custom prompt-engineered maintenance reports using local open-source LLMs.")
            
            col_m4_cfg1, col_m4_cfg2 = st.columns(2)
            with col_m4_cfg1:
                ollama_url = st.text_input("Ollama Endpoint URL", value="http://127.0.0.1:11434/api/generate", key="m4_ollama_url")
            with col_m4_cfg2:
                model_name = st.text_input("Ollama Model Name", value="llama3.2", key="m4_model_name")
            
            if id_column and 'selected_id' in locals():
                st.info(f"Target machine selected: **Machine {selected_id}**")
                
                machine_context = {k: (str(v) if not isinstance(v, (int, float, bool)) else v) for k, v in machine_data.to_dict().items()}
                
                default_prompt = (
                    f"You are an expert industrial predictive maintenance AI assistant.\n"
                    f"Review this telemetry profile for Machine {selected_id}:\n"
                    f"{json.dumps(machine_context, indent=2)}\n\n"
                    f"Please generate a structured Maintenance Report containing:\n"
                    f"1. Overall Risk Assessment\n"
                    f"2. Anomalous metrics or areas needing review\n"
                    f"3. Concrete actionable steps for shop floor engineers."
                )
                
                user_prompt = st.text_area("Assistant Directives / System Context", value=default_prompt, height=180)
                
                if st.button("🚀 Generate AI Maintenance Report", type="primary"):
                    try:
                        with st.spinner("AI is analyzing telemetry profile and generating diagnostic report..."):
                            response = query_ollama_with_fallback(ollama_url, model_name, user_prompt, timeout=120)
                            
                        if response.status_code == 200:
                            result = response.json()
                            ai_report = result.get("response", "No response output returned.")
                            
                            st.subheader("📋 AI Maintenance Diagnostic Report")
                            st.markdown(ai_report)
                        else:
                            st.error(f"Ollama server returned HTTP code: {response.status_code}.")
                    except requests.exceptions.RequestException:
                        st.error(f"Could not connect to Ollama. Ensure `ollama run {model_name}` is running locally.")
            else:
                st.warning("Please select a target machine via the Machine Explorer tab first.")

        # =========================================================================
        # TAB 4: MODULE 5 - WORK ORDER CREATION
        # =========================================================================
        with tab5:
            st.header("📝 Module 5: Create Maintenance Work Order")
            st.write("Generate and log structured maintenance tickets directly into the SQLite database.")

            with st.form("create_work_order_form", clear_on_submit=True):
                col_m1, col_m2 = st.columns(2)
                
                default_machine = selected_id if 'selected_id' in locals() else ""
                
                with col_m1:
                    wo_machine_id = st.text_input("Machine ID / Target Unit", value=str(default_machine))
                    wo_title = st.text_input("Work Order Title", placeholder="e.g., Bearing Assembly & Seal Replacement")
                    wo_priority = st.selectbox("Priority Level", ["Low", "Medium", "High", "Critical"])
                    
                with col_m2:
                    wo_assigned = st.text_input("Assigned Technician / Specialist", value=st.session_state['username'], placeholder="e.g., Tech - Team A")
                    wo_status = st.selectbox("Initial Status", ["Open", "In Progress", "Pending Parts", "Completed"])
                    
                wo_description = st.text_area("Detailed Description & Action Directives", height=120)
                
                submit_wo = st.form_submit_button("💾 Save Work Order", type="primary")
                
                if submit_wo:
                    if not wo_machine_id or not wo_title:
                        st.error("Please fill in both Machine ID and Work Order Title.")
                    else:
                        conn = sqlite3.connect("work_orders.db")
                        c = conn.cursor()
                        c.execute('''
                            INSERT INTO work_orders (machine_id, title, priority, status, description, assigned_to)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (wo_machine_id, wo_title, wo_priority, wo_status, wo_description, wo_assigned))
                        conn.commit()
                        conn.close()
                        st.success(f"Work order successfully saved for Machine {wo_machine_id}!")

        # =========================================================================
        # TAB 5: MODULE 6 - WORK ORDER MANAGEMENT
        # =========================================================================
        with tab6:
            st.header("📋 Module 6: Work Order Management Console")
            st.write("Search, filter, update, export, and delete maintenance work order tickets.")

            conn = sqlite3.connect("work_orders.db")
            wo_df = pd.read_sql_query("SELECT * FROM work_orders ORDER BY created_at DESC", conn)
            conn.close()

            if wo_df.empty:
                st.info("No work order tickets found in database. Create one in Module 5.")
            else:
                st.subheader("📊 Fleet Work Order Indicators")
                kpi1, kpi2, kpi3, kpi4 = st.columns(4)
                
                total_wo = len(wo_df)
                open_wo = len(wo_df[wo_df["status"] == "Open"])
                in_prog_wo = len(wo_df[wo_df["status"] == "In Progress"])
                critical_wo = len(wo_df[wo_df["priority"] == "Critical"])
                
                kpi1.metric("Total Tickets", total_wo)
                kpi2.metric("Open Tickets", open_wo)
                kpi3.metric("In Progress", in_prog_wo)
                kpi4.metric("Critical Priority", critical_wo, delta=f"{critical_wo} Critical" if critical_wo > 0 else "0", delta_color="inverse")

                st.markdown("---")

                col_f1, col_f2, col_f3 = st.columns(3)
                
                with col_f1:
                    search_query = st.text_input("🔍 Search Tickets", placeholder="Search Machine ID or Title...")
                with col_f2:
                    status_filter = st.multiselect("Filter Status", wo_df["status"].unique(), default=wo_df["status"].unique())
                with col_f3:
                    priority_filter = st.multiselect("Filter Priority", wo_df["priority"].unique(), default=wo_df["priority"].unique())

                filtered_wo = wo_df[
                    (wo_df["status"].isin(status_filter)) &
                    (wo_df["priority"].isin(priority_filter))
                ]

                if search_query:
                    filtered_wo = filtered_wo[
                        filtered_wo["machine_id"].astype(str).str.contains(search_query, case=False, na=False) |
                        filtered_wo["title"].astype(str).str.contains(search_query, case=False, na=False)
                    ]

                st.subheader("Work Order Database Records")
                st.dataframe(filtered_wo, hide_index=True, use_container_width=True)

                csv_data = filtered_wo.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Download Displayed Records (CSV)",
                    data=csv_data,
                    file_name="work_orders_export.csv",
                    mime="text/csv"
                )

                st.markdown("---")

                st.subheader("⚙️ Ticket Actions & Individual Ticket Export")
                col_act1, col_act2 = st.columns(2)

                selected_wo_id = st.selectbox("Select Work Order Ticket ID", wo_df["id"].tolist())

                if selected_wo_id:
                    curr_row = wo_df[wo_df["id"] == selected_wo_id].iloc[0]
                    
                    with col_act1:
                        st.write(f"**Current Status:** `{curr_row['status']}`")
                        new_status = st.selectbox("Update Status To", ["Open", "In Progress", "Pending Parts", "Completed"], key="status_select")
                        if st.button("🔄 Update Ticket Status"):
                            conn = sqlite3.connect("work_orders.db")
                            c = conn.cursor()
                            c.execute("UPDATE work_orders SET status = ? WHERE id = ?", (new_status, selected_wo_id))
                            conn.commit()
                            conn.close()
                            st.success(f"Work Order #{selected_wo_id} status updated to '{new_status}'!")
                            st.rerun()

                    with col_act2:
                        st.write(f"**Machine Unit:** `{curr_row['machine_id']}` | **Priority:** `{curr_row['priority']}`")
                        
                        single_ticket_txt = (
                            f"==================================================\n"
                            f"          MAINTENANCE WORK ORDER #{curr_row['id']}\n"
                            f"==================================================\n"
                            f"Created At   : {curr_row['created_at']}\n"
                            f"Machine ID   : {curr_row['machine_id']}\n"
                            f"Title        : {curr_row['title']}\n"
                            f"Priority     : {curr_row['priority']}\n"
                            f"Status       : {curr_row['status']}\n"
                            f"Assigned To  : {curr_row['assigned_to']}\n"
                            f"--------------------------------------------------\n"
                            f"Description / Directives:\n"
                            f"{curr_row['description']}\n"
                            f"==================================================\n"
                        )

                        col_btn1, col_btn2 = st.columns(2)
                        with col_btn1:
                            st.download_button(
                                label="📄 Export Ticket (.txt)",
                                data=single_ticket_txt,
                                file_name=f"Work_Order_{selected_wo_id}.txt",
                                mime="text/plain"
                            )
                        with col_btn2:
                            if st.button("🗑️ Delete Work Order", type="primary"):
                                conn = sqlite3.connect("work_orders.db")
                                c = conn.cursor()
                                c.execute("DELETE FROM work_orders WHERE id = ?", (selected_wo_id,))
                                conn.commit()
                                conn.close()
                                st.warning(f"Work Order #{selected_wo_id} has been deleted.")
                                st.rerun()

        # =========================================================================
        # TAB 6: MODULE 7 - PREVENTIVE MAINTENANCE & SCHEDULING
        # =========================================================================
        with tab7:
            st.header("🗓️ Module 7: Preventive Maintenance & Scheduling")
            st.write("Configure recurring preventive maintenance routines, track due dates, and run AI recommendations.")

            st.subheader("➕ Create Preventive Maintenance Schedule")
            with st.form("create_pm_schedule_form", clear_on_submit=True):
                col_pm1, col_pm2, col_pm3 = st.columns(3)
                
                default_machine = selected_id if 'selected_id' in locals() else ""
                
                with col_pm1:
                    pm_machine_id = st.text_input("Machine ID / Target Unit", value=str(default_machine))
                    pm_task_name = st.text_input("Task Name", placeholder="e.g., Hydraulic Fluid & Filter Change")
                    
                with col_pm2:
                    pm_frequency = st.number_input("Frequency Interval (Days)", min_value=1, max_value=365, value=30, step=1)
                    pm_assigned_tech = st.text_input("Assigned Technician", value=st.session_state['username'], placeholder="e.g., Tech - John Doe")
                    
                with col_pm3:
                    pm_last_date = st.date_input("Last Performed Date", value=date.today())
                    pm_next_date = pm_last_date + timedelta(days=int(pm_frequency))
                    st.info(f"📅 **Computed Next Due Date:** `{pm_next_date}`")

                pm_checklist = st.text_area(
                    "Maintenance Checklist Items (One item per line)", 
                    value="1. Inspect drive belt tension\n2. Check oil seal for leaks\n3. Calibrate sensor baseline", 
                    height=100
                )

                submit_pm = st.form_submit_button("🗓️ Save PM Schedule", type="primary")

                if submit_pm:
                    if not pm_machine_id or not pm_task_name:
                        st.error("Please provide both Machine ID and Task Name.")
                    else:
                        conn = sqlite3.connect("work_orders.db")
                        c = conn.cursor()
                        c.execute('''
                            INSERT INTO pm_schedules (machine_id, task_name, frequency_days, last_performed_date, next_due_date, assigned_tech, checklist, status)
                            VALUES (?, ?, ?, ?, ?, ?, ?, 'Scheduled')
                        ''', (pm_machine_id, pm_task_name, pm_frequency, str(pm_last_date), str(pm_next_date), pm_assigned_tech, pm_checklist))
                        conn.commit()
                        conn.close()
                        st.success(f"Preventive Maintenance schedule saved for Machine {pm_machine_id}!")
                        st.rerun()

            st.markdown("---")

            conn = sqlite3.connect("work_orders.db")
            pm_df = pd.read_sql_query("SELECT * FROM pm_schedules ORDER BY next_due_date ASC", conn)
            conn.close()

            if pm_df.empty:
                st.info("No preventive maintenance schedules set yet. Create one above!")
            else:
                today_str = str(date.today())
                pm_df["is_overdue"] = pm_df.apply(lambda r: r["next_due_date"] < today_str and r["status"] != "Completed", axis=1)
                
                st.subheader("📊 Preventive Maintenance KPI Dashboard")
                kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

                total_pm_tasks = len(pm_df)
                overdue_count = int(pm_df["is_overdue"].sum())
                due_soon_count = len(pm_df[(pm_df["next_due_date"] >= today_str) & (pm_df["status"] == "Scheduled")])
                completed_count = len(pm_df[pm_df["status"] == "Completed"])

                kpi_col1.metric("Total Schedules", total_pm_tasks)
                kpi_col2.metric("Overdue Routines", overdue_count, delta=f"-{overdue_count}" if overdue_count > 0 else "0", delta_color="inverse")
                kpi_col3.metric("Upcoming / Active", due_soon_count)
                kpi_col4.metric("Completed Runs", completed_count)

                if overdue_count > 0:
                    st.error(f"🚨 **ALERT:** {overdue_count} overdue maintenance routine(s) require immediate action!")
                    overdue_df = pm_df[pm_df["is_overdue"]]
                    st.dataframe(overdue_df[["id", "machine_id", "task_name", "next_due_date", "assigned_tech", "status"]], hide_index=True, use_container_width=True)

                st.subheader("📋 Scheduled Tasks Timeline")
                st.dataframe(pm_df[["id", "machine_id", "task_name", "frequency_days", "last_performed_date", "next_due_date", "assigned_tech", "status"]], hide_index=True, use_container_width=True)

                st.markdown("---")
                st.subheader("⚙️ PM Task Execution & Work Order Conversion")
                
                col_pm_act1, col_pm_act2 = st.columns(2)
                selected_pm_id = st.selectbox("Select PM Schedule ID to Manage", pm_df["id"].tolist())

                if selected_pm_id:
                    curr_pm = pm_df[pm_df["id"] == selected_pm_id].iloc[0]

                    with col_pm_act1:
                        st.write(f"**Task:** `{curr_pm['task_name']}`")
                        st.write(f"**Assigned Specialist:** `{curr_pm['assigned_tech']}`")
                        st.markdown("**Checklist Items:**")
                        st.code(curr_pm["checklist"] if curr_pm["checklist"] else "No checklist items defined.")

                        if st.button("⚡ Convert to Active Work Order"):
                            conn = sqlite3.connect("work_orders.db")
                            c = conn.cursor()
                            c.execute('''
                                INSERT INTO work_orders (machine_id, title, priority, status, description, assigned_to)
                                VALUES (?, ?, 'Medium', 'Open', ?, ?)
                            ''', (
                                curr_pm["machine_id"], 
                                f"[PM AUTO] {curr_pm['task_name']}", 
                                f"Preventive Maintenance Checklist:\n{curr_pm['checklist']}", 
                                curr_pm["assigned_tech"]
                            ))
                            conn.commit()
                            conn.close()
                            st.success(f"Generated official Work Order for Machine {curr_pm['machine_id']}! Check Module 6.")

                    with col_pm_act2:
                        st.write(f"**Next Due Date:** `{curr_pm['next_due_date']}`")
                        
                        if st.button("✅ Mark as Performed & Advance Date"):
                            new_last = str(date.today())
                            new_next = str(date.today() + timedelta(days=int(curr_pm["frequency_days"])))
                            
                            conn = sqlite3.connect("work_orders.db")
                            c = conn.cursor()
                            c.execute('''
                                UPDATE pm_schedules 
                                SET last_performed_date = ?, next_due_date = ?, status = 'Scheduled'
                                WHERE id = ?
                            ''', (new_last, new_next, selected_pm_id))
                            conn.commit()
                            conn.close()
                            st.success(f"PM Schedule #{selected_pm_id} updated! Next due date set to {new_next}.")
                            st.rerun()

                        if st.button("🗑️ Delete PM Schedule", type="primary"):
                            conn = sqlite3.connect("work_orders.db")
                            c = conn.cursor()
                            c.execute("DELETE FROM pm_schedules WHERE id = ?", (selected_pm_id,))
                            conn.commit()
                            conn.close()
                            st.warning(f"PM Schedule #{selected_pm_id} deleted.")
                            st.rerun()

                st.markdown("---")
                st.subheader("🤖 AI Preventive Maintenance Recommendations")
                st.write("Leverage local Ollama model to generate customized maintenance routines based on telemetry data.")

                col_ollama1, col_ollama2 = st.columns(2)
                with col_ollama1:
                    pm_ollama_url = st.text_input("Ollama Endpoint URL", value="http://127.0.0.1:11434/api/generate", key="pm_ollama_url")
                with col_ollama2:
                    pm_model_name = st.text_input("Ollama Model Name", value="llama3.2", key="pm_model_name")

                if st.button("✨ Generate AI PM Recommendations"):
                    target_machine_id = selected_id if 'selected_id' in locals() else (curr_pm["machine_id"] if 'curr_pm' in locals() else "1")
                    
                    m_ctx = {}
                    if 'machine_data' in locals():
                        m_ctx = {k: (str(v) if not isinstance(v, (int, float, bool)) else v) for k, v in machine_data.to_dict().items()}
                    
                    pm_ai_prompt = (
                        f"You are an expert industrial reliability engineer.\n"
                        f"Target Machine telemetry profile: {json.dumps(m_ctx, indent=2)}\n\n"
                        f"Please recommend:\n"
                        f"1. Optimal Preventive Maintenance Frequency (in days)\n"
                        f"2. A 5-point step-by-step physical maintenance checklist\n"
                        f"3. High-risk mechanical components to audit."
                    )

                    try:
                        with st.spinner("AI is generating PM recommendations based on machine telemetry..."):
                            res = query_ollama_with_fallback(pm_ollama_url, pm_model_name, pm_ai_prompt, timeout=120)
                        if res.status_code == 200:
                            st.markdown(res.json().get("response", "No response received."))
                        else:
                            st.error(f"Ollama returned status code {res.status_code}.")
                    except requests.exceptions.RequestException:
                        st.error(f"Could not reach Ollama server. Ensure `ollama run {pm_model_name}` is active in your terminal.")

    else:
        st.info("Upload CSV file to start predictive maintenance analysis")