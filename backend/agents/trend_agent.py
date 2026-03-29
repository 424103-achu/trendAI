import asyncio
import time
from datetime import datetime
from typing import Any, TypedDict
import praw
from pytrends.request import TrendReq
from googleapiclient.discovery import build
from config.settings import get_settings
from utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)


class TrendItem(TypedDict):
    trend_name: str
    source: str
    growth_score: float
    category: str
    timestamp: str


async def run_trend_agent() -> list[TrendItem]:
    """Collect trending topics from all sources."""
    results = []

    reddit_trends = await _fetch_reddit_trends()
    results.extend(reddit_trends)

    youtube_trends = await _fetch_youtube_trends()
    results.extend(youtube_trends)

    google_trends = await _fetch_google_trends()
    results.extend(google_trends)

    # Deduplicate by name (case-insensitive)
    seen = set()
    unique = []
    for item in results:
        key = item["trend_name"].lower().strip()
        if key not in seen:
            seen.add(key)
            unique.append(item)

    logger.info(f"Trend agent found {len(unique)} unique trends")
    return unique


async def _fetch_reddit_trends() -> list[TrendItem]:
    if not settings.reddit_client_id:
        logger.warning("Reddit credentials not set, skipping")
        return []

    def _sync_fetch():
        reddit = praw.Reddit(
            client_id=settings.reddit_client_id,
            client_secret=settings.reddit_client_secret,
            user_agent=settings.reddit_user_agent,
        )
        items = []
        subreddits = [
            ("technology", "Tech"),
            ("entrepreneur", "Business"),
            ("fitness", "Health"),
            ("learnprogramming", "Dev"),
            ("personalfinance", "Finance"),
            ("marketing", "Creator"),
        ]
        for sub_name, category in subreddits:
            try:
                subreddit = reddit.subreddit(sub_name)
                for post in subreddit.hot(limit=5):
                    score = min(100.0, post.score / 1000 * 10)
                    items.append(TrendItem(
                        trend_name=post.title[:200],
                        source="reddit",
                        growth_score=round(score, 1),
                        category=category,
                        timestamp=datetime.utcnow().isoformat(),
                    ))
            except Exception as e:
                logger.error(f"Reddit error for r/{sub_name}: {e}")
        return items

    return await asyncio.to_thread(_sync_fetch)


async def _fetch_youtube_trends() -> list[TrendItem]:
    if not settings.youtube_api_key:
        logger.warning("YouTube API key not set, skipping")
        return []

    def _sync_fetch():
        youtube = build("youtube", "v3", developerKey=settings.youtube_api_key)
        items = []
        try:
            response = youtube.videos().list(
                part="snippet,statistics",
                chart="mostPopular",
                regionCode="US",
                maxResults=10,
            ).execute()

            for video in response.get("items", []):
                stats = video.get("statistics", {})
                views = int(stats.get("viewCount", 0))
                score = min(100.0, views / 1_000_000 * 10)
                items.append(TrendItem(
                    trend_name=video["snippet"]["title"][:200],
                    source="youtube",
                    growth_score=round(score, 1),
                    category=video["snippet"].get("categoryId", "General"),
                    timestamp=datetime.utcnow().isoformat(),
                ))
        except Exception as e:
            logger.error(f"YouTube API error: {e}")
        return items

    return await asyncio.to_thread(_sync_fetch)


async def _fetch_google_trends() -> list[TrendItem]:
    def _sync_fetch():
        def _extract_terms(data: Any) -> list[str]:
            terms: list[str] = []

            if hasattr(data, "head") and hasattr(data, "iterrows"):
                try:
                    for _, row in data.head(10).iterrows():
                        terms.append(str(row.iloc[0]))
                except Exception:
                    pass

            if not terms and hasattr(data, "tolist"):
                try:
                    values = data.tolist()
                    for value in values[:10]:
                        if isinstance(value, (list, tuple)) and value:
                            terms.append(str(value[0]))
                        else:
                            terms.append(str(value))
                except Exception:
                    pass

            return [t.strip() for t in terms if str(t).strip()]

        def _to_items(terms: list[str], source: str = "google") -> list[TrendItem]:
            items: list[TrendItem] = []
            for i, term in enumerate(terms[:10]):
                score = round(90.0 - (i * 3), 1)
                items.append(TrendItem(
                    trend_name=term[:200],
                    source=source,
                    growth_score=max(score, 40.0),
                    category="General",
                    timestamp=datetime.utcnow().isoformat(),
                ))
            return items

        pytrends = TrendReq(hl="en-US", tz=360)
        methods = [
            ("trending_searches", lambda: pytrends.trending_searches(pn="united_states")),
            ("today_searches", lambda: pytrends.today_searches(pn="US")),
            ("realtime_trending", lambda: pytrends.realtime_trending_searches(pn="US")),
        ]

        for method_name, method in methods:
            for attempt in range(1, 4):
                try:
                    data = method()
                    terms = _extract_terms(data)
                    if terms:
                        logger.info(f"Google Trends succeeded via {method_name} on attempt {attempt}")
                        return _to_items(terms, source="google")
                    logger.warning(f"Google Trends {method_name} returned no terms")
                except Exception as e:
                    logger.warning(
                        f"Google Trends {method_name} failed (attempt {attempt}/3): {e}"
                    )
                    time.sleep(1.5 * attempt)

        # Fallback keeps the pipeline useful when Google endpoints are blocked/rate-limited.
        fallback_terms = [
            "AI productivity tools",
            "Short form video strategy",
            "Personal finance automation",
            "At-home fitness routines",
            "Interview prep for developers",
            "Creator monetization tactics",
        ]
        logger.warning("Google Trends unavailable, using static fallback topics")
        return _to_items(fallback_terms, source="google")

    return await asyncio.to_thread(_sync_fetch)
