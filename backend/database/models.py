from sqlalchemy import (
    Column, Integer, String, Float, Text,
    DateTime, ForeignKey, func
)
from sqlalchemy.orm import relationship, declarative_base
from pgvector.sqlalchemy import Vector

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    weekly_plans = relationship("WeeklyPlan", back_populates="user")
    analytics = relationship("Analytics", back_populates="user")


class Trend(Base):
    __tablename__ = "trends"

    id = Column(Integer, primary_key=True, index=True)
    trend_name = Column(String(500), nullable=False)
    source = Column(String(100), nullable=False)   # reddit | youtube | google
    location = Column(String(100))                 # US | UK | CA | AU | etc
    growth_score = Column(Float, default=0.0)
    category = Column(String(100))
    summary = Column(Text)
    reason_for_trend = Column(Text)
    target_audience = Column(Text)
    content_opportunity = Column(Text)
    embedding = Column(Vector(384))                 # pgvector - sentence-transformers dim
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    ideas = relationship("Idea", back_populates="trend")


class Idea(Base):
    __tablename__ = "ideas"

    id = Column(Integer, primary_key=True, index=True)
    trend_id = Column(Integer, ForeignKey("trends.id"), nullable=False)
    platform = Column(String(100))   # youtube | instagram | thread
    idea_text = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    trend = relationship("Trend", back_populates="ideas")
    hooks = relationship("Hook", back_populates="idea")


class Hook(Base):
    __tablename__ = "hooks"

    id = Column(Integer, primary_key=True, index=True)
    idea_id = Column(Integer, ForeignKey("ideas.id"), nullable=False)
    hook_text = Column(Text, nullable=False)
    emotion_type = Column(String(100))   # curiosity | story | problem | contrarian
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    idea = relationship("Idea", back_populates="hooks")


class WeeklyPlan(Base):
    __tablename__ = "weekly_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    day = Column(String(20))             # Monday … Sunday
    platform = Column(String(100))
    content_type = Column(String(100))   # long-form | short | carousel | thread
    topic = Column(Text)
    hook = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="weekly_plans")


class Analytics(Base):
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    followers = Column(Integer, default=0)
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    engagement_rate = Column(Float, default=0.0)
    growth_score = Column(Float, default=0.0)
    recommendations = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="analytics")
