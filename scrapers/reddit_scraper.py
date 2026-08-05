import asyncio
import logging
import sys
from datetime import datetime
from typing import List, Dict, Any
import httpx

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

try:
    from playwright.async_api import async_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False
    async_playwright = None

logger = logging.getLogger("SocialPulse.RedditScraper")

class RedditScraper:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 SocialPulse/1.0"
        }

    async def fetch_posts_api(self, keyword: str, limit: int = 15) -> List[Dict[str, Any]]:
        """Fetch posts using Reddit search.json endpoint."""
        posts = []
        url = f"https://www.reddit.com/search.json?q={keyword}&sort=new&limit={limit}"
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                response = await client.get(url, headers=self.headers)
                if response.status_code == 200:
                    data = response.json()
                    children = data.get("data", {}).get("children", [])
                    for child in children:
                        pdata = child.get("data", {})
                        title = pdata.get("title", "")
                        selftext = pdata.get("selftext", "")
                        full_content = f"{title}. {selftext}".strip()
                        created_utc = pdata.get("created_utc", 0)
                        created_at = datetime.fromtimestamp(created_utc).strftime('%Y-%m-%d %H:%M:%S') if created_utc else datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        
                        posts.append({
                            "platform": "Reddit",
                            "keyword": keyword,
                            "id": pdata.get("id", ""),
                            "title": title,
                            "text": selftext,
                            "content": full_content,
                            "author": pdata.get("author", "u/unknown"),
                            "score": pdata.get("score", 0),
                            "comments_count": pdata.get("num_comments", 0),
                            "likes_retweets": pdata.get("score", 0),  # Uniform metric for platform comparison
                            "url": f"https://reddit.com{pdata.get('permalink', '')}",
                            "created_at": created_at,
                            "subreddit": f"r/{pdata.get('subreddit', 'all')}"
                        })
                    logger.info(f"[Reddit] Fetched {len(posts)} posts for keyword: '{keyword}' via API")
        except Exception as e:
            logger.warning(f"[Reddit] API fetch failed for '{keyword}': {e}")
        
        return posts

    async def fetch_posts_playwright(self, keyword: str, limit: int = 15) -> List[Dict[str, Any]]:
        """Fallback Playwright search if API endpoint fails."""
        posts = []
        if not HAS_PLAYWRIGHT:
            logger.warning(f"[Reddit] Playwright is not installed. Skipping Playwright fallback for '{keyword}'.")
            return posts
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page(user_agent=self.headers["User-Agent"])
                search_url = f"https://www.reddit.com/search/?q={keyword}&sort=new"
                await page.goto(search_url, wait_until="domcontentloaded", timeout=20000)
                await page.wait_for_timeout(3000)

                post_elements = await page.query_selector_all("shreddit-post, article, div[data-testid='post-container']")
                for idx, elem in enumerate(post_elements[:limit]):
                    title = await elem.get_attribute("post-title") or await elem.inner_text()
                    title = title.split("\n")[0] if title else "Reddit Post"
                    author = await elem.get_attribute("author") or "u/anonymous"
                    subreddit = await elem.get_attribute("subreddit-prefixed-name") or "r/reddit"
                    score_str = await elem.get_attribute("score") or "0"
                    comments_str = await elem.get_attribute("comment-count") or "0"
                    
                    posts.append({
                        "platform": "Reddit",
                        "keyword": keyword,
                        "id": f"rd_pw_{idx}_{int(datetime.now().timestamp())}",
                        "title": title,
                        "text": "",
                        "content": title,
                        "author": author,
                        "score": int(score_str) if score_str.isdigit() else 0,
                        "comments_count": int(comments_str) if comments_str.isdigit() else 0,
                        "likes_retweets": int(score_str) if score_str.isdigit() else 0,
                        "url": search_url,
                        "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        "subreddit": subreddit
                    })
                await browser.close()
                logger.info(f"[Reddit] Fetched {len(posts)} posts for keyword: '{keyword}' via Playwright")
        except Exception as e:
            logger.error(f"[Reddit] Playwright fallback failed for '{keyword}': {e}")
            
        return posts

    async def scrape_keyword(self, keyword: str, limit: int = 15) -> List[Dict[str, Any]]:
        """Primary method to scrape Reddit posts for a keyword."""
        posts = await self.fetch_posts_api(keyword, limit=limit)
        if not posts:
            posts = await self.fetch_posts_playwright(keyword, limit=limit)
        return posts
