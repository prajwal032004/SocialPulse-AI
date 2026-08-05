import re
import unicodedata
from collections import Counter
from typing import List, Dict, Tuple

STOP_WORDS = set([
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "aren't", 
    "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but", "by", 
    "can't", "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't", "doing", "don't", 
    "down", "during", "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't", "have", 
    "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here", "here's", "hers", "herself", "him", 
    "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", 
    "it", "it's", "its", "itself", "let's", "me", "more", "most", "mustn't", "my", "myself", "no", "nor", 
    "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours", "ourselves", "out", 
    "over", "own", "same", "shan't", "she", "she'd", "she'll", "she's", "should", "shouldn't", "so", 
    "some", "such", "than", "that", "that's", "the", "their", "theirs", "them", "themselves", "then", 
    "there", "there's", "these", "they", "they'd", "they'll", "they're", "they've", "this", "those", 
    "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we", "we'd", "we'll", 
    "we're", "we've", "were", "weren't", "what", "what's", "when", "when's", "where", "where's", 
    "which", "while", "who", "who's", "whom", "why", "why's", "with", "won't", "would", "wouldn't", 
    "you", "you'd", "you'll", "you're", "you've", "your", "yours", "yourself", "yourselves", "https", 
    "http", "com", "www", "reddit", "twitter", "post", "like", "just", "get", "one", "new", "also", "would"
])

class TextProcessor:
    @staticmethod
    def clean_text(text: str) -> str:
        """Normalize unicode, strip URLs, mentions, and clean special characters."""
        if not text:
            return ""
        text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('ASCII')
        text = re.sub(r'https?://\S+|www\.\S+', '', text)
        text = re.sub(r'@[A-Za-z0-9_]+', '', text)
        text = re.sub(r'[^a-zA-Z0-9\s#]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    @staticmethod
    def extract_hashtags(text: str) -> List[str]:
        """Extract hashtag tokens from raw text."""
        if not text:
            return []
        return re.findall(r'#(\w+)', text.lower())

    @staticmethod
    def get_ngrams(texts: List[str], n: int = 1, top_k: int = 20) -> List[Tuple[str, int]]:
        """Generate top N-grams (Unigrams / Bigrams) frequency distribution."""
        words_list = []
        for text in texts:
            cleaned = TextProcessor.clean_text(text).lower()
            tokens = [w for w in cleaned.split() if w not in STOP_WORDS and len(w) > 2]
            
            if n == 1:
                words_list.extend(tokens)
            elif n == 2:
                bigrams = [f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens)-1)]
                words_list.extend(bigrams)

        counter = Counter(words_list)
        return counter.most_common(top_k)
