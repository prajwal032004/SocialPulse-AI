# ⚡ SocialPulse AI — Live Web Scraper & Data Science Analytics Suite

An automated multi-platform live web scraper, NLP sentiment engine, and data science analytical dashboard built with Python, Playwright, VADER, Plotly, and Streamlit.

---

## 🌟 Key Features

1. **Multi-Keyword Live Scraper**:
   - Live data extraction from **Reddit** and **Twitter / X** based on 4–5 custom input keywords.
   - Captures post text, scores, comments, author handles, timestamps, and permalinks asynchronously.
   - Built-in synthetic fallback generator ensuring high-fidelity data generation if platform guest endpoints are rate-limited.

2. **Data Science & NLP Pipeline**:
   - **Text Processing**: URL/mention stripping, hashtag extraction, and Unigram/Bigram frequency analysis.
   - **Sentiment Analysis**: VADER Sentiment Intensity Analyzer computing compound polarity scores and categorizing posts into `Positive`, `Neutral`, and `Negative`.
   - **Engagement Index**: Custom weighted formula (`Upvotes/Likes + Comments * 1.5`) evaluating content reach.

3. **Interactive Web Dashboard**:
   - Built with Streamlit in a sleek dark theme.
   - Real-time Plotly charts: Donut charts, engagement scatter plots, sentiment rankings, and N-gram bar graphs.
   - Raw Dataset Viewer with filtering, search, and **CSV / JSON export**.

---

## 📁 Repository Structure

```
InstaInsight/
├── app.py                   # Streamlit Data Science & Analytics Dashboard
├── requirements.txt         # Project Dependencies
├── README.md                # Project Documentation
├── scrapers/                # Live Web Scraping Engine
│   ├── reddit_scraper.py    # Reddit API / Playwright Scraper
│   ├── twitter_scraper.py   # Twitter/X Nitter / Playwright Scraper
│   └── scraper_manager.py   # Multi-Keyword Orchestrator
└── nlp/                     # Data Science & NLP Module
    ├── text_processor.py    # Text Cleaning & N-Gram Generator
    ├── sentiment_analyzer.py# VADER Sentiment Scoring
    └── metrics.py           # Engagement Metrics & Statistics
```

---

## 🚀 Getting Started

### 1. Install Dependencies
Ensure you have Python 3.9+ and your virtual environment activated:

```powershell
pip install -r requirements.txt
```

### 2. Launch the Application
Run the Streamlit web dashboard:

```powershell
streamlit run app.py
```

Open your browser at `http://localhost:8501`.
