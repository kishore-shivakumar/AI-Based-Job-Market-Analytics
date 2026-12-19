import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="AI Job Market Analytics",
    page_icon="📊",
    layout="wide"
)

@st.cache_data
def load_data():
    return pd.read_csv("job_market_data.csv")

df = load_data()

st.title("AI-Based Job Market Analytics")
st.write("Explore job market trends and salary insights.")

# Sidebar filters
st.sidebar.header("Filters")

countries = ["All"] + sorted(df["country"].dropna().unique())
country = st.sidebar.selectbox("Country", countries)

work_types = ["All"] + sorted(df["remote"].dropna().unique())
work_type = st.sidebar.selectbox("Work Type", work_types)

filtered_df = df.copy()

if country != "All":
    filtered_df = filtered_df[filtered_df["country"] == country]

if work_type != "All":
    filtered_df = filtered_df[filtered_df["remote"] == work_type]

# KPI cards
col1, col2, col3 = st.columns(3)

col1.metric("Total Jobs", f"{len(filtered_df):,}")
col2.metric("Companies", f"{filtered_df['company'].nunique():,}")

avg_salary = filtered_df["salary_annual_usd"].mean()

col3.metric(
    "Average Salary",
    f"${avg_salary:,.0f}" if pd.notna(avg_salary) else "N/A"
)

st.divider()

# Job categories
st.subheader("Top Job Categories")

categories = filtered_df["category"].replace("", pd.NA).dropna()
top_categories = categories.value_counts().head(10)

fig1 = px.bar(
    x=top_categories.index,
    y=top_categories.values,
    title="Top 10 Job Categories"
)

st.plotly_chart(fig1, use_container_width=True)

# Salary distribution
st.subheader("Salary Distribution")

salary_df = filtered_df.dropna(subset=["salary_annual_usd"])

fig2 = px.histogram(
    salary_df,
    x="salary_annual_usd",
    nbins=30,
    title="Annual Salary Distribution"
)

st.plotly_chart(fig2, use_container_width=True)

# Work type
st.subheader("Remote vs Hybrid vs Onsite")

work_counts = filtered_df["remote"].value_counts()

fig3 = px.pie(
    names=work_counts.index,
    values=work_counts.values,
    hole=0.4
)

st.plotly_chart(fig3, use_container_width=True)

# Job data
st.subheader("Job Posting Details")
st.dataframe(filtered_df.head(100), use_container_width=True)

# Skills Analysis
st.subheader("Top 10 In-Demand Skills")

skills = (
    filtered_df["skills"]
    .dropna()
    .str.split(r"[,;|]")
    .explode()
    .str.strip()
    .str.lower()
)

skills = skills[skills != ""]

top_skills = skills.value_counts().head(10)

fig_skills = px.bar(
    x=top_skills.values,
    y=top_skills.index,
    orientation="h",
    title="Top 10 In-Demand Skills",
    labels={
        "x": "Number of Job Postings",
        "y": "Skills"
    }
)

st.plotly_chart(fig_skills, use_container_width=True)

# Salary by Job Role
st.subheader("Average Salary by Job Role")

role_salary = filtered_df.dropna(
    subset=["salary_annual_usd"]
)

role_salary = role_salary[
    role_salary["role"].notna() &
    (role_salary["role"] != "")
]

avg_role_salary = (
    role_salary.groupby("role")["salary_annual_usd"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
)

fig_role = px.bar(
    x=avg_role_salary.index,
    y=avg_role_salary.values,
    title="Top 10 Job Roles by Average Salary",
    labels={
        "x": "Job Role",
        "y": "Average Annual Salary (USD)"
    }
)

st.plotly_chart(fig_role, use_container_width=True)

# Experience Analysis
st.subheader("Experience vs Average Salary")

experience_df = filtered_df.dropna(
    subset=["experience_years", "salary_annual_usd"]
)

experience_salary = (
    experience_df.groupby("experience_years")
    ["salary_annual_usd"]
    .mean()
    .reset_index()
)

fig_exp = px.bar(
    experience_salary,
    x="experience_years",
    y="salary_annual_usd",
    title="Average Salary by Experience",
    labels={
        "experience_years": "Experience (Years)",
        "salary_annual_usd": "Average Salary (USD)"
    }
)

st.plotly_chart(fig_exp, use_container_width=True)
