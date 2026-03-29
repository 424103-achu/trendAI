from services.ollama_service import ollama_service
from utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM = """You are a viral content strategist. Generate platform-specific content ideas.
Respond with JSON only. Be specific and actionable."""


async def run_idea_agent(
    trend_name: str,
    summary: str,
    target_audience: str,
    content_opportunity: str,
) -> list[dict]:
    """Generate content ideas across platforms for a trend."""
    prompt = f"""Generate content ideas for this trend:

Trend: "{trend_name}"
Summary: {summary}
Audience: {target_audience}
Opportunity: {content_opportunity}

Return a JSON array of exactly 8 ideas:
[
  {{"platform": "youtube", "content_type": "long-form", "idea_text": "..."}},
  {{"platform": "youtube", "content_type": "short", "idea_text": "..."}},
  {{"platform": "instagram", "content_type": "carousel", "idea_text": "..."}},
  {{"platform": "instagram", "content_type": "reel", "idea_text": "..."}},
  {{"platform": "thread", "content_type": "thread", "idea_text": "..."}},
  {{"platform": "thread", "content_type": "thread", "idea_text": "..."}},
  {{"platform": "youtube", "content_type": "short", "idea_text": "..."}},
  {{"platform": "instagram", "content_type": "post", "idea_text": "..."}}
]"""

    fallback = [
        {
            "platform": "youtube",
            "content_type": "long-form",
            "idea_text": f"Deep-dive breakdown: why '{trend_name}' is trending and what creators can learn.",
        },
        {
            "platform": "youtube",
            "content_type": "short",
            "idea_text": f"30-second quick take on '{trend_name}' with one actionable insight.",
        },
        {
            "platform": "instagram",
            "content_type": "reel",
            "idea_text": f"Reel reacting to '{trend_name}' with a clear creator angle for {target_audience or 'new audiences'}.",
        },
        {
            "platform": "instagram",
            "content_type": "carousel",
            "idea_text": f"Carousel: 5 lessons from '{trend_name}' and how to apply them this week.",
        },
        {
            "platform": "thread",
            "content_type": "thread",
            "idea_text": f"Thread explaining the root cause behind '{trend_name}' and the opportunity for creators.",
        },
        {
            "platform": "thread",
            "content_type": "thread",
            "idea_text": f"Contrarian thread: what most people miss about '{trend_name}'.",
        },
    ]

    def _normalize_idea(item: dict) -> dict | None:
        if not isinstance(item, dict):
            return None

        text = str(item.get("idea_text") or item.get("text") or "").strip()
        if not text:
            return None

        return {
            "platform": str(item.get("platform") or "general").lower(),
            "content_type": str(item.get("content_type") or "post").lower(),
            "idea_text": text,
        }

    def _normalize_many(items: list[dict]) -> list[dict]:
        normalized = []
        for item in items:
            n = _normalize_idea(item)
            if n:
                normalized.append(n)
        return normalized

    try:
        result = await ollama_service.generate_json(prompt, SYSTEM)
        if isinstance(result, list):
            normalized = _normalize_many(result)
            return normalized or fallback
        # Sometimes model wraps in a key
        for key in ("ideas", "items", "content"):
            if isinstance(result, dict) and key in result and isinstance(result[key], list):
                normalized = _normalize_many(result[key])
                return normalized or fallback
        return fallback
    except Exception as e:
        logger.error(f"Idea agent failed for '{trend_name}': {e}")
        return fallback
