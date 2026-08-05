import logging
from typing import Dict, Any, List
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from .text_processor import TextProcessor

logger = logging.getLogger("SocialPulse.SentimentAnalyzer")

class SentimentAnalyzer:
    def __init__(self):
        self.vader = SentimentIntensityAnalyzer()

    def analyze_text(self, text: str) -> Dict[str, Any]:
        """Compute VADER scores and classify sentiment."""
        cleaned = TextProcessor.clean_text(text)
        if not cleaned:
            return {
                "sentiment_label": "Neutral",
                "compound": 0.0,
                "pos": 0.0,
                "neu": 1.0,
                "neg": 0.0
            }

        scores = self.vader.polarity_scores(cleaned)
        compound = scores["compound"]

        if compound >= 0.05:
            label = "Positive"
        elif compound <= -0.05:
            label = "Negative"
        else:
            label = "Neutral"

        return {
            "sentiment_label": label,
            "compound": compound,
            "pos": scores["pos"],
            "neu": scores["neu"],
            "neg": scores["neg"]
        }

    def process_dataset(self, records: List[Dict[str, Any]]) -> pd.DataFrame:
        """Process list of scraped post dicts and return annotated DataFrame."""
        if not records:
            return pd.DataFrame()

        annotated = []
        for item in records:
            content = item.get("content") or item.get("text") or item.get("title") or ""
            sent_info = self.analyze_text(content)
            
            merged = {**item, **sent_info}
            annotated.append(merged)

        df = pd.DataFrame(annotated)
        logger.info(f"Sentiment Analysis complete for {len(df)} records.")
        return df
