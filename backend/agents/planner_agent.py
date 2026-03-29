from services.ollama_service import ollama_service
from utils.logger import get_logger

logger = get_logger(__name__)

SYSTEM = """You are a content calendar strategist. Create balanced weekly posting plans.
Respond with JSON only."""

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


async def run_planner_agent(
    ideas: list[dict],
    hooks: list[dict],
    user_id: int,
) -> list[dict]:
    """Generate a 7-day content plan from ideas and hooks."""
    # Build compact context for the prompt
    idea_summaries = [
        f"- [{i['platform']}] {i['idea_text'][:100]}"
        for i in ideas[:12]
    ]
    hook_samples = [h["hook_text"] for h in hooks[:8]]

    prompt = f"""Create a 7-day content calendar from these ideas and hooks:

Ideas:
{chr(10).join(idea_summaries)}

Hook samples:
{chr(10).join(hook_samples)}

Return a JSON array of exactly 7 objects, one per day:
[
  {{
    "day": "Monday",
    "platform": "youtube",
    "content_type": "long-form",
    "topic": "specific topic description",
    "hook": "the hook to use"
  }},
  ...
]

Rules:
- Spread platforms across the week (no 3 consecutive same platform)
- Mix content types (long-form, short, carousel, thread)
- Each topic must be specific and actionable"""

    try:
        result = await ollama_service.generate_json(prompt, SYSTEM)
        plan = result if isinstance(result, list) else result.get("plan", [])
        # Attach user_id
        for item in plan:
            item["user_id"] = user_id
        return plan
    except Exception as e:
        logger.error(f"Planner agent failed: {e}")
        return []
