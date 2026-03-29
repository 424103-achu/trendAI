from services.ollama_service import ollama_service
from utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM = """You are a viral hook writer. Create scroll-stopping hooks for social media.
Respond with JSON only."""

HOOK_TYPES = ["curiosity", "story", "problem", "contrarian"]


async def run_hook_agent(idea_text: str, platform: str) -> list[dict]:
    """Generate 4 hooks (one per type) for a content idea."""
    prompt = f"""Write viral hooks for this content idea:

Idea: "{idea_text}"
Platform: {platform}

Return a JSON array of 4 hooks, one for each type:
[
  {{"hook_text": "...", "emotion_type": "curiosity"}},
  {{"hook_text": "...", "emotion_type": "story"}},
  {{"hook_text": "...", "emotion_type": "problem"}},
  {{"hook_text": "...", "emotion_type": "contrarian"}}
]

Rules:
- curiosity: make them wonder what happens next
- story: start mid-action in a personal story
- problem: name a pain point they feel deeply
- contrarian: challenge a widely held belief
- Keep each hook under 15 words
- No hashtags"""

    fallback = [
        {
            "hook_text": f"Everyone is missing this about {platform} right now.",
            "emotion_type": "curiosity",
        },
        {
            "hook_text": "I tested this idea for 7 days and got a surprise.",
            "emotion_type": "story",
        },
        {
            "hook_text": "If your content is flat, this is probably why.",
            "emotion_type": "problem",
        },
        {
            "hook_text": "Hot take: quality is useless without this one change.",
            "emotion_type": "contrarian",
        },
    ]

    try:
        result = await ollama_service.generate_json(prompt, SYSTEM)
        if isinstance(result, list):
            return result or fallback
        for key in ("hooks", "items"):
            if isinstance(result, dict) and key in result and isinstance(result[key], list):
                return result[key] or fallback
        return fallback
    except Exception as e:
        logger.error(f"Hook agent failed: {e}")
        return fallback
