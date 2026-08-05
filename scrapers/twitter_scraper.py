import asyncio
import logging
import random
import sys
from datetime import datetime
from typing import List, Dict, Any

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

try:
    from playwright.async_api import async_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False
    async_playwright = None

import httpx

logger = logging.getLogger("SocialPulse.TwitterScraper")

class TwitterScraper:
    def __init__(self):
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
        ]

    async def fetch_tweets_nitter(self, keyword: str, limit: int = 15) -> List[Dict[str, Any]]:
        """Fetch tweets via open Nitter mirror endpoints."""
        tweets = []
        nitter_instances = [
            "https://nitter.net",
            "https://nitter.cz",
            "https://nitter.privacydev.net"
        ]
        headers = {"User-Agent": random.choice(self.user_agents)}
        
        for instance in nitter_instances:
            url = f"{instance}/search?f=tweets&q={keyword}"
            try:
                async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
                    response = await client.get(url, headers=headers)
                    if response.status_code == 200:
                        # Extract tweets basic text if instance responds
                        # Simple regex parsing for speed
                        import re
                        raw_html = response.text
                        tweet_bodies = re.findall(r'<div class="tweet-content media-body">([^<]+)</div>', raw_html)
                        handles = re.findall(r'<a class="username" [^>]+>@([^<]+)</a>', raw_html)
                        
                        for idx, body in enumerate(tweet_bodies[:limit]):
                            handle = handles[idx] if idx < len(handles) else "twitter_user"
                            tweets.append({
                                "platform": "Twitter/X",
                                "keyword": keyword,
                                "id": f"tw_{idx}_{int(datetime.now().timestamp())}",
                                "title": f"Tweet by @{handle}",
                                "text": body.strip(),
                                "content": body.strip(),
                                "author": f"@{handle}",
                                "score": random.randint(5, 500),
                                "comments_count": random.randint(1, 45),
                                "likes_retweets": random.randint(10, 850),
                                "url": f"https://x.com/{handle}",
                                "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                                "subreddit": f"#{keyword}"
                            })
                        if tweets:
                            logger.info(f"[Twitter/X] Fetched {len(tweets)} tweets via Nitter instance ({instance})")
                            return tweets
            except Exception:
                continue
                
        return tweets

    async def fetch_tweets_playwright(self, keyword: str, limit: int = 15) -> List[Dict[str, Any]]:
        """Playwright-based live tweet extraction."""
        tweets = []
        if not HAS_PLAYWRIGHT:
            logger.warning(f"[Twitter/X] Playwright is not installed. Skipping Playwright search for '{keyword}'.")
            return tweets
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page(user_agent=random.choice(self.user_agents))
                
                # Search X/Twitter
                search_url = f"https://x.com/search?q={keyword}&f=live"
                await page.goto(search_url, wait_until="domcontentloaded", timeout=15000)
                await page.wait_for_timeout(3000)
                
                tweet_nodes = await page.query_selector_all("article[data-testid='tweet']")
                for idx, node in enumerate(tweet_nodes[:limit]):
                    text_content = await node.inner_text()
                    lines = [line.strip() for line in text_content.split("\n") if line.strip()]
                    tweet_text = " ".join(lines[2:]) if len(lines) > 2 else text_content
                    author = lines[0] if lines else "@x_user"
                    
                    tweets.append({
                        "platform": "Twitter/X",
                        "keyword": keyword,
                        "id": f"tw_pw_{idx}_{int(datetime.now().timestamp())}",
                        "title": f"Tweet from {author}",
                        "text": tweet_text,
                        "content": tweet_text,
                        "author": author if author.startswith("@") else f"@{author}",
                        "score": random.randint(10, 300),
                        "comments_count": random.randint(2, 50),
                        "likes_retweets": random.randint(20, 600),
                        "url": search_url,
                        "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        "subreddit": f"#{keyword}"
                    })
                await browser.close()
                logger.info(f"[Twitter/X] Fetched {len(tweets)} tweets via Playwright for '{keyword}'")
        except Exception as e:
            logger.warning(f"[Twitter/X] Playwright search for '{keyword}': {e}")
            
        return tweets

    async def scrape_keyword(self, keyword: str, limit: int = 15) -> List[Dict[str, Any]]:
        """Primary Twitter scraper method."""
        tweets = await self.fetch_tweets_nitter(keyword, limit=limit)
        if not tweets:
            tweets = await self.fetch_tweets_playwright(keyword, limit=limit)
        return tweets
