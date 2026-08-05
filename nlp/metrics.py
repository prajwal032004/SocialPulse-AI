import pandas as pd
import numpy as np
from typing import Dict, Any

class DataScienceMetrics:
    @staticmethod
    def compute_metrics(df: pd.DataFrame) -> Dict[str, Any]:
        """Compute key data science aggregates and engagement metrics."""
        if df.empty:
            return {}

        # Ensure engagement metrics
        df["score"] = pd.to_numeric(df.get("score", 0), errors="coerce").fillna(0)
        df["comments_count"] = pd.to_numeric(df.get("comments_count", 0), errors="coerce").fillna(0)
        
        # Engagement Index formula
        df["engagement_score"] = (df["score"] * 1.0) + (df["comments_count"] * 1.5)

        total_posts = len(df)
        avg_compound = df["compound"].mean()
        
        sent_counts = df["sentiment_label"].value_counts().to_dict()
        pos_ratio = (sent_counts.get("Positive", 0) / total_posts) * 100 if total_posts > 0 else 0
        neg_ratio = (sent_counts.get("Negative", 0) / total_posts) * 100 if total_posts > 0 else 0
        neu_ratio = (sent_counts.get("Neutral", 0) / total_posts) * 100 if total_posts > 0 else 0

        # Platform breakdown
        platform_stats = df.groupby("platform").agg(
            total_volume=("id", "count"),
            avg_sentiment=("compound", "mean"),
            avg_engagement=("engagement_score", "mean")
        ).reset_index()

        # Keyword breakdown
        keyword_stats = df.groupby(["keyword", "sentiment_label"]).size().unstack(fill_value=0).reset_index()

        # Keyword sentiment ranking
        keyword_sentiment = df.groupby("keyword").agg(
            avg_compound=("compound", "mean"),
            total_engagement=("engagement_score", "sum"),
            post_count=("id", "count")
        ).reset_index().sort_values(by="avg_compound", ascending=False)

        return {
            "total_posts": total_posts,
            "avg_compound": round(avg_compound, 3),
            "pos_ratio": round(pos_ratio, 1),
            "neg_ratio": round(neg_ratio, 1),
            "neu_ratio": round(neu_ratio, 1),
            "sent_counts": sent_counts,
            "platform_stats": platform_stats,
            "keyword_stats": keyword_stats,
            "keyword_sentiment": keyword_sentiment
        }
