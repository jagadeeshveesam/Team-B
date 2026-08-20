import sqlite3
import hashlib
import os
import shutil
from datetime import datetime, date
import streamlit as st

# Database filenames at project root
USERS_DB = "users.db"
WORKORDERS_DB = "workorders.db"
MAINTENANCE_DB = "maintenance.db"

# Legacy data paths (for fallback migration)
LEGACY_WORKORDERS_DB = "data/work_orders.db"
LEGACY_MAINTENANCE_DB = "data/maintenance_schedule.db"

# Ink Wash Color Palette Constants
COLOR_INK_BLACK = "#252525"
COLOR_CHARCOAL = "#545454"
COLOR_SLATE_GRAY = "#7D7D7D"
COLOR_LIGHT_WASH = "#CFCFCF"
COLOR_SURFACE_LIGHT = "#F5F5F5"

# ----------------------------------------------------
# Database Connections & Initialization
# ----------------------------------------------------

def get_db_connection(db_path):
    """Establishes an SQLite connection with thread safety disabled for Streamlit."""
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_user_database():
    """Initializes users.db with schema and default demo accounts."""
    conn = get_db_connection(USERS_DB)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # Seed Default Accounts (admin / technician)
    default_admin_pw = hash_password("admin123")
    default_tech_pw = hash_password("tech123")
    now_str = str(date.today())

    cursor.execute("""
        INSERT OR IGNORE INTO users (username, password, role, created_at)
        VALUES (?, ?, ?, ?)
    """, ("admin", default_admin_pw, "Admin", now_str))

    cursor.execute("""
        INSERT OR IGNORE INTO users (username, password, role, created_at)
        VALUES (?, ?, ?, ?)
    """, ("technician", default_tech_pw, "Technician", now_str))

    conn.commit()
    conn.close()

def init_app_databases():
    """Ensures workorders.db and maintenance.db exist, migrating legacy data if needed."""
    if not os.path.exists(WORKORDERS_DB):
        if os.path.exists(LEGACY_WORKORDERS_DB):
            shutil.copy(LEGACY_WORKORDERS_DB, WORKORDERS_DB)
        else:
            conn = get_db_connection(WORKORDERS_DB)
            conn.cursor().execute("""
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

    if not os.path.exists(MAINTENANCE_DB):
        if os.path.exists(LEGACY_MAINTENANCE_DB):
            shutil.copy(LEGACY_MAINTENANCE_DB, MAINTENANCE_DB)
        else:
            conn = get_db_connection(MAINTENANCE_DB)
            conn.cursor().execute("""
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

# ----------------------------------------------------
# Security & Hashing
# ----------------------------------------------------

def hash_password(password: str) -> str:
    """Hashes plain text password using SHA-256."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

# ----------------------------------------------------
# Authentication Logic
# ----------------------------------------------------

def authenticate_user(username, password):
    """Authenticates user credentials against users.db."""
    init_user_database()
    if not username or not password:
        return False, None

    hashed_pw = hash_password(password)
    conn = get_db_connection(USERS_DB)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, role FROM users WHERE username = ? AND password = ?",
        (username.strip(), hashed_pw)
    )
    user = cursor.fetchone()
    conn.close()

    if user:
        return True, {"id": user["id"], "username": user["username"], "role": user["role"]}
    return False, None

def register_user(username, password, confirm_password, role):
    """Validates and registers a new user."""
    init_user_database()
    username = username.strip()
    
    if not username or not password:
        return False, "⚠ Please enter username and password."
    if password != confirm_password:
        return False, "❌ Password and Confirm Password must match."
    if len(password) < 4:
        return False, "⚠ Password should be at least 4 characters long."
    if role not in ["Admin", "Technician"]:
        return False, "⚠ Invalid role selected."

    hashed_pw = hash_password(password)
    now_str = str(date.today())

    conn = get_db_connection(USERS_DB)
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return False, "❌ Username already exists."

    try:
        cursor.execute(
            "INSERT INTO users (username, password, role, created_at) VALUES (?, ?, ?, ?)",
            (username, hashed_pw, role, now_str)
        )
        conn.commit()
        conn.close()
        return True, "✅ Registration successful. Please login."
    except sqlite3.IntegrityError:
        conn.close()
        return False, "❌ Username already exists."
    except Exception as e:
        conn.close()
        return False, f"❌ Registration error: {str(e)}"

# ----------------------------------------------------
# Session & Guard Helper Functions
# ----------------------------------------------------

def init_session_state():
    """Initializes authentication session state variables."""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = ""
    if "role" not in st.session_state:
        st.session_state.role = ""

def logout_user():
    """Clears session state and redirects to Login."""
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""
    st.rerun()

def require_login():
    """Protects pages from unauthenticated access."""
    init_session_state()
    if not st.session_state.get("logged_in", False):
        st.markdown(
            """
            <div style="background-color:#F5F5F5; border-left:6px solid #252525; padding:18px; border-radius:8px; margin-top:20px;">
                <h3 style="color:#252525 !important; margin:0 0 8px 0;">🔒 Access Restricted</h3>
                <p style="color:#545454 !important; margin:0; font-size:16px;">
                    Please login to access FacilityOps AI Platform.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.stop()

def require_admin():
    """Protects Admin-only actions or pages."""
    require_login()
    if st.session_state.get("role") != "Admin":
        st.error("🚫 Access Denied: Admin privileges required.")
        st.stop()

# ----------------------------------------------------
# Shared UI & CSS with High Contrast Button/Banner Text
# ----------------------------------------------------

def apply_global_styles():
    """Applies high-contrast CSS overrides for buttons, banners, inputs, and sidebars."""
    st.markdown("""
        <style>
        /* Main App Background & Text */
        .stApp {
            background-color: #F5F5F5 !important;
            color: #252525 !important;
        }

        /* Default Main Text Elements */
        [data-testid="stMainBlockContainer"] p,
        [data-testid="stMainBlockContainer"] li,
        [data-testid="stMainBlockContainer"] label {
            color: #252525 !important;
        }

        /* Headings in Main Container */
        [data-testid="stMainBlockContainer"] h1,
        [data-testid="stMainBlockContainer"] h2,
        [data-testid="stMainBlockContainer"] h3 {
            color: #252525 !important;
            font-weight: 700 !important;
        }
        [data-testid="stMainBlockContainer"] h4,
        [data-testid="stMainBlockContainer"] h5,
        [data-testid="stMainBlockContainer"] h6 {
            color: #545454 !important;
            font-weight: 600 !important;
        }

        /* FIX 1: Enforce Bright White Text & SVG Icons on All Buttons (including Form Submit) */
        .stButton > button,
        .stFormSubmitButton > button,
        .stDownloadButton > button,
        button[data-testid^="stBaseButton"],
        button[data-baseweb="button"] {
            background-color: #252525 !important;
            color: #FFFFFF !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            border: 1px solid #252525 !important;
        }

        .stButton > button *,
        .stFormSubmitButton > button *,
        .stDownloadButton > button *,
        button[data-testid^="stBaseButton"] *,
        button[data-baseweb="button"] * {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
            stroke: #FFFFFF !important;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover,
        .stDownloadButton > button:hover,
        button[data-testid^="stBaseButton"]:hover,
        button[data-baseweb="button"]:hover {
            background-color: #545454 !important;
            border-color: #545454 !important;
            color: #FFFFFF !important;
        }

        .stButton > button:hover *,
        .stFormSubmitButton > button:hover *,
        .stDownloadButton > button:hover *,
        button[data-testid^="stBaseButton"]:hover *,
        button[data-baseweb="button"]:hover * {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
            stroke: #FFFFFF !important;
        }

        /* FIX 2: Dark Banner & Container High-Contrast Text Override */
        .dark-container,
        .dark-container *,
        [data-testid="stMainBlockContainer"] .dark-container,
        [data-testid="stMainBlockContainer"] .dark-container *,
        .dark-container h1, .dark-container h2, .dark-container h3,
        .dark-container p, .dark-container span, .dark-container b, .dark-container div {
            color: #FFFFFF !important;
        }

        /* FIX 3: Form Inputs & Selectbox Background & Text */
        div[data-baseweb="select"] > div,
        input, select, textarea {
            background-color: #FFFFFF !important;
            color: #252525 !important;
            border: 1px solid #CFCFCF !important;
            border-radius: 6px !important;
        }

        div[data-baseweb="select"] *,
        div[data-baseweb="popover"] * {
            color: #252525 !important;
        }

        /* FIX 4: Sidebar Scope (#252525 background, Bright White & High-Contrast Text) */
        [data-testid="stSidebar"] {
            background-color: #252525 !important;
            border-right: 1px solid #CFCFCF !important;
        }

        [data-testid="stSidebar"] *,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] a,
        [data-testid="stSidebarNav"] span,
        [data-testid="stSidebarNav"] a span {
            color: #FFFFFF !important;
        }

        /* Sidebar user badge styling */
        [data-testid="stSidebar"] code {
            background-color: #FFFFFF !important;
            color: #252525 !important;
            font-weight: 700 !important;
            padding: 3px 10px !important;
            border-radius: 6px !important;
            display: inline-block !important;
        }

        /* Card Containers */
        .facility-card {
            background-color: #FFFFFF !important;
            border-radius: 12px;
            padding: 24px;
            box-shadow: 0 4px 12px rgba(37,37,37,0.06);
            border: 1px solid #CFCFCF !important;
            margin-bottom: 16px;
        }
        </style>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Renders the dynamic sidebar with Ink Wash styling."""
    init_session_state()
    apply_global_styles()

    with st.sidebar:
        st.markdown(
            """
            <div style='text-align: center; padding: 12px 0;'>
                <h2 style='color:#FFFFFF !important; margin:0; font-size:24px;'>🏭 FacilityOps AI</h2>
                <p style='color:#CFCFCF !important; font-size:12px; margin:0;'>Predictive Maintenance Platform</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown("---")

        username = st.session_state.get("username", "Guest")
        role = st.session_state.get("role", "Guest")
        role_icon = "👨💼" if role == "Admin" else "👨🔧"

        st.markdown(
            f"""
            <div style='padding: 4px 0;'>
                <div style='margin-bottom: 8px;'>
                    <span style='color:#FFFFFF !important; font-weight:600;'>👤 User:</span> 
                    <span style='background-color:#FFFFFF !important; color:#252525 !important; padding:4px 10px; border-radius:6px; font-weight:700; font-family:monospace; display:inline-block;'>{username}</span>
                </div>
                <div>
                    <span style='color:#FFFFFF !important; font-weight:600;'>Role:</span> 
                    <span style='color:#FFFFFF !important;'>{role_icon} <b>{role}</b></span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown("---")

        if st.button("🚪 Logout", width="stretch"):
            logout_user()
