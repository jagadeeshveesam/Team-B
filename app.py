import streamlit as st

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Agentic FacilityOps AI Platform",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# IMPORT LOGIN
# ============================================================

from login import login_page


# ============================================================
# IMPORT ALL MODULES
# ============================================================

from dashboard import dashboard_page
from machine_explorer import machine_explorer_page
from ai_maintenance import ai_maintenance_page
from work_order import work_order_page
from preventive_maintenance import preventive_page


# ============================================================
# SESSION STATE
# ============================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "role" not in st.session_state:
    st.session_state.role = "User"


# ============================================================
# LOGIN PROTECTION
# ============================================================

if not st.session_state.logged_in:

    login_page()

    # Stop the rest of the application
    st.stop()


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("🏭 Agentic FacilityOps AI")

st.sidebar.markdown("---")


# ============================================================
# LOGGED-IN USER
# ============================================================

st.sidebar.success(
    f"👤 Logged in as: {st.session_state.username}"
)

st.sidebar.caption(
    f"Role: {st.session_state.role}"
)


# ============================================================
# LOGOUT
# ============================================================

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):

    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = "User"

    st.rerun()


st.sidebar.markdown("---")


# ============================================================
# NAVIGATION
# ============================================================

page = st.sidebar.radio(
    "📌 Select Module",
    [
        "📊 Dashboard",
        "🔍 Machine Explorer",
        "🤖 AI Maintenance Assistant",
        "🛠 Work Order Creation",
        "🗓 Preventive Maintenance"
    ]
)


# ============================================================
# PROJECT MODULES INFORMATION
# ============================================================

st.sidebar.markdown("---")

st.sidebar.info(
    """
### 📂 Project Modules

📊 Dashboard

🔍 Machine Explorer

🤖 AI Maintenance Assistant

🛠 Work Order Creation

🗓 Preventive Maintenance
"""
)


st.sidebar.markdown("---")

st.sidebar.success(
    "🚀 Agentic FacilityOps AI Platform"
)


# ============================================================
# PAGE ROUTING
# ============================================================

if page == "📊 Dashboard":

    dashboard_page()


elif page == "🔍 Machine Explorer":

    machine_explorer_page()


elif page == "🤖 AI Maintenance Assistant":

    ai_maintenance_page()


elif page == "🛠 Work Order Creation":

    work_order_page()


elif page == "🗓 Preventive Maintenance":

    preventive_page()