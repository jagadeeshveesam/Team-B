import streamlit as st
import pandas as pd
import plotly.graph_objects as go


# -----------------------------
# Load Dataset
# -----------------------------

@st.cache_data
def load_data():
    try:
        data = pd.read_csv("ai4i2020.csv")
    except FileNotFoundError:
        st.error(
            "❌ Could not find 'ai4i2020.csv'. Make sure it's in the same "
            "folder as this script (or update the path in load_data())."
        )
        st.stop()
    data.columns = data.columns.str.strip()
    # Force Product ID (and Type) to string so .str accessors never fail,
    # even if pandas infers the column as numeric.
    data["Product ID"] = data["Product ID"].astype(str).str.strip()
    data["Type"] = data["Type"].astype(str).str.strip()
    return data


df = load_data()


# -----------------------------
# Helpers
# -----------------------------

def get_machine(product_id: str):
    """Return the machine row for a given Product ID, or None if not found."""
    if not product_id:
        return None
    match = df[df["Product ID"].str.upper() == product_id.strip().upper()]
    if match.empty:
        return None
    return match.iloc[0]


def compute_health_score(machine) -> int:
    score = 100
    if machine["Rotational speed [rpm]"] > 1700:
        score -= 20
    if machine["Torque [Nm]"] > 50:
        score -= 20
    if machine["Tool wear [min]"] > 150:
        score -= 20
    if machine["Machine failure"] == 1:
        score -= 40
    return max(score, 0)


def gauge_chart(value, title, value_range, color="darkblue"):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            title={"text": title},
            gauge={
                "axis": {"range": value_range},
                "bar": {"color": color},
            },
        )
    )
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=280)
    return fig


def analyse_machine(machine, score: int):
    """
    Runs a rule-based diagnostic sweep over the machine's sensors and
    returns a list of (severity, message) tuples plus an overall verdict.
    Severity is one of: "critical", "warning", "info".
    """
    rpm = machine["Rotational speed [rpm]"]
    torque = machine["Torque [Nm]"]
    wear = machine["Tool wear [min]"]
    air_temp = machine["Air temperature [K]"]
    process_temp = machine["Process temperature [K]"]
    failed = machine["Machine failure"] == 1

    findings = []

    # Critical: an actual failure flag is set
    if failed:
        active_modes = [c for c in ["TWF", "HDF", "PWF", "OSF", "RNF"] if machine[c] == 1]
        modes_text = ", ".join(active_modes) if active_modes else "unspecified cause"
        findings.append((
            "critical",
            f"🚨 Failure recorded on this unit — flagged mode(s): {modes_text}. "
            f"Take it offline for inspection before further use."
        ))

    # Tool wear
    if wear > 200:
        findings.append((
            "critical",
            f"🛠️ Tool wear is at {wear} min — well past the safe threshold. "
            f"Replace the cutting tool immediately to avoid quality defects."
        ))
    elif wear > 150:
        findings.append((
            "warning",
            f"🛠️ Tool wear is at {wear} min — approaching end of tool life. "
            f"Schedule a replacement soon."
        ))

    # RPM
    if rpm > 2200:
        findings.append((
            "critical",
            f"⚙️ Rotational speed is {rpm} rpm — unusually high. "
            f"Check for spindle imbalance or bearing wear."
        ))
    elif rpm > 1700:
        findings.append((
            "warning",
            f"⚙️ Rotational speed is {rpm} rpm — above typical range. "
            f"Inspect spindle and bearings at the next maintenance window."
        ))

    # Torque
    if torque > 65:
        findings.append((
            "critical",
            f"🔩 Torque is {torque} Nm — high load detected, risk of motor strain."
        ))
    elif torque > 50:
        findings.append((
            "warning",
            f"🔩 Torque is {torque} Nm — above normal. Check motor load and feed rate."
        ))

    # Temperature differential (process should run a few degrees above air temp)
    temp_diff = process_temp - air_temp
    if temp_diff < 5:
        findings.append((
            "warning",
            f"🌡️ Process-to-air temperature gap is only {temp_diff:.1f} K — "
            f"cooling system may not be engaging correctly."
        ))
    elif temp_diff > 15:
        findings.append((
            "warning",
            f"🌡️ Process-to-air temperature gap is {temp_diff:.1f} K — "
            f"higher than expected, watch for overheating."
        ))

    if not findings:
        findings.append(("info", "✅ All sensor readings are within normal operating range."))

    # Overall verdict
    if any(sev == "critical" for sev, _ in findings):
        verdict = "critical"
    elif any(sev == "warning" for sev, _ in findings):
        verdict = "warning"
    else:
        verdict = "healthy"

    return findings, verdict


# -----------------------------
# Machine Explorer Page
# -----------------------------

def machine_explorer_page():

    st.title("🔍 Machine Explorer")

    st.write(
        "Search any machine using its Product ID to view sensor details, "
        "failure analysis and maintenance recommendations."
    )

    st.divider()

    # -----------------------------
    # Machine Search
    # -----------------------------

    product_ids = sorted(df["Product ID"].unique())

    col_input, col_hint = st.columns([2, 3])

    with col_input:
        product_id = st.text_input(
            "Enter Product ID",
            placeholder="e.g. M14860",
        ).strip()

    with col_hint:
        with st.expander("Not sure of the ID? Pick one"):
            picked = st.selectbox("Available Product IDs", [""] + product_ids)
            if picked:
                product_id = picked

    search = st.button("🔍 Search")

    if not search:
        st.info("Enter or pick a Product ID and click Search.")
        return

    if not product_id:
        st.error("⚠️ Please enter a Product ID before searching.")
        return

    machine = get_machine(product_id)

    if machine is None:
        st.error(
            f"❌ No machine found with Product ID *'{product_id}'*. "
            f"Please check the ID and try again."
        )
        with st.expander("See a few valid Product IDs"):
            st.write(", ".join(product_ids[:15]) + " ...")
        return

    st.success(f"✅ Machine '{product_id}' found successfully")

    st.divider()

    # -----------------------------
    # Machine Information
    # -----------------------------

    st.subheader("📋 Machine Information")

    col1, col2 = st.columns(2)

    with col1:
        st.write("### Basic Details")
        st.write(f"*Product ID:* {machine['Product ID']}")
        st.write(f"*Machine Type:* {machine['Type']}")
        st.write(f"*Air Temperature:* {machine['Air temperature [K]']} K")
        st.write(f"*Process Temperature:* {machine['Process temperature [K]']} K")

    with col2:
        st.write("### Operating Details")
        st.write(f"*RPM:* {machine['Rotational speed [rpm]']}")
        st.write(f"*Torque:* {machine['Torque [Nm]']} Nm")
        st.write(f"*Tool Wear:* {machine['Tool wear [min]']} min")

        if machine["Machine failure"] == 1:
            st.error("🔴 MACHINE FAILED")
        else:
            st.success("🟢 MACHINE HEALTHY")

    st.divider()

    # -----------------------------
    # Live Sensor Cards
    # -----------------------------

    st.subheader("📊 Live Sensor Values")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("⚙️ RPM", int(machine["Rotational speed [rpm]"]))
    c2.metric("🔩 Torque", f"{machine['Torque [Nm]']} Nm")
    c3.metric("🛠️ Tool Wear", f"{machine['Tool wear [min]']} min")
    c4.metric("🌡️ Temperature", f"{machine['Air temperature [K]']} K")

    st.divider()

    # -----------------------------
    # Gauge Charts
    # -----------------------------

    st.subheader("📈 Live Sensor Visualization")

    rpm = machine["Rotational speed [rpm]"]
    torque = machine["Torque [Nm]"]

    g1, g2 = st.columns(2)

    with g1:
        st.plotly_chart(gauge_chart(rpm, "RPM", [0, 3000]), use_container_width=True)

    with g2:
        st.plotly_chart(gauge_chart(torque, "Torque", [0, 80]), use_container_width=True)

    st.divider()

    # -----------------------------
    # Sensor Comparison
    # -----------------------------

    st.subheader("📊 Sensor Comparison")

    sensor_data = pd.DataFrame({
        "Sensor": ["Air Temp", "Process Temp", "RPM", "Torque", "Tool Wear"],
        "Value": [
            machine["Air temperature [K]"],
            machine["Process temperature [K]"],
            machine["Rotational speed [rpm]"],
            machine["Torque [Nm]"],
            machine["Tool wear [min]"],
        ],
    })

    st.bar_chart(sensor_data.set_index("Sensor"))

    st.divider()

    # -----------------------------
    # Failure Analysis
    # -----------------------------

    st.subheader("⚠️ Failure Analysis")

    failure_cols = ["TWF", "HDF", "PWF", "OSF", "RNF"]
    failure_df = pd.DataFrame({
        "Failure Type": failure_cols,
        "Detected": [machine[x] for x in failure_cols],
    })

    st.dataframe(failure_df, use_container_width=True)

    st.divider()

    # -----------------------------
    # Health Score
    # -----------------------------

    st.subheader("🩺 Machine Health")

    score = compute_health_score(machine)

    st.plotly_chart(gauge_chart(score, "Health Score %", [0, 100]), use_container_width=True)
    st.progress(score / 100)

    st.divider()

    # -----------------------------
    # AI Maintenance Assistant
    # -----------------------------

    st.subheader("🤖 AI Maintenance Assistant")

    findings, verdict = analyse_machine(machine, score)

    verdict_display = {
        "critical": ("🔴 Critical — action needed now", "error"),
        "warning": ("🟠 Attention needed soon", "warning"),
        "healthy": ("🟢 Operating normally", "success"),
    }
    verdict_text, verdict_style = verdict_display[verdict]

    getattr(st, verdict_style)(f"*Overall Assessment:* {verdict_text}")

    with st.expander("🔍 Analyse Machine — full diagnostic breakdown", expanded=True):
        for severity, message in findings:
            if severity == "critical":
                st.error(message)
            elif severity == "warning":
                st.warning(message)
            else:
                st.info(message)

    st.divider()

    # -----------------------------
    # Machine Report
    # -----------------------------

    st.subheader("📋 Machine Summary")

    summary = pd.DataFrame({
        "Parameter": ["Product ID", "Type", "Health Score", "Overall Status", "RPM", "Torque", "Tool Wear"],
        "Value": [
            machine["Product ID"],
            machine["Type"],
            f"{score}%",
            verdict_text,
            rpm,
            torque,
            machine["Tool wear [min]"],
        ],
    })

    st.dataframe(summary, use_container_width=True)

    csv = summary.to_csv(index=False)

    st.download_button(
        "📥 Download Report",
        csv,
        file_name=f"{product_id}_report.csv",
        mime="text/csv",
    )

