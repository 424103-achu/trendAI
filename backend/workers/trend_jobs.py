import asyncio
from arq import cron
from arq.connections import RedisSettings
from config.settings import get_settings
from database.db import SessionLocal
from graph.workflow import pipeline
from utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)


async def run_trend_pipeline(ctx, user_id: int = 1):
    """Main background job: runs the full LangGraph pipeline."""
    logger.info(f"Starting trend pipeline for user_id={user_id}")
    db = SessionLocal()
    try:
        initial_state = {
            "user_id": user_id,
            "raw_trends": [],
            "processed_trends": [],
            "all_ideas": [],
            "all_hooks": [],
            "weekly_plan": [],
            "db": db,
            "errors": [],
        }
        result = await pipeline.ainvoke(initial_state)
        logger.info(
            f"Pipeline complete — trends: {len(result['processed_trends'])}, "
            f"ideas: {len(result['all_ideas'])}, hooks: {len(result['all_hooks'])}"
        )
        return {"status": "success", "trends": len(result["processed_trends"])}
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        db.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        db.close()


async def startup(ctx):
    logger.info("ARQ worker started")


async def shutdown(ctx):
    logger.info("ARQ worker stopped")


class WorkerSettings:
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    functions = [run_trend_pipeline]
    on_startup = startup
    on_shutdown = shutdown
    # Run every 6 hours automatically
    cron_jobs = [
        cron(run_trend_pipeline, hour={0, 6, 12, 18}, minute=0)
    ]
    max_jobs = 1          # Single pipeline at a time to avoid OOM/timeouts
    job_timeout = 1200    # 20 min max per job for slower LLM responses
