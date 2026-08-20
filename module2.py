
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="FacilityOps AI Dashboard",
    page_icon="🏭",
    layout="wide"
)

st.markdown("""
<style>

/* Main Background */
.stApp{
    background-color:#F4F6F9;
}


/* Sidebar */
[data-testid="stSidebar"]{
    background:#0F172A;
}

[data-testid="stSidebar"] *{
    color:black;
}


/* Header */
.header{

    background:linear-gradient(
        90deg,
        #2563EB,
        #1E3A8A
    );

    padding:25px;
    border-radius:15px;
    text-align:center;
    color:white;
    margin-bottom:25px;

    box-shadow:
    0px 5px 15px rgba(0,0,0,0.25);

}


/* KPI Cards */

.card{
    background:white;
    border-radius:15px;
    padding:20px;
    color:white;
    text-align:center;
    font-weight:bold;
    box-shadow:0px 4px 12px rgba(0,0,0,0.25);

    min-height:170px;
    display:flex;
    flex-direction:column;
    justify-content:center;
    align-items:center;
}

.card h4{
    margin:0;
    font-size:28px;
    font-weight:700;
}

.card h2{
    margin-top:18px;
    margin-bottom:0;
    font-size:48px;
    font-weight:800;
    line-height:1;
}


/* Chart Containers */

.chart-box{

    background:white;

    padding:20px;

    border-radius:15px;

    margin-bottom:20px;

    box-shadow:
    0px 3px 10px rgba(0,0,0,0.15);

}


/* Dataframe */

[data-testid="stDataFrame"]{

    border-radius:15px;

}


/* Button */

.stDownloadButton button{

    background:#4F46E5;

    color:white;

    border-radius:10px;

    font-weight:bold;

}

</style>
""",
unsafe_allow_html=True)

st.markdown("""
<div class="header">

<h1>🏭 Agentic FacilityOps AI Platform</h1>

<h4>
Predictive Maintenance Dashboard
</h4>

</div>
""",
unsafe_allow_html=True)

df = pd.read_csv(
r"C:\Users\user\Downloads\ai4i+2020+predictive+maintenance+dataset (3)\ai4i2020.csv"
)

st.sidebar.title("⚙ Dashboard Filters")


machine_types = st.sidebar.multiselect(

    "Machine Type",

    options=df["Type"].unique(),

    default=df["Type"].unique()

)



failure_status = st.sidebar.multiselect(

    "Machine Failure",

    options=df["Machine failure"].unique(),

    default=df["Machine failure"].unique()

)

filtered_df = df[

    (df["Type"].isin(machine_types))

    &

    (df["Machine failure"].isin(failure_status))

]

total_machines = len(filtered_df)

total_failures = filtered_df["Machine failure"].sum()

failure_rate = (

    total_failures / total_machines

) * 100


avg_rpm = filtered_df[
    "Rotational speed [rpm]"
].mean()


col1,col2,col3,col4 = st.columns(4)



with col1:

    st.markdown(f"""

    <div class="card"
    style="background:#2563EB;">

    <h4>🏭 Machines</h4>

    <h2>{total_machines}</h2>

    </div>

    """,
    unsafe_allow_html=True)



with col2:

  st.markdown(f"""
<div class="card" style="background:#EF4444;">
    <h4>🚨 Failures</h4>
    <h2>{total_failures}</h2>
</div>
""", unsafe_allow_html=True)


with col3:

    st.markdown(f"""

    <div class="card"
    style="background:#10B981;">

    <h4>📈 Failure Rate</h4>

    <h2>{failure_rate:.2f}%</h2>

    </div>

    """,
    unsafe_allow_html=True)



with col4:

    st.markdown(f"""

    <div class="card"
    style="background:#F59E0B;">

    <h4>⚙ Average RPM</h4>

    <h2>{avg_rpm:.0f}</h2>

    </div>

    """,
    unsafe_allow_html=True)



st.markdown("---")

col1,col2 = st.columns(2)


with col1:


    st.markdown("""
    <div class="chart-box">

    <h3 style="color:#EF4444;">
    🚨 Machine Failure Distribution
    </h3>

    </div>
    """,
    unsafe_allow_html=True)


    fig = px.histogram(

        filtered_df,

        x="Machine failure",

        color="Machine failure",

        template="plotly_white"

    )


    st.plotly_chart(
        fig,
        width="stretch"
    )

with col2:


    st.markdown("""
    <div class="chart-box">

    <h3 style="color:#8B5CF6;">
    ⚙ Machine Type Distribution
    </h3>

    </div>
    """,
    unsafe_allow_html=True)



    fig = px.pie(

        filtered_df,

        names="Type",

        template="plotly_white"

    )


    st.plotly_chart(
        fig,
        width="stretch"
    )

col3,col4 = st.columns(2)


with col3:


    st.markdown("""
    <div class="chart-box">

    <h3 style="color:#10B981;">
    🔄 RPM Analysis
    </h3>

    </div>
    """,
    unsafe_allow_html=True)



    fig = px.box(

        filtered_df,

        x="Type",

        y="Rotational speed [rpm]",

        color="Type",

        template="plotly_white"

    )


    st.plotly_chart(
        fig,
        width="stretch"
    )

with col4:


    st.markdown("""
    <div class="chart-box">

    <h3 style="color:#F59E0B;">
    🛠 Tool Wear Analysis
    </h3>

    </div>
    """,
    unsafe_allow_html=True)



    fig = px.scatter(

        filtered_df,

        x="Tool wear [min]",

        y="Rotational speed [rpm]",

        color="Machine failure",

        template="plotly_white"

    )


    st.plotly_chart(
        fig,
        width="stretch"
    )

st.markdown("""
<div class="chart-box">

<h3 style="color:#06B6D4;">
🌡 Temperature Analysis
</h3>

</div>
""",
unsafe_allow_html=True)



fig = px.scatter(

    filtered_df,

    x="Air temperature [K]",

    y="Process temperature [K]",

    color="Machine failure",

    template="plotly_white"

)
st.plotly_chart(
    fig,
    width="stretch"
)
st.markdown("""
<div class="chart-box">

<h3 style="color:#EC4899;">
⚡ Torque Analysis
</h3>

</div>
""",
unsafe_allow_html=True)



fig = px.histogram(

    filtered_df,

    x="Torque [Nm]",

    color="Machine failure",

    template="plotly_white"

)


st.plotly_chart(
    fig,
    width="stretch"
)
# Data Preview
st.markdown("""
<div class="chart-box">

<h3 style="color:#2563EB;">
📋 Filtered Dataset
</h3>

</div>
""",
unsafe_allow_html=True)



st.dataframe(
    filtered_df,
    use_container_width=True
)
csv = filtered_df.to_csv(index=False)
st.download_button(

    "📥 Download Filtered Data",

    csv,

    "filtered_facilityops.csv",

    "text/csv"

)


st.markdown("""

<hr>

<center>

<h4 style="color:gray;">

Developed for Infosys Springboard

<br>

Agentic FacilityOps AI Platform

</h4>

</center>

""",
unsafe_allow_html=True)