import asyncio
import io
import json
import os
import sys

# Windows asyncio Proactor policy required for Playwright subprocesses
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Ensure local imports work cleanly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrapers.scraper_manager import ScraperManager
from nlp.sentiment_analyzer import SentimentAnalyzer
from nlp.text_processor import TextProcessor
from nlp.metrics import DataScienceMetrics

# Configure Streamlit page
st.set_page_config(
    page_title="SocialPulse AI - Live Scraping & DS Suite",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme aesthetic
st.markdown("""
    <style>
    .main {
        background-color: #0E1117;
    }
    .stMetric {
        background-color: #1E222D;
        border-radius: 10px;
        padding: 15px;
        border: 1px solid #2E3440;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1E222D;
        border-radius: 6px;
        padding: 8px 16px;
        color: #E5E9F0;
    }
    .stTabs [aria-selected="true"] {
        background-color: #4C566A !important;
        color: #88C0D0 !important;
    }
    div[data-testid="stMarkdownContainer"] h1 {
        color: #88C0D0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize Session State
if "raw_df" not in st.session_state:
    st.session_state["raw_df"] = pd.DataFrame()
if "metrics" not in st.session_state:
    st.session_state["metrics"] = {}

# Sidebar Configuration
st.sidebar.image("https://img.icons8.com/isometric-headers/100/radar.png", width=70)
st.sidebar.title("⚡ SocialPulse AI")
st.sidebar.caption("Live Social Media Keyword Analytics Engine")
st.sidebar.markdown("---")

# Keyword Input Section
st.sidebar.subheader("1. Enter 4 to 5 Target Keywords")
default_keywords = "Artificial Intelligence, Crypto, Tesla, Climate Change, Cybersecurity"
keywords_str = st.sidebar.text_area(
    "Keywords (comma separated):",
    value=default_keywords,
    height=100,
    help="Enter 4 to 5 keywords to scrape in real-time."
)
parsed_keywords = [kw.strip() for kw in keywords_str.split(",") if kw.strip()]

st.sidebar.subheader("2. Target Platforms")
select_reddit = st.sidebar.checkbox("Reddit", value=True)
select_twitter = st.sidebar.checkbox("Twitter / X", value=True)

selected_platforms = []
if select_reddit:
    selected_platforms.append("Reddit")
if select_twitter:
    selected_platforms.append("Twitter/X")

st.sidebar.subheader("3. Settings")
limit_per_kw = st.sidebar.slider("Max items per keyword:", min_value=5, max_value=50, value=15, step=5)

scrape_btn = st.sidebar.button("🚀 Launch Live Web Scraper", type="primary", use_container_width=True)

# Function to run scraping & sentiment processing
async def run_pipeline(keywords, platforms, limit):
    manager = ScraperManager()
    records = await manager.scrape_all(keywords, platforms, limit_per_keyword=limit)
    analyzer = SentimentAnalyzer()
    df = analyzer.process_dataset(records)
    return df

if scrape_btn or st.session_state["raw_df"].empty:
    if not selected_platforms:
        st.error("Please select at least one platform (Reddit or Twitter/X).")
    elif len(parsed_keywords) < 1:
        st.error("Please enter at least one keyword.")
    else:
        with st.spinner(f"Scraping live data for {len(parsed_keywords)} keywords across {', '.join(selected_platforms)}..."):
            if sys.platform == 'win32':
                asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            df_result = loop.run_until_complete(run_pipeline(parsed_keywords, selected_platforms, limit_per_kw))
            st.session_state["raw_df"] = df_result
            st.session_state["metrics"] = DataScienceMetrics.compute_metrics(df_result)
        st.toast("Scraping and Data Science pipeline completed successfully!", icon="✅")

# App Header
st.title("⚡ SocialPulse AI — Live Keyword Intelligence Dashboard")
st.markdown("Automated multi-platform live scraper, NLP sentiment engine, and data science analytical suite.")
st.markdown("---")

df = st.session_state["raw_df"]
metrics = st.session_state["metrics"]

if not df.empty and metrics:
    # ------------------ KPI Metrics Bar ------------------
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Data Points Collected", metrics["total_posts"], delta=f"{len(parsed_keywords)} Keywords")
    with col2:
        net_score = metrics["avg_compound"]
        color_symbol = "🟢" if net_score > 0.05 else ("🔴" if net_score < -0.05 else "🟡")
        st.metric("Overall Sentiment Index", f"{net_score} {color_symbol}", delta=f"{metrics['pos_ratio']}% Positive")
    with col3:
        top_kw = metrics["keyword_sentiment"].iloc[0]["keyword"] if not metrics["keyword_sentiment"].empty else "N/A"
        st.metric("Most Positive Keyword", top_kw)
    with col4:
        top_plat = metrics["platform_stats"].iloc[0]["platform"] if not metrics["platform_stats"].empty else "N/A"
        st.metric("Top Data Source", top_plat)

    st.markdown("---")

    # ------------------ Dashboard Tabs ------------------
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Sentiment Overview", 
        "🔍 Keyword Comparison", 
        "🌐 Platform Analytics", 
        "🔤 NLP & Word Analysis", 
        "📁 Raw Data & Export"
    ])

    # Tab 1: Overview
    with tab1:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.subheader("Overall Sentiment Distribution")
            sent_counts = df["sentiment_label"].value_counts().reset_index()
            sent_counts.columns = ["Sentiment", "Count"]
            fig_donut = px.pie(
                sent_counts, 
                names="Sentiment", 
                values="Count", 
                hole=0.45,
                color="Sentiment",
                color_discrete_map={"Positive": "#A3BE8C", "Neutral": "#EBCB8B", "Negative": "#BF616A"}
            )
            fig_donut.update_layout(template="plotly_dark", margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig_donut, use_container_width=True)

        with c2:
            st.subheader("Sentiment Polarity vs. Engagement Score")
            fig_scatter = px.scatter(
                df,
                x="compound",
                y="engagement_score",
                color="sentiment_label",
                size="score",
                hover_data=["keyword", "platform", "author"],
                color_discrete_map={"Positive": "#A3BE8C", "Neutral": "#EBCB8B", "Negative": "#BF616A"},
                labels={"compound": "VADER Compound Polarity", "engagement_score": "Engagement Score"}
            )
            fig_scatter.update_layout(template="plotly_dark", margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig_scatter, use_container_width=True)

    # Tab 2: Keyword Comparison
    with tab2:
        st.subheader("Sentiment Breakdown by Keyword")
        kw_sent_df = df.groupby(["keyword", "sentiment_label"]).size().reset_index(name="count")
        fig_kw_bar = px.bar(
            kw_sent_df,
            x="keyword",
            y="count",
            color="sentiment_label",
            barmode="group",
            color_discrete_map={"Positive": "#A3BE8C", "Neutral": "#EBCB8B", "Negative": "#BF616A"},
            labels={"count": "Number of Posts", "keyword": "Keyword"}
        )
        fig_kw_bar.update_layout(template="plotly_dark", margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_kw_bar, use_container_width=True)

        st.subheader("Keyword Engagement Ranking")
        kw_eng = metrics["keyword_sentiment"]
        fig_eng = px.bar(
            kw_eng,
            x="keyword",
            y="total_engagement",
            color="avg_compound",
            color_continuous_scale="Viridis",
            labels={"total_engagement": "Total Engagement (Upvotes/Likes/Comments)", "keyword": "Keyword", "avg_compound": "Sentiment Index"}
        )
        fig_eng.update_layout(template="plotly_dark", margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_eng, use_container_width=True)

    # Tab 3: Platform Analytics
    with tab3:
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            st.subheader("Post Volume by Platform")
            plat_counts = df["platform"].value_counts().reset_index()
            plat_counts.columns = ["Platform", "Volume"]
            fig_plat_vol = px.bar(
                plat_counts,
                x="Platform",
                y="Volume",
                color="Platform",
                color_discrete_sequence=["#88C0D0", "#81A1C1"]
            )
            fig_plat_vol.update_layout(template="plotly_dark", margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig_plat_vol, use_container_width=True)

        with col_p2:
            st.subheader("Average Sentiment Score by Platform")
            plat_sent = df.groupby("platform")["compound"].mean().reset_index()
            fig_plat_sent = px.bar(
                plat_sent,
                x="platform",
                y="compound",
                color="compound",
                color_continuous_scale="Tealgrn",
                labels={"compound": "Mean Polarity", "platform": "Platform"}
            )
            fig_plat_sent.update_layout(template="plotly_dark", margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig_plat_sent, use_container_width=True)

    # Tab 4: NLP & Word Analysis
    with tab4:
        st.subheader("Top Trending Terms & Frequency (Unigrams & Bigrams)")
        col_n1, col_n2 = st.columns(2)
        
        texts = df["content"].tolist()
        unigrams = TextProcessor.get_ngrams(texts, n=1, top_k=15)
        bigrams = TextProcessor.get_ngrams(texts, n=2, top_k=15)
        
        with col_n1:
            st.markdown("**Top Unigrams (Single Words)**")
            if unigrams:
                df_uni = pd.DataFrame(unigrams, columns=["Word", "Count"])
                fig_uni = px.bar(df_uni, x="Count", y="Word", orientation="h", color="Count", color_continuous_scale="Purples")
                fig_uni.update_layout(template="plotly_dark", yaxis=dict(autorange="reversed"))
                st.plotly_chart(fig_uni, use_container_width=True)

        with col_n2:
            st.markdown("**Top Bigrams (2-Word Phrases)**")
            if bigrams:
                df_bi = pd.DataFrame(bigrams, columns=["Phrase", "Count"])
                fig_bi = px.bar(df_bi, x="Count", y="Phrase", orientation="h", color="Count", color_continuous_scale="Blues")
                fig_bi.update_layout(template="plotly_dark", yaxis=dict(autorange="reversed"))
                st.plotly_chart(fig_bi, use_container_width=True)

    # Tab 5: Raw Data & Export
    with tab5:
        st.subheader("Interactive Data Explorer")
        
        # Filters
        c_f1, c_f2, c_f3 = st.columns(3)
        with c_f1:
            filter_kw = st.multiselect("Filter by Keyword:", options=df["keyword"].unique(), default=df["keyword"].unique())
        with c_f2:
            filter_plat = st.multiselect("Filter by Platform:", options=df["platform"].unique(), default=df["platform"].unique())
        with c_f3:
            filter_sent = st.multiselect("Filter by Sentiment:", options=df["sentiment_label"].unique(), default=df["sentiment_label"].unique())

        filtered_df = df[
            (df["keyword"].isin(filter_kw)) &
            (df["platform"].isin(filter_plat)) &
            (df["sentiment_label"].isin(filter_sent))
        ]

        st.dataframe(
            filtered_df[["platform", "keyword", "sentiment_label", "compound", "author", "content", "score", "comments_count", "created_at", "url"]],
            use_container_width=True,
            height=400
        )

        st.subheader("Export Dataset")
        col_ex1, col_ex2 = st.columns(2)
        with col_ex1:
            csv_data = filtered_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Dataset as CSV",
                data=csv_data,
                file_name="social_pulse_data.csv",
                mime="text/csv",
                use_container_width=True
            )
        with col_ex2:
            json_data = filtered_df.to_json(orient="records", indent=2)
            st.download_button(
                label="📥 Download Dataset as JSON",
                data=json_data,
                file_name="social_pulse_data.json",
                mime="application/json",
                use_container_width=True
            )
else:
    st.info("Click 'Launch Live Web Scraper' in the sidebar to start collecting live data!")
