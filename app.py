#hello
import streamlit as st
from utils import (
    init_user_database,
    init_app_databases,
    init_session_state,
    authenticate_user,
    register_user,
    apply_global_styles
)
from home import show_home_page

# ----------------------------------------------------
# Page Configuration
# ----------------------------------------------------
st.set_page_config(
    page_title="FacilityOps AI Platform",
    page_icon="🏭",
    layout="wide"
)

# Initialize Session State & SQLite Databases
init_session_state()
init_user_database()
init_app_databases()

# ----------------------------------------------------
# Main Routing Logic
# ----------------------------------------------------
if st.session_state.get("logged_in", False):
    show_home_page()
else:
    apply_global_styles()

    # Enterprise Ink Wash Header
    st.markdown(
        """
        <div style='text-align:center; margin-top:20px; margin-bottom:30px;'>
            <h1 style='color:#252525 !important; font-size:48px; font-weight:800; margin-bottom:5px;'>
                🏭 FacilityOps AI Platform
            </h1>
            <p style='color:#545454 !important; font-size:20px; font-weight:500; margin-top:0;'>
                AI Powered Predictive Maintenance System
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Center Login Form Container
    col_l, col_main, col_r = st.columns([1, 2, 1])

    with col_main:
        st.markdown("<div class='facility-card'>", unsafe_allow_html=True)
        tab_login, tab_register = st.tabs(["🔐 Login", "📝 Register"])

        # ----------------------------------------------------
        # Tab 1: LOGIN
        # ----------------------------------------------------
        with tab_login:
            st.subheader("Login to your Account")
            login_username = st.text_input("Username", key="login_username_input", placeholder="Enter username")
            login_password = st.text_input("Password", type="password", key="login_password_input", placeholder="Enter password")

            st.write("")
            if st.button("🔐 Login", width="stretch", type="primary"):
                if not login_username.strip() or not login_password.strip():
                    st.warning("⚠ Please enter username and password.")
                else:
                    success, user_info = authenticate_user(login_username, login_password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.username = user_info["username"]
                        st.session_state.role = user_info["role"]
                        st.success(f"✅ Welcome, {user_info['username']}!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password.")

            st.markdown("---")
            st.caption("Don't have an account? Switch to the **Register** tab above.")

        # ----------------------------------------------------
        # Tab 2: REGISTER
        # ----------------------------------------------------
        with tab_register:
            st.subheader("Create a New Account")

            reg_username = st.text_input("Username", key="reg_username_input", placeholder="Choose a username")
            reg_password = st.text_input("Password", type="password", key="reg_password_input", placeholder="Choose a password")
            reg_confirm_password = st.text_input("Confirm Password", type="password", key="reg_confirm_input", placeholder="Confirm password")
            reg_role = st.selectbox("Select Role", ["Technician", "Admin"], key="reg_role_input")

            st.markdown(
                """
                <div style="background-color:#F5F5F5; border-left:4px solid #7D7D7D; padding:12px; border-radius:6px; margin:10px 0;">
                    <p style="color:#545454 !important; font-size:13px; margin:0;">
                        <b>Security Note on Admin Accounts:</b><br>
                        In enterprise environments, Admin accounts are created by existing system Administrators.
                        Open registration for Admin is available here for project demonstration purposes.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")
            if st.button("📝 Register Account", width="stretch"):
                if not reg_username.strip() or not reg_password.strip():
                    st.warning("⚠ Please enter username and password.")
                elif reg_password != reg_confirm_password:
                    st.error("❌ Password and Confirm Password must match.")
                else:
                    success, message = register_user(reg_username, reg_password, reg_confirm_password, reg_role)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.caption("<center>Infosys Springboard Project | FacilityOps AI Platform</center>", unsafe_allow_html=True)