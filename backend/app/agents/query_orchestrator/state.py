import operator
from typing import TypedDict, Annotated


class OrchestratorState(TypedDict):
    """LangGraph state for the query orchestrator agent."""
    query: str
    request_id: str

    # Routing
    route: str
    routing_reasoning: str
    routing_confidence: float

    # Guardrails
    is_blocked: bool
    block_reason: str
    guardrails_applied: Annotated[list[str], operator.add]

    # RAG
    retrieved_chunks: list[dict]
    avg_relevance: float
    rag_answer: str

    # Groundedness
    is_grounded: bool
    groundedness_confidence: float

    # Tools
    tool_name: str
    tool_arguments: dict
    tool_result: dict
    tool_success: bool

    # Final output
    answer: str
    confidence: float
    sources: list[dict]
    tool_calls: list[dict]
