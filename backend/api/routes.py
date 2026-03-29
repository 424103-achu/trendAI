from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from arq.connections import ArqRedis, create_pool, RedisSettings
from typing import List

from database.db import get_db
from database.models import User, Trend, Idea, Hook, WeeklyPlan, Analytics
from database.schemas import (
    UserCreate, UserLogin, Token, UserOut,
    TrendOut, IdeaOut, HookOut, WeeklyPlanOut,
    AnalyticsCreate, AnalyticsOut, PipelineStatus,
)
from api.auth import (
    hash_password, verify_password,
    create_access_token, create_refresh_token,
    get_current_user,
)
from agents.analytics_agent import run_analytics_agent
from config.settings import get_settings
from utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)
router = APIRouter()


# ── Auth ──────────────────────────────────────────────────────────────
@router.post("/auth/register", response_model=UserOut, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/auth/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return Token(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


@router.get("/auth/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user


# ── Pipeline ──────────────────────────────────────────────────────────
@router.post("/pipeline/run", response_model=PipelineStatus)
async def trigger_pipeline(
    current_user: User = Depends(get_current_user),
):
    """Enqueue a trend pipeline run for this user."""
    try:
        redis = await create_pool(RedisSettings.from_dsn(settings.redis_url))
        job = await redis.enqueue_job("run_trend_pipeline", current_user.id)
        await redis.close()
        return PipelineStatus(
            job_id=job.job_id,
            status="queued",
            message="Pipeline queued. Results will appear in your dashboard.",
        )
    except Exception as e:
        logger.error(f"Failed to enqueue pipeline: {e}")
        raise HTTPException(status_code=500, detail="Failed to start pipeline")


# ── Trends ────────────────────────────────────────────────────────────
@router.get("/trends", response_model=List[TrendOut])
def get_trends(
    limit: int = 20,
    source: str = None,
    category: str = None,
    location: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Trend).order_by(Trend.created_at.desc())
    if source:
        q = q.filter(Trend.source == source)
    if category:
        q = q.filter(Trend.category == category)
    if location:
        q = q.filter(Trend.location == location)
    return q.limit(limit).all()


@router.get("/trends/{trend_id}", response_model=TrendOut)
def get_trend(
    trend_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trend = db.query(Trend).filter(Trend.id == trend_id).first()
    if not trend:
        raise HTTPException(status_code=404, detail="Trend not found")
    return trend


# ── Ideas ─────────────────────────────────────────────────────────────
@router.get("/ideas", response_model=List[IdeaOut])
def get_ideas(
    limit: int = 30,
    platform: str = None,
    trend_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Idea).order_by(Idea.created_at.desc())
    if platform:
        q = q.filter(Idea.platform == platform)
    if trend_id:
        q = q.filter(Idea.trend_id == trend_id)
    return q.limit(limit).all()


# ── Hooks ─────────────────────────────────────────────────────────────
@router.get("/hooks", response_model=List[HookOut])
def get_hooks(
    limit: int = 40,
    emotion_type: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Hook).order_by(Hook.created_at.desc())
    if emotion_type:
        q = q.filter(Hook.emotion_type == emotion_type)
    return q.limit(limit).all()


# ── Weekly Plan ───────────────────────────────────────────────────────
@router.get("/planner", response_model=List[WeeklyPlanOut])
def get_plan(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(WeeklyPlan)
        .filter(WeeklyPlan.user_id == current_user.id)
        .order_by(WeeklyPlan.created_at.desc())
        .limit(7)
        .all()
    )


# ── Analytics ─────────────────────────────────────────────────────────
@router.post("/analytics", response_model=AnalyticsOut, status_code=201)
async def submit_analytics(
    payload: AnalyticsCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await run_analytics_agent(
        current_user.id,
        payload.followers,
        payload.views,
        payload.likes,
        payload.comments,
    )
    record = Analytics(
        user_id=current_user.id,
        followers=payload.followers,
        views=payload.views,
        likes=payload.likes,
        comments=payload.comments,
        engagement_rate=result["engagement_rate"],
        growth_score=result["growth_score"],
        recommendations=result["recommendations"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/analytics", response_model=List[AnalyticsOut])
def get_analytics(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Analytics)
        .filter(Analytics.user_id == current_user.id)
        .order_by(Analytics.created_at.desc())
        .limit(limit)
        .all()
    )


# ── Health ─────────────────────────────────────────────────────────────
@router.get("/health")
def health():
    return {"status": "ok"}
