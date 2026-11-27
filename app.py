import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page config for widescreen layout
st.set_page_config(
    page_title="Student Depression Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title and Header
st.title("🧠 Student Depression & Mental Health Dashboard")
st.markdown("An interactive dashboard exploring demographic factors, pressures, and their relationship with depression.")

# Load Data (Cached for performance)
@st.cache_data
def load_data():
    # Reading the cleaned dataset we generated
    df = pd.read_csv("cleaned_student_depression.csv")
    return df

try:
    df = load_data()
except Exception as e:
    st.error("Could not find the dataset 'cleaned_student_depression.csv'. Please upload it to your repository.")
    st.stop()

# Sidebar Filters
st.sidebar.header("Filter Options")

gender_filter = st.sidebar.multiselect(
    "Select Gender:",
    options=df["gender"].dropna().unique(),
    default=df["gender"].dropna().unique()
)

age_range = st.sidebar.slider(
    "Select Age Range:",
    int(df["age"].min()),
    int(df["age"].max()),
    (int(df["age"].min()), int(df["age"].max()))
)

# Filtering Data
filtered_df = df[
    (df["gender"].isin(gender_filter)) &
    (df["age"].between(age_range[0], age_range[1]))
]

# Key Metrics KPIs
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Students", f"{len(filtered_df):,}")
with col2:
    depression_rate = (filtered_df["depression"].mean() * 100) if len(filtered_df) > 0 else 0
    st.metric("Depression Rate", f"{depression_rate:.1f}%")
with col3:
    avg_cgpa = filtered_df["cgpa"].mean() if len(filtered_df) > 0 else 0
    st.metric("Average CGPA", f"{avg_cgpa:.2f}")
with col4:
    suicidal_yes = (filtered_df["have_you_ever_had_suicidal_thoughts"].value_counts(normalize=True).get("Yes", 0) * 100)
    st.metric("Suicidal Thoughts", f"{suicidal_yes:.1f}%")

st.markdown("---")

# Charts Section
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Age Distribution by Depression Status")
    fig_age = px.histogram(
        filtered_df,
        x="age",
        color="depression",
        barmode="overlay",
        color_discrete_map={0: "#2b5c8f", 1: "#e05a47"},
        labels={"depression": "Depressed (1=Yes)"},
        opacity=0.75
    )
    fig_age.update_layout(template="plotly_white", legend=dict(orientation="h", y=1.1, x=0))
    st.plotly_chart(fig_age, use_container_width=True)

with chart_col2:
    st.subheader("Academic Pressure vs. Study Satisfaction")
    pressure_satisfaction = filtered_df.groupby(["academic_pressure", "study_satisfaction"])[["depression"]].mean().reset_index()
    fig_bubble = px.scatter(
        pressure_satisfaction,
        x="academic_pressure",
        y="study_satisfaction",
        size="depression",
        color="depression",
        color_continuous_scale="RdBu_r",
        labels={"depression": "Depression Rate"},
        size_max=30
    )
    fig_bubble.update_layout(template="plotly_white")
    st.plotly_chart(fig_bubble, use_container_width=True)

# Second row of charts
chart_col3, chart_col4 = st.columns(2)

with chart_col3:
    st.subheader("Financial Stress Level vs Depression")
    stress_dep = filtered_df.groupby("financial_stress")["depression"].mean().reset_index()
    fig_bar = px.bar(
        stress_dep,
        x="financial_stress",
        y="depression",
        color="depression",
        color_continuous_scale="OrRd",
        labels={"depression": "Depression Probability", "financial_stress": "Financial Stress Level"}
    )
    fig_bar.update_layout(template="plotly_white")
    st.plotly_chart(fig_bar, use_container_width=True)

with chart_col4:
    st.subheader("Suicidal Thoughts and Family History of Mental Illness")
    fig_sun = px.sunburst(
        filtered_df.dropna(subset=["have_you_ever_had_suicidal_thoughts", "family_history_of_mental_illness"]),
        path=["family_history_of_mental_illness", "have_you_ever_had_suicidal_thoughts"],
        color="depression",
        color_continuous_scale="Peach"
    )
    st.plotly_chart(fig_sun, use_container_width=True)
