from services.ollama_service import ollama_service
from utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM = """You are a social media trend analyst. Given a trending topic, 
analyze it and respond with structured JSON only."""


async def run_summarizer_agent(trend_name: str, source: str, category: str) -> dict:
    """Summarize a trend and identify its opportunity."""
    prompt = f"""Analyze this trending topic and return JSON:

Trend: "{trend_name}"
Source: {source}
Category: {category}

Return this exact JSON structure:
{{
  "summary": "2-3 sentence explanation of this trend",
  "reason_for_trend": "why this is trending right now",
  "target_audience": "who is most interested in this",
  "content_opportunity": "specific content opportunity for creators"
}}"""

    try:
        result = await ollama_service.generate_json(prompt, SYSTEM)
        return {
            "summary": result.get("summary", ""),
            "reason_for_trend": result.get("reason_for_trend", ""),
            "target_audience": result.get("target_audience", ""),
            "content_opportunity": result.get("content_opportunity", ""),
        }
    except Exception as e:
        logger.error(f"Summarizer agent failed for '{trend_name}': {e}")
        return {
            "summary": f"Trending topic: {trend_name}",
            "reason_for_trend": "High engagement detected",
            "target_audience": "General audience",
            "content_opportunity": f"Create content about {trend_name}",
        }
