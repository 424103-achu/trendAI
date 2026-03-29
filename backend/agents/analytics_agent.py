from services.ollama_service import ollama_service
from utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM = """You are a social media growth analyst. Analyze creator metrics and give actionable advice.
Respond with JSON only."""


def calculate_engagement_rate(followers: int, views: int, likes: int, comments: int) -> float:
    if followers == 0:
        return 0.0
    interactions = likes + comments
    rate = (interactions / max(views, 1)) * 100
    return round(rate, 2)


def calculate_growth_score(followers: int, views: int, likes: int, comments: int) -> float:
    """Weighted score 0-100."""
    engagement = calculate_engagement_rate(followers, views, likes, comments)
    follower_score = min(100, followers / 1000 * 10)
    view_score = min(100, views / 10000 * 10)
    score = (engagement * 0.5) + (follower_score * 0.25) + (view_score * 0.25)
    return round(min(100.0, score), 1)


async def run_analytics_agent(
    user_id: int,
    followers: int,
    views: int,
    likes: int,
    comments: int,
) -> dict:
    engagement_rate = calculate_engagement_rate(followers, views, likes, comments)
    growth_score = calculate_growth_score(followers, views, likes, comments)

    prompt = f"""Analyze these social media metrics and give 3-4 specific recommendations:

Followers: {followers:,}
Views: {views:,}
Likes: {likes:,}
Comments: {comments:,}
Engagement Rate: {engagement_rate}%
Growth Score: {growth_score}/100

Return JSON:
{{
  "recommendations": "3-4 specific, actionable recommendations as a single string separated by | character",
  "growth_trend": "improving | stable | declining",
  "top_suggestion": "single most important action to take right now"
}}"""

    try:
        result = await ollama_service.generate_json(prompt, SYSTEM)
        return {
            "engagement_rate": engagement_rate,
            "growth_score": growth_score,
            "recommendations": result.get("recommendations", ""),
            "growth_trend": result.get("growth_trend", "stable"),
            "top_suggestion": result.get("top_suggestion", ""),
        }
    except Exception as e:
        logger.error(f"Analytics agent failed: {e}")
        return {
            "engagement_rate": engagement_rate,
            "growth_score": growth_score,
            "recommendations": "Post consistently | Engage with comments | Use trending hooks",
            "growth_trend": "stable",
            "top_suggestion": "Increase posting frequency to 5x per week",
        }
