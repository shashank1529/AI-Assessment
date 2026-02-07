"""
AI Assessment — Main FastAPI Application
LangGraph-based intelligent query orchestrator with LLM, RAG, tools, and guardrails.
"""

import sys
import os
import logging

sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models import QueryRequest, QueryResponse, FeedbackRequest, FeedbackResponse
from app.agents.query_orchestrator.start import run_orchestrator
from app.agents.query_orchestrator.config import config
from app.services.feedback_service import FeedbackService

# ─── Logging Setup ────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# ─── App Setup ───────────────────────────────────────────────────────

app = FastAPI(
    title="AI Assessment — Intelligent Query Router",
    description="An AI system that decides HOW to answer, not just WHAT to answer. Built with LangGraph + LLM.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    """Initialize RAG vector store on startup."""
    logger.info("Initializing RAG engine (ChromaDB)...")
    config.rag_service.initialize()
    logger.info("RAG engine ready.")
    logger.info(f"LLM deployment: {settings.deployment_name}")
    logger.info(f"API base: {settings.openai_api_base}")
    logger.info(f"API key set: {bool(settings.openai_api_key)}")


# ─── Main Query Endpoint ─────────────────────────────────────────────

@app.post("/query", response_model=QueryResponse)
async def handle_query(request: QueryRequest):
    """Main endpoint: invokes the LangGraph orchestrator pipeline."""
    response = run_orchestrator(query=request.query.strip(), session_id=request.session_id)
    return response


# ─── Feedback Endpoint ────────────────────────────────────────────────

@app.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """Store user feedback (thumbs up/down) for a response."""
    FeedbackService.store(request.request_id, request.feedback, request.comment)
    return FeedbackResponse(
        status="success",
        message=f"Feedback '{request.feedback}' recorded for request {request.request_id}.",
    )


# ─── Observability Endpoints ──────────────────────────────────────────

@app.get("/feedback/stats")
async def feedback_stats():
    """Get feedback statistics."""
    return FeedbackService.get_stats()


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "deployment": settings.deployment_name,
        "api_base": settings.openai_api_base,
        "api_key_set": bool(settings.openai_api_key),
    }


# ─── Run ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
