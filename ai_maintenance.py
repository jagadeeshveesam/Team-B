import streamlit as st
import pandas as pd
from datetime import datetime

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False


# ---------------------------------------------
# AI Maintenance Assistant
# ---------------------------------------------
def ai_maintenance_page():

    st.title("🤖 AI Maintenance Assistant")
    st.markdown(
        """
Generate **AI-powered predictive maintenance reports**
using **Ollama (Llama 3.2)** and Prompt Engineering.
"""
    )

    st.markdown("---")

    if not OLLAMA_AVAILABLE:
        st.warning(
            "⚠ The `ollama` Python package is not installed. "
            "Run `pip install ollama` and make sure the Ollama app is running "
            "before generating a report."
        )

    uploaded_file = st.file_uploader(
        "📂 Upload AI4I Dataset",
        type=["csv"]
    )

    if uploaded_file is None:
        st.info("Please upload ai4i2020.csv")
        return

    # -----------------------------
    # Read Dataset
    # -----------------------------
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error("❌ Could not read the uploaded CSV file.")
        st.code(str(e))
        return

    # Remove extra spaces
    df.columns = df.columns.str.strip()

    required_columns = [
        "UDI", "Product ID", "Type",
        "Air temperature [K]", "Process temperature [K]",
        "Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]",
        "Machine failure", "TWF", "HDF", "PWF", "OSF", "RNF"
    ]
    missing_columns = [c for c in required_columns if c not in df.columns]

    if missing_columns:
        st.error(
            "❌ The uploaded file is missing required columns: "
            f"{', '.join(missing_columns)}"
        )
        return

    st.success("Dataset Loaded Successfully")

    st.markdown("---")

    # -----------------------------
    # Machine Selection
    # -----------------------------
    machine_id = st.selectbox(
        "Select Machine (UDI)",
        df["UDI"]
    )

    machine = df[df["UDI"] == machine_id].iloc[0]

    st.subheader("🏭 Machine Information")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Machine ID", machine["UDI"])
        st.metric("Product ID", machine["Product ID"])
        st.metric("Machine Type", machine["Type"])
        st.metric("Air Temperature", f'{machine["Air temperature [K]"]:.2f} K')
        st.metric("Process Temperature", f'{machine["Process temperature [K]"]:.2f} K')

    with col2:
        st.metric("Rotational Speed", f'{machine["Rotational speed [rpm]"]:.0f} RPM')
        st.metric("Torque", f'{machine["Torque [Nm]"]:.2f} Nm')
        st.metric("Tool Wear", f'{machine["Tool wear [min]"]:.0f} min')

        status = "Failure" if machine["Machine failure"] == 1 else "Normal"
        st.metric("Machine Status", status)

    st.markdown("---")

    st.subheader("⚙ Failure Indicators")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("TWF", machine["TWF"])
    c2.metric("HDF", machine["HDF"])
    c3.metric("PWF", machine["PWF"])
    c4.metric("OSF", machine["OSF"])
    c5.metric("RNF", machine["RNF"])

    st.markdown("---")

    # -----------------------------
    # Health Status
    # -----------------------------
    if machine["Machine failure"] == 1:
        st.error("🔴 Machine Failure Detected")
        risk = "HIGH"
    else:
        st.success("🟢 Machine Operating Normally")
        risk = "LOW"

    st.markdown("---")

    st.subheader("🤖 AI Maintenance Report")

    if st.button("Generate AI Report", use_container_width=True):

        if not OLLAMA_AVAILABLE:
            st.error("❌ The `ollama` package is not installed. Run `pip install ollama` first.")
            return

        prompt = f"""
You are a Senior Predictive Maintenance Engineer working in an Industry 4.0 smart manufacturing plant.

Your task is to analyze the following machine data and generate a professional maintenance report.

==========================
MACHINE INFORMATION
==========================

Machine ID : {machine["UDI"]}

Product ID : {machine["Product ID"]}

Machine Type : {machine["Type"]}

Air Temperature : {machine["Air temperature [K]"]} K

Process Temperature : {machine["Process temperature [K]"]} K

Rotational Speed : {machine["Rotational speed [rpm]"]} RPM

Torque : {machine["Torque [Nm]"]} Nm

Tool Wear : {machine["Tool wear [min]"]} minutes

Machine Failure : {machine["Machine failure"]}

Heat Dissipation Failure : {machine["HDF"]}

Power Failure : {machine["PWF"]}

Tool Wear Failure : {machine["TWF"]}

Overstrain Failure : {machine["OSF"]}

Random Failure : {machine["RNF"]}

==========================

Generate a detailed maintenance report using the following headings only.

# Executive Summary

# Machine Health Status

Explain the overall condition.

# Failure Risk

State whether the risk is LOW, MEDIUM or HIGH.

# Sensor Analysis

Explain the effect of

- Air Temperature

- Process Temperature

- Rotational Speed

- Torque

- Tool Wear

# Root Cause Analysis

Identify the most probable reason for failure.

# Maintenance Recommendations

Provide at least five detailed recommendations.

# Preventive Maintenance Schedule

Suggest future maintenance intervals.

# Technician Notes

Mention precautions before restarting the machine.

# Final Conclusion

Summarize the machine condition in 3-4 lines.

Use professional industrial language.

Format the report using markdown headings and bullet points.
"""

        report = None

        with st.spinner("🤖 AI is analyzing machine data..."):
            try:
                response = ollama.chat(
                    model="llama3.2",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                report = response["message"]["content"]

            except Exception as e:
                st.error("❌ Unable to connect to Ollama.")
                st.info("Make sure Ollama is installed and running (`ollama serve`), "
                        "and that the `llama3.2` model has been pulled "
                        "(`ollama pull llama3.2`).")
                st.code(str(e))
                return

        if not report:
            st.error("❌ No report was generated. Please try again.")
            return

        st.success("✅ AI Report Generated Successfully")

        st.markdown("---")

        st.markdown(report)

        st.markdown("---")

        # -----------------------------
        # AI Summary Dashboard
        # -----------------------------
        st.subheader("📊 AI Report Summary")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Machine", machine["Product ID"])

        with col2:
            st.metric("Risk Level", risk)

        with col3:
            st.metric("Generated On", datetime.now().strftime("%H:%M:%S"))

        st.markdown("---")

        # -----------------------------
        # Download Report
        # -----------------------------
        report_text = f"""
===========================================
        AI MAINTENANCE REPORT
===========================================

Generated On:
{datetime.now().strftime("%d-%m-%Y %H:%M:%S")}

Machine ID:
{machine["UDI"]}

Product ID:
{machine["Product ID"]}

Machine Type:
{machine["Type"]}

Air Temperature:
{machine["Air temperature [K]"]} K

Process Temperature:
{machine["Process temperature [K]"]} K

Rotational Speed:
{machine["Rotational speed [rpm]"]} RPM

Torque:
{machine["Torque [Nm]"]} Nm

Tool Wear:
{machine["Tool wear [min]"]} minutes

Machine Failure:
{machine["Machine failure"]}

Risk Level:
{risk}

===========================================

AI GENERATED REPORT

===========================================

{report}

===========================================

Generated using

Agentic FacilityOps AI Platform

Integrated Ollama (Llama 3.2)
"""

        st.download_button(
            label="📥 Download AI Maintenance Report",
            data=report_text,
            file_name=f"Maintenance_Report_{machine['UDI']}.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.markdown("---")

        # -----------------------------
        # Report Preview
        # -----------------------------
        with st.expander("📄 Preview Report"):
            st.text(report_text)

        st.success("🎉 Maintenance report generated successfully!")

        st.info(
            """
**Features Used**

- ✅ Integrated Ollama (Llama 3.2)
- ✅ Prompt Engineering
- ✅ AI-generated Maintenance Report
- ✅ Sensor Data Analysis
- ✅ Failure Risk Prediction
- ✅ Root Cause Analysis
- ✅ Maintenance Recommendations
- ✅ Downloadable Report
"""
        )


# ---------------------------------------------
# Standalone run support
# ---------------------------------------------
if __name__ == "__main__":
    st.set_page_config(page_title="AI Maintenance Assistant", page_icon="🤖", layout="wide")
    ai_maintenance_page()
        