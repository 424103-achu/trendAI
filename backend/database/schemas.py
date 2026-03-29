from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List


# ── Auth ──────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


# ── Trends ────────────────────────────────────────────────────────────
class TrendOut(BaseModel):
    id: int
    trend_name: str
    source: str
    growth_score: float
    category: Optional[str]
    summary: Optional[str]
    reason_for_trend: Optional[str]
    target_audience: Optional[str]
    content_opportunity: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ── Ideas ─────────────────────────────────────────────────────────────
class IdeaOut(BaseModel):
    id: int
    trend_id: int
    platform: str
    idea_text: str
    created_at: datetime

    class Config:
        from_attributes = True


# ── Hooks ─────────────────────────────────────────────────────────────
class HookOut(BaseModel):
    id: int
    idea_id: int
    hook_text: str
    emotion_type: str
    created_at: datetime

    class Config:
        from_attributes = True


# ── Weekly Plan ───────────────────────────────────────────────────────
class WeeklyPlanOut(BaseModel):
    id: int
    user_id: int
    day: str
    platform: str
    content_type: str
    topic: str
    hook: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ── Analytics ─────────────────────────────────────────────────────────
class AnalyticsCreate(BaseModel):
    followers: int
    views: int
    likes: int
    comments: int


class AnalyticsOut(BaseModel):
    id: int
    user_id: int
    followers: int
    views: int
    likes: int
    comments: int
    engagement_rate: float
    growth_score: float
    recommendations: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ── Pipeline ──────────────────────────────────────────────────────────
class PipelineStatus(BaseModel):
    job_id: str
    status: str
    message: str
