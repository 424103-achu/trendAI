from typing import TypedDict
from langgraph.graph import StateGraph, END
from sqlalchemy.orm import Session
 
from agents.trend_agent import run_trend_agent
from agents.summarizer_agent import run_summarizer_agent
from agents.idea_agent import run_idea_agent
from agents.hook_agent import run_hook_agent
from agents.planner_agent import run_planner_agent
from database.models import Trend, Idea, Hook, WeeklyPlan
from services.embedding_service import embed_text
from utils.logger import get_logger
 
logger = get_logger(__name__)
 
 
class PipelineState(TypedDict):
    user_id: int
    raw_trends: list
    processed_trends: list
    all_ideas: list
    all_hooks: list
    weekly_plan: list
    db: object
    errors: list
 
 
async def node_discover_trends(state: PipelineState) -> PipelineState:
    logger.info("▶ Node: discover trends")
    trends = await run_trend_agent()
    return {**state, "raw_trends": trends}
 
 
async def node_summarize_trends(state: PipelineState) -> PipelineState:
    logger.info("▶ Node: summarize trends")
    db: Session = state["db"]
    processed = []
 
    for trend in state["raw_trends"][:10]:
        insight = await run_summarizer_agent(
            trend["trend_name"],
            trend["source"],
            trend.get("category", "General"),
        )
        embedding = embed_text(trend["trend_name"])
 
        db_trend = Trend(
            trend_name=trend["trend_name"],
            source=trend["source"],
            growth_score=trend["growth_score"],
            category=trend.get("category", "General"),
            embedding=embedding,
            **insight,
        )
        db.add(db_trend)
        db.flush()
 
        processed.append({**trend, **insight, "id": db_trend.id})
 
    db.commit()
    return {**state, "processed_trends": processed}
 
 
async def node_generate_ideas(state: PipelineState) -> PipelineState:
    logger.info("▶ Node: generate ideas")
    db: Session = state["db"]
    all_ideas = []
 
    for trend in state["processed_trends"]:
        ideas = await run_idea_agent(
            trend["trend_name"],
            trend.get("summary", ""),
            trend.get("target_audience", ""),
            trend.get("content_opportunity", ""),
        )
        for idea in ideas:
            db_idea = Idea(
                trend_id=trend["id"],
                platform=idea.get("platform", "general"),
                idea_text=idea.get("idea_text", ""),
            )
            db.add(db_idea)
            db.flush()
            idea["id"] = db_idea.id
            idea["trend_id"] = trend["id"]
            all_ideas.append(idea)
 
    db.commit()
    return {**state, "all_ideas": all_ideas}
 
 
async def node_generate_hooks(state: PipelineState) -> PipelineState:
    logger.info("▶ Node: generate hooks")
    db: Session = state["db"]
    all_hooks = []
 
    for idea in state["all_ideas"][:5]:
        hooks = await run_hook_agent(
            idea.get("idea_text", ""),
            idea.get("platform", "general"),
        )
        for hook in hooks:
            db_hook = Hook(
                idea_id=idea["id"],
                hook_text=hook.get("hook_text", ""),
                emotion_type=hook.get("emotion_type", "curiosity"),
            )
            db.add(db_hook)
            db.flush()
            hook["idea_id"] = idea["id"]
            all_hooks.append(hook)
 
    db.commit()
    return {**state, "all_hooks": all_hooks}
 
 
async def node_generate_plan(state: PipelineState) -> PipelineState:
    logger.info("▶ Node: generate weekly plan")
    db: Session = state["db"]
 
    plan = await run_planner_agent(
        state["all_ideas"],
        state["all_hooks"],
        state["user_id"],
    )
 
    for item in plan:
        db_plan = WeeklyPlan(
            user_id=state["user_id"],
            day=item.get("day", ""),
            platform=item.get("platform", ""),
            content_type=item.get("content_type", ""),
            topic=item.get("topic", ""),
            hook=item.get("hook", ""),
        )
        db.add(db_plan)
 
    db.commit()
    return {**state, "weekly_plan": plan}
 
 
def build_pipeline() -> StateGraph:
    graph = StateGraph(PipelineState)
 
    graph.add_node("discover_trends",  node_discover_trends)
    graph.add_node("summarize_trends", node_summarize_trends)
    graph.add_node("generate_ideas",   node_generate_ideas)
    graph.add_node("generate_hooks",   node_generate_hooks)
    graph.add_node("generate_plan",    node_generate_plan)
 
    graph.set_entry_point("discover_trends")
    graph.add_edge("discover_trends",  "summarize_trends")
    graph.add_edge("summarize_trends", "generate_ideas")
    graph.add_edge("generate_ideas",   "generate_hooks")
    graph.add_edge("generate_hooks",   "generate_plan")
    graph.add_edge("generate_plan",    END)
 
    return graph.compile()
 
 
pipeline = build_pipeline()
 