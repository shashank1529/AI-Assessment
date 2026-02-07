from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class RouteType(str, Enum):
    FACT_FROM_DOCS = "FACT_FROM_DOCS"
    STRUCTURED_DATA = "STRUCTURED_DATA"
    SMALL_TALK = "SMALL_TALK"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class RetrievedChunk(BaseModel):
    content: str
    source: str
    relevance_score: float


class ToolCallResult(BaseModel):
    tool_name: str
    arguments: dict
    result: dict
    success: bool


class QueryResponse(BaseModel):
    request_id: str
    query: str
    route: RouteType
    routing_reasoning: str
    answer: str
    confidence: float
    sources: list[RetrievedChunk] = []
    tool_calls: list[ToolCallResult] = []
    groundedness_check: Optional[bool] = None
    guardrails_applied: list[str] = []


class FeedbackResponse(BaseModel):
    status: str
    message: str
