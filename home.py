import streamlit as st
from utils import require_login, render_sidebar, init_session_state

def show_home_page():
    """Renders the authenticated Home Page with Ink Wash color scheme."""
    require_login()
    render_sidebar()

    username = st.session_state.get("username", "User")
    role = st.session_state.get("role", "Technician")
    role_icon = "👨💼" if role == "Admin" else "👨🔧"

    # Title & Subtitle Header
    st.markdown(
        """
        <div style='text-align:center; padding:10px 0 20px 0;'>
            <h1 style='color:#252525 !important; font-size:46px; font-weight:800; margin-bottom:5px;'>
                🏭 FacilityOps AI Platform
            </h1>
            <p style='color:#545454 !important; font-size:20px; font-weight:500; margin-top:0;'>
                AI Powered Predictive Maintenance System
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Welcome Banner (Ink Wash Dark Gradient)
    st.markdown(
        f"""
        <div class="dark-container" style='background: linear-gradient(135deg, #252525 0%, #545454 100%);
                    padding: 24px; border-radius: 12px; color: #FFFFFF; margin-bottom: 25px;
                    border: 1px solid #252525; box-shadow: 0 4px 15px rgba(37,37,37,0.15);'>
            <h2 style='color:#FFFFFF !important; margin:0 0 8px 0; font-size:28px;'>
                Welcome back, {username} 👋
            </h2>
            <p style='color:#CFCFCF !important; margin:0; font-size:16px;'>
                Role: <b>{role_icon} {role}</b>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    # Feature Cards (Monochrome Cards)
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            """
            <div class="facility-card">
                <h3 style="color:#252525 !important; margin-top:0;">📊 Dashboard</h3>
                <p style="color:#545454 !important; font-size:14px;">Predictive maintenance analytics & KPIs.</p>
                <ul style="color:#252525 !important; padding-left:18px; font-size:13px;">
                    <li>Real-time telemetry KPIs</li>
                    <li>Failure distribution trends</li>
                    <li>Sensor telemetry box plots</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="facility-card">
                <h3 style="color:#252525 !important; margin-top:0;">⚙ Machine Explorer</h3>
                <p style="color:#545454 !important; font-size:14px;">Monitor machine sensors and health.</p>
                <ul style="color:#252525 !important; padding-left:18px; font-size:13px;">
                    <li>Search by Product ID</li>
                    <li>Live sensor gauges</li>
                    <li>Ollama AI Assistant</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="facility-card">
                <h3 style="color:#252525 !important; margin-top:0;">🛠 Work Orders</h3>
                <p style="color:#545454 !important; font-size:14px;">Manage maintenance work tasks.</p>
                <ul style="color:#252525 !important; padding-left:18px; font-size:13px;">
                    <li>Work order lifecycle</li>
                    <li>Priority & Status tracking</li>
                    <li>Role-based CRUD permissions</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col4:
        st.markdown(
            """
            <div class="facility-card">
                <h3 style="color:#252525 !important; margin-top:0;">📅 Maintenance</h3>
                <p style="color:#545454 !important; font-size:14px;">Plan & track preventive maintenance.</p>
                <ul style="color:#252525 !important; padding-left:18px; font-size:13px;">
                    <li>Calendar & timeline</li>
                    <li>Overdue & upcoming tasks</li>
                    <li>AI 12-section recommendations</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("---")

    # About Section
    st.subheader("📖 About the Project")
    st.write(
        """
FacilityOps AI is an enterprise-grade predictive maintenance platform
developed using **Python, Streamlit, Pandas, Plotly, SQLite, and Ollama (Llama 3)**.

The system enables industrial operations to:

- 📊 Monitor machine performance through interactive analytics dashboards.
- ⚙ Explore individual machine health using live sensor data.
- 🤖 Generate AI-powered maintenance recommendations using Ollama and Llama 3.
- 🛠 Create, assign, and track maintenance work orders with RBAC access control.
- 📅 Schedule and monitor preventive maintenance activities across machines.

This platform is modeled after modern enterprise asset management solutions
such as IBM Maximo and Siemens MindSphere.
        """
    )

    st.markdown("---")
    st.caption("<center>Developed for Infosys Springboard | FacilityOps AI Platform</center>", unsafe_allow_html=True)

if __name__ == "__main__":
    show_home_page()
