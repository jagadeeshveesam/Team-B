import streamlit as st
import pandas as pd
import requests
import os
from utils import require_login, render_sidebar

# ----------------------------------------------------
# Page Configuration & Guard
# ----------------------------------------------------
st.set_page_config(
    page_title="FacilityOps AI - Machine Explorer",
    page_icon="⚙",
    layout="wide"
)

require_login()
render_sidebar()

st.title("⚙ Machine Explorer & AI Maintenance Assistant")
st.caption("Inspect live machine telemetry, failure metrics, health status, and generate AI reports")

# ----------------------------------------------------
# Load Dataset
# ----------------------------------------------------
DATA_PATH = "data/ai4i2020.csv"

if not os.path.exists(DATA_PATH):
    st.error(f"❌ Dataset file not found at path: `{DATA_PATH}`")
    st.stop()

@st.cache_data
def load_data(path):
    return pd.read_csv(path)

df = load_data(DATA_PATH)

# ----------------------------------------------------
# Search Machine
# ----------------------------------------------------
st.header("🔍 Search Machine")

product_id_input = st.text_input(
    "Enter Product ID (Example: M14860 or L47180)",
    value=""
)

if product_id_input.strip() == "":
    machine = df.iloc[0]
else:
    machine_df = df[
        df["Product ID"].astype(str).str.upper() == product_id_input.strip().upper()
    ]
    if machine_df.empty:
        st.error(f"❌ Product ID `{product_id_input}` not found in dataset.")
        st.stop()
    machine = machine_df.iloc[0]

# ----------------------------------------------------
# Machine Information
# ----------------------------------------------------
st.subheader("📋 Machine Information")

col1, col2, col3 = st.columns(3)

with col1:
    st.write("**Product ID:**", machine["Product ID"])
    st.write("**Machine Type:**", machine["Type"])
    st.write("**UDI:**", machine["UDI"])

with col2:
    st.write("**Air Temperature:**", f"{machine['Air temperature [K]']} K")
    st.write("**Process Temperature:**", f"{machine['Process temperature [K]']} K")

with col3:
    if machine["Machine failure"] == 1:
        st.error("🔴 Machine Failure Detected")
    else:
        st.success("🟢 Machine Operating Normally")

st.divider()

# ----------------------------------------------------
# Live Sensor Values
# ----------------------------------------------------
st.subheader("📡 Live Sensor Values")

c1, c2, c3 = st.columns(3)

with c1:
    st.metric(
        "⚙ Rotational Speed",
        f"{int(machine['Rotational speed [rpm]'])} RPM"
    )

with c2:
    st.metric(
        "🔩 Torque",
        f"{machine['Torque [Nm]']} Nm"
    )

with c3:
    st.metric(
        "🛠 Tool Wear",
        f"{int(machine['Tool wear [min]'])} min"
    )

st.divider()

# ----------------------------------------------------
# Failure Analysis
# ----------------------------------------------------
st.subheader("⚠ Failure Analysis")

left, right = st.columns(2)

def status_label(flag):
    return "🔴 Detected" if flag == 1 else "🟢 Normal"

with left:
    st.write("**Tool Wear Failure (TWF):**", status_label(machine["TWF"]))
    st.write("**Heat Dissipation Failure (HDF):**", status_label(machine["HDF"]))
    st.write("**Power Failure (PWF):**", status_label(machine["PWF"]))

with right:
    st.write("**Overstrain Failure (OSF):**", status_label(machine["OSF"]))
    st.write("**Random Failure (RNF):**", status_label(machine["RNF"]))

st.divider()

# ----------------------------------------------------
# Health Status
# ----------------------------------------------------
st.subheader("❤️ Machine Health Status")

tool_wear = machine["Tool wear [min]"]
torque = machine["Torque [Nm]"]

if machine["Machine failure"] == 1:
    health = "Critical"
elif tool_wear > 180 or torque > 60:
    health = "Warning"
else:
    health = "Healthy"

if health == "Healthy":
    st.success("🟢 HEALTHY — Machine telemetry within optimal operating parameters.")
elif health == "Warning":
    st.warning("🟡 WARNING — High tool wear or torque detected. Maintenance recommended.")
else:
    st.error("🔴 CRITICAL — Active machine failure detected. Immediate maintenance required.")

st.divider()

# ----------------------------------------------------
# AI Maintenance Assistant (Ollama + Llama 3)
# ----------------------------------------------------
st.header("🤖 AI Maintenance Assistant")

user_prompt_custom = st.text_area(
    "Custom Prompt Instructions",
    value="""Generate a professional predictive maintenance report.

Include the following sections:
1. Machine Condition
2. Sensor Analysis
3. Failure Analysis
4. Root Cause Analysis
5. Recommended Maintenance
6. Risk Level
7. Preventive Measures
8. Future Monitoring Suggestions

Write the report in concise professional engineering language.""",
    height=180
)

if "machine_report" not in st.session_state:
    st.session_state.machine_report = ""

if st.button("🚀 Generate AI Report", type="primary"):
    final_prompt = f"""
You are a Senior Industrial Predictive Maintenance Engineer.

Machine Details:
- Product ID: {machine['Product ID']}
- Machine Type: {machine['Type']}
- UDI: {machine['UDI']}

Sensor Readings:
- Air Temperature: {machine['Air temperature [K]']} K
- Process Temperature: {machine['Process temperature [K]']} K
- Rotational Speed: {machine['Rotational speed [rpm]']} RPM
- Torque: {machine['Torque [Nm]']} Nm
- Tool Wear: {machine['Tool wear [min]']} min

Failure Flags:
- Machine Failure: {machine['Machine failure']}
- Tool Wear Failure (TWF): {machine['TWF']}
- Heat Dissipation Failure (HDF): {machine['HDF']}
- Power Failure (PWF): {machine['PWF']}
- Overstrain Failure (OSF): {machine['OSF']}
- Random Failure (RNF): {machine['RNF']}

User Instructions:
{user_prompt_custom}
"""

    with st.spinner("Connecting to Ollama & Generating AI Report..."):
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "llama3",
                    "prompt": final_prompt,
                    "stream": False
                },
                timeout=180
            )

            if response.status_code == 200:
                res_data = response.json()
                st.session_state.machine_report = res_data.get("response", "")
            else:
                st.error("Failed to generate report from Ollama API.")
                st.code(response.text)

        except Exception as e:
            st.error("❌ Unable to connect to Ollama.")
            st.info("""
To enable AI feature generation:
1. Ensure Ollama is running:
   `ollama serve`
2. Ensure Llama 3 model is pulled:
   `ollama pull llama3`
            """)

if st.session_state.machine_report:
    st.success("✅ AI Analysis Completed")
    st.subheader("📄 AI Generated Maintenance Report")
    st.markdown(st.session_state.machine_report)

    st.download_button(
        "📥 Download Report (.txt)",
        st.session_state.machine_report,
        file_name=f"{machine['Product ID']}_maintenance_report.txt",
        mime="text/plain"
    )

st.divider()

# ----------------------------------------------------
# Summary Table
# ----------------------------------------------------
st.subheader("📋 Machine Summary")

summary_df = pd.DataFrame({
    "Parameter": [
        "Product ID",
        "Machine Type",
        "Air Temperature",
        "Process Temperature",
        "Rotational Speed",
        "Torque",
        "Tool Wear",
        "Health Status"
    ],
    "Value": [
        machine["Product ID"],
        machine["Type"],
        f"{machine['Air temperature [K]']} K",
        f"{machine['Process temperature [K]']} K",
        f"{int(machine['Rotational speed [rpm]'])} RPM",
        f"{machine['Torque [Nm]']} Nm",
        f"{int(machine['Tool wear [min]'])} min",
        health
    ]
})

st.dataframe(summary_df, width="stretch")