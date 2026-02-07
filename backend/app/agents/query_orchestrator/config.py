from app.services.llm_service import LLMService
from app.services.rag_service import RAGService


class OrchestratorConfig:
    """Configuration for the query orchestrator agent."""

    llm_service: LLMService = LLMService()
    rag_service: RAGService = RAGService()


config = OrchestratorConfig()
