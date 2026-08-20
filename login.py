import streamlit as st
import sqlite3
import hashlib


# ============================================================
# DATABASE
# ============================================================

DB_NAME = "users.db"


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def create_users_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'User'
        )
    """)

    conn.commit()
    conn.close()


create_users_table()


# ============================================================
# PASSWORD HASHING
# ============================================================

def hash_password(password):

    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


# ============================================================
# CHECK LOGIN
# ============================================================

def check_login(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    hashed_password = hash_password(password)

    cursor.execute(
        """
        SELECT username, role
        FROM users
        WHERE username = ? AND password = ?
        """,
        (username, hashed_password)
    )

    user = cursor.fetchone()

    conn.close()

    return user


# ============================================================
# REGISTER USER
# ============================================================

def register_user(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        hashed_password = hash_password(password)

        cursor.execute(
            """
            INSERT INTO users (username, password, role)
            VALUES (?, ?, ?)
            """,
            (username, hashed_password, "User")
        )

        conn.commit()
        conn.close()

        return True

    except sqlite3.IntegrityError:

        conn.close()

        return False


# ============================================================
# CSS
# ============================================================

def login_css():

    st.markdown("""
    <style>

    /* ==============================
       PAGE
    ============================== */

    .stApp {

        background:
            radial-gradient(
                circle at 50% 10%,
                rgba(20, 170, 200, 0.12),
                transparent 35%
            ),
            linear-gradient(
                135deg,
                #03080c,
                #071217,
                #03070a
            );

        color: white;
    }


    .block-container {

        max-width: 820px !important;

        padding-top: 30px !important;

        padding-bottom: 30px !important;
    }


    /* ==============================
       BRAND
    ============================== */

    .brand-name {

        text-align: center;

        color: #43e6d0;

        font-size: 32px;

        font-weight: 800;

        margin-top: 8px;
    }


    .brand-subtitle {

        text-align: center;

        color: #f2cf64;

        font-size: 14px;

        font-weight: 600;

        margin-top: 8px;
    }


    .admin-badge {

        text-align: center;

        color: #ffd966;

        font-size: 12px;

        font-weight: 750;

        letter-spacing: 0.8px;

        margin-top: 18px;

        margin-bottom: 35px;
    }


    /* ==============================
       LOGIN TITLE
    ============================== */

    .login-title {

        color: #ffe18a;

        font-size: 23px;

        font-weight: 750;

        margin-top: 15px;

        margin-bottom: 20px;
    }


    /* ==============================
       LABELS
    ============================== */

    label {

        color: #f2d66d !important;

        font-weight: 650 !important;
    }


    /* ==============================
       INPUT
    ============================== */

    .stTextInput input {

        height: 48px !important;

        background: #172228 !important;

        color: white !important;

        border: 1px solid #3a4c53 !important;

        border-radius: 9px !important;

        font-size: 15px !important;
    }


    .stTextInput input:focus {

        border: 1px solid #43ddff !important;

        box-shadow:
            0 0 0 1px #43ddff,
            0 0 15px rgba(67, 221, 255, 0.15) !important;
    }


    /* ==============================
       BUTTON
    ============================== */

    .stButton > button {

        width: 100%;

        height: 50px;

        border-radius: 9px;

        border: none;

        background:
            linear-gradient(
                90deg,
                #159ee8,
                #24a9ef
            );

        color: white;

        font-size: 16px;

        font-weight: 750;

        margin-top: 15px;
    }


    .stButton > button:hover {

        background:
            linear-gradient(
                90deg,
                #19b4f5,
                #2bc7ef
            );

        transform: translateY(-2px);
    }


    /* ==============================
       TABS
    ============================== */

    button[data-baseweb="tab"] {

        color: #aeb9be !important;

        font-size: 15px !important;

        font-weight: 650 !important;
    }


    button[data-baseweb="tab"][aria-selected="true"] {

        color: #53e4ff !important;
    }


    div[data-baseweb="tab-highlight"] {

        background-color: #42dfff !important;
    }


    /* ==============================
       FOOTER
    ============================== */

    .footer {

        text-align: center;

        color: #596970;

        font-size: 12px;

        margin-top: 35px;
    }

    </style>
    """, unsafe_allow_html=True)


# ============================================================
# LOGIN PAGE
# ============================================================

def login_page():

    login_css()


    # ========================================================
    # LOGO
    # ========================================================

    st.markdown(
        "<div style='text-align:center;font-size:48px;'>🏭</div>",
        unsafe_allow_html=True
    )


    # ========================================================
    # BRAND NAME
    # ========================================================

    st.markdown(
        """
        <div class="brand-name">
            Agentic FacilityOps AI
        </div>
        """,
        unsafe_allow_html=True
    )


    # ========================================================
    # SUBTITLE
    # ========================================================

    st.markdown(
        """
        <div class="brand-subtitle">
            Intelligent Facility Management Platform
        </div>
        """,
        unsafe_allow_html=True
    )


    # ========================================================
    # ADMIN BADGE
    # ========================================================

    st.markdown(
        """
        <div class="admin-badge">
            🔐 ADMINISTRATOR PORTAL
        </div>
        """,
        unsafe_allow_html=True
    )


    # ========================================================
    # TABS
    # ========================================================

    sign_in_tab, register_tab = st.tabs(
        [
            "🔐 Sign in",
            "📁 Register User"
        ]
    )


    # ========================================================
    # SIGN IN
    # ========================================================

    with sign_in_tab:

        # IMPORTANT:
        # Use Streamlit markdown only for the heading.
        # Do not put the heading inside another HTML div.

        st.markdown(
            "### 🔐 Sign In to Your Enterprise Account"
        )


        username = st.text_input(
            "Username",
            placeholder="Enter your username",
            key="login_username"
        )


        password = st.text_input(
            "Password",
            placeholder="Enter your password",
            type="password",
            key="login_password"
        )


        login_clicked = st.button(
            "🔑 Log In",
            use_container_width=True,
            key="login_button"
        )


        if login_clicked:

            if username.strip() == "":

                st.warning(
                    "Please enter your username."
                )

            elif password == "":

                st.warning(
                    "Please enter your password."
                )

            else:

                user = check_login(
                    username.strip(),
                    password
                )

                if user:

                    st.session_state.logged_in = True

                    st.session_state.username = user[0]

                    st.session_state.role = user[1]

                    st.success(
                        f"Welcome back, {user[0]}!"
                    )

                    st.rerun()

                else:

                    st.error(
                        "Invalid username or password."
                    )


    # ========================================================
    # REGISTER
    # ========================================================

    with register_tab:

        st.markdown(
            "### 👤 Create Your Enterprise Account"
        )


        new_username = st.text_input(
            "Username",
            placeholder="Create a username",
            key="register_username"
        )


        new_password = st.text_input(
            "Password",
            placeholder="Create a password",
            type="password",
            key="register_password"
        )


        confirm_password = st.text_input(
            "Confirm Password",
            placeholder="Re-enter your password",
            type="password",
            key="register_confirm_password"
        )


        register_clicked = st.button(
            "👤 Create Account",
            use_container_width=True,
            key="register_button"
        )


        if register_clicked:

            if new_username.strip() == "":

                st.warning(
                    "Please enter a username."
                )

            elif new_password == "":

                st.warning(
                    "Please enter a password."
                )

            elif confirm_password == "":

                st.warning(
                    "Please confirm your password."
                )

            elif len(new_username.strip()) < 3:

                st.warning(
                    "Username must contain at least 3 characters."
                )

            elif len(new_password) < 6:

                st.warning(
                    "Password must contain at least 6 characters."
                )

            elif new_password != confirm_password:

                st.error(
                    "Passwords do not match."
                )

            else:

                created = register_user(
                    new_username.strip(),
                    new_password
                )

                if created:

                    st.success(
                        "Account created successfully!"
                    )

                    st.info(
                        "Go to the Sign in tab and log in."
                    )

                else:

                    st.error(
                        "This username already exists."
                    )


    # ========================================================
    # FOOTER
    # ========================================================

    st.markdown(
        """
        <div class="footer">
            © 2026 Agentic FacilityOps AI Platform
            • Secure Enterprise Access
        </div>
        """,
        unsafe_allow_html=True
    )