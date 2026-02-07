from pydantic import BaseModel, Field
from typing import Optional


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500, description="User query")
    session_id: Optional[str] = Field(None, description="Optional session ID")


class FeedbackRequest(BaseModel):
    request_id: str
    feedback: str = Field(..., pattern="^(positive|negative)$")
    comment: Optional[str] = None
