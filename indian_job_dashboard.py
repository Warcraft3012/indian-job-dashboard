import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')


st.set_page_config(
    page_title="Indian Job Market Analytics Dashboard",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        background: linear-gradient(45deg, #FF6B35, #F7931E, #138808);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .sub-header {
        font-size: 1.3rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #138808 0%, #FF6B35 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 1rem;
    }
    .insight-box {
        background: #f0f8ff;
        border-left: 4px solid #138808;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)


st.markdown('<h1 class="main-header">Indian Job Market Analytics Dashboard</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header"style=" color: white;">Analysis of 10,000+ Indian job postings (2019-2024)</p>', unsafe_allow_html=True)


st.markdown("### Project Overview")
st.markdown("""
- **Data Scope**: 10,000+ job postings across 18 major Indian firms  
- **Time Frame**: 2019–2024 job market trends  
- **Geography**: 12 key cities plus remote roles  
- **Roles Analyzed**: Top 10 in-demand tech and analyst positions  
- **Key Analyses**: Trends, Salaries, Companies, Geography, Skills  
""")

@st.cache_data
def load_data():
    df = pd.read_csv('indian_job_market_dataset.csv')
    df['posted_date'] = pd.to_datetime(df['posted_date'])
    return df

df = load_data()


st.sidebar.header("🎛️ Filters")
years = sorted(df['year'].unique())
year_range = st.sidebar.select_slider("Year Range", options=years, value=(min(years), max(years)))

job_titles = st.sidebar.multiselect("Job Titles", options=sorted(df['job_title'].unique()), default=[])
companies = st.sidebar.multiselect("Companies", options=sorted(df['company'].unique()), default=[])
cities = st.sidebar.multiselect("Cities", options=sorted(df['city'].unique()), default=[])
exp_levels = st.sidebar.multiselect("Experience Level", options=sorted(df['experience_level'].unique()), default=[])
salary_min, salary_max = st.sidebar.slider("Salary Range (LPA)", float(df['salary_lpa'].min()), float(df['salary_lpa'].max()), (float(df['salary_lpa'].min()), float(df['salary_lpa'].max())), step=0.5)
remote_filter = st.sidebar.selectbox("Work Arrangement", ['All', 'Remote Only', 'On-site Only'])


filtered = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]
if job_titles:
    filtered = filtered[filtered['job_title'].isin(job_titles)]
if companies:
    filtered = filtered[filtered['company'].isin(companies)]
if cities:
    filtered = filtered[filtered['city'].isin(cities)]
if exp_levels:
    filtered = filtered[filtered['experience_level'].isin(exp_levels)]
filtered = filtered[(filtered['salary_lpa'] >= salary_min) & (filtered['salary_lpa'] <= salary_max)]
if remote_filter == 'Remote Only':
    filtered = filtered[filtered['remote_friendly']]
elif remote_filter == 'On-site Only':
    filtered = filtered[~filtered['remote_friendly']]

if filtered.empty:
    st.error("No data matches your selection.")
    st.stop()


st.header("📊 Market Overview")
c1, c2, c3, c4, c5 = st.columns(5)
c1.markdown(f"""<div class="metric-card"><h3>Total Jobs</h3><h2>{len(filtered):,}</h2></div>""", unsafe_allow_html=True)
c2.markdown(f"""<div class="metric-card"><h3>Avg Salary</h3><h2>₹{filtered['salary_lpa'].mean():.1f} LPA</h2></div>""", unsafe_allow_html=True)
c3.markdown(f"""<div class="metric-card"><h3>Remote Jobs</h3><h2>{filtered['remote_friendly'].mean()*100:.1f}%</h2></div>""", unsafe_allow_html=True)
c4.markdown(f"""<div class="metric-card"><h3>Avg Applicants</h3><h2>{filtered['applicants'].mean():.0f}</h2></div>""", unsafe_allow_html=True)
top_city = filtered['city'].mode().iloc[0]
c5.markdown(f"""<div class="metric-card"><h3>Top Hub</h3><h2>{top_city}</h2></div>""", unsafe_allow_html=True)


if st.sidebar.checkbox("Show Sample Data"):
    st.subheader("📋 Sample Dataset Preview")
    st.dataframe(df.head(10))

st.markdown("---")


tabs = st.tabs(["📈 Trends", "💰 Salary", "🏢 Companies", "🌍 Geography", "🎯 Skills","🏭 Industry"])

with tabs[0]:
    st.subheader("Monthly Job Postings")
    mt = filtered.groupby(filtered['posted_date'].dt.to_period('M')).size().reset_index(name='count')
    mt['date'] = mt['posted_date'].dt.to_timestamp()
    fig = px.line(mt, x='date', y='count', title="Monthly Trend", color_discrete_sequence=['#138808'])
    st.plotly_chart(fig, use_container_width=True)

with tabs[1]:
    st.subheader("Salary Distribution by Experience")
    fig = px.box(filtered, x='experience_level', y='salary_lpa', title="Salary by Experience", color='experience_level')
    st.plotly_chart(fig, use_container_width=True)

with tabs[2]:
    st.subheader("Top Hiring Companies")
    cc = filtered['company'].value_counts().head(10)
    fig = px.bar(x=cc.values, y=cc.index, orientation='h', title="Companies", color_discrete_sequence=['#FF6B35'])
    st.plotly_chart(fig, use_container_width=True)

with tabs[3]:
    st.subheader("Jobs by City")
    cj = filtered['city'].value_counts().head(10)
    fig = px.bar(x=cj.values, y=cj.index, orientation='h', title="City Distribution")
    st.plotly_chart(fig, use_container_width=True)

with tabs[4]:
    st.subheader("Top 10 Skills")
    from collections import Counter
    skills = sum(filtered['skills_required'].dropna().str.split(',').tolist(), [])
    sc = Counter([s.strip() for s in skills]).most_common(10)
    sk, sv = zip(*sc)
    fig = px.bar(x=sv, y=sk, orientation='h', title="Skills Demand")
    st.plotly_chart(fig, use_container_width=True)

with tabs[5]:
    st.subheader("Industry Distribution")
    industry_counts = filtered['industry'].value_counts()
    fig_ind = px.pie(values=industry_counts.values, names=industry_counts.index,
                     title="Jobs by Industry",
                     color_discrete_sequence=px.colors.qualitative.Set3)
    st.plotly_chart(fig_ind, use_container_width=True)


