import uuid
from app.agents.query_orchestrator.graph import compiled_graph
from app.agents.query_orchestrator.config import config
from app.models.response import (
    QueryResponse, RouteType, RetrievedChunk, ToolCallResult,
)
from app.services.observability_service import ObservabilityService


def run_orchestrator(query: str, session_id: str = None) -> QueryResponse:
    """
    Entry point: invoke the LangGraph orchestrator and return a structured response.
    """
    request_id = str(uuid.uuid4())[:12]

    # Initialize state with defaults
    initial_state = {
        "query": query,
        "request_id": request_id,
        "route": "",
        "routing_reasoning": "",
        "routing_confidence": 0.0,
        "is_blocked": False,
        "block_reason": "",
        "guardrails_applied": [],
        "retrieved_chunks": [],
        "avg_relevance": 0.0,
        "rag_answer": "",
        # is_grounded removed - should only be set by nodes that evaluate it
        "groundedness_confidence": 0.0,
        "tool_name": "",
        "tool_arguments": {},
        "tool_result": {},
        "tool_success": False,
        "answer": "",
        "confidence": 0.0,
        "sources": [],
        "tool_calls": [],
    }

    # Execute the graph
    final_state = compiled_graph.invoke(initial_state)

    # Map route string to enum
    try:
        route_enum = RouteType(final_state.get("route", "OUT_OF_SCOPE"))
    except ValueError:
        route_enum = RouteType.OUT_OF_SCOPE

    # Build typed sources
    sources = [
        RetrievedChunk(
            content=c.get("content", ""),
            source=c.get("source", "unknown"),
            relevance_score=c.get("relevance_score", 0.0),
        )
        for c in final_state.get("sources", [])
    ]

    # Build typed tool calls
    tool_calls = [
        ToolCallResult(
            tool_name=tc.get("tool_name", ""),
            arguments=tc.get("arguments", {}),
            result=tc.get("result", {}),
            success=tc.get("success", False),
        )
        for tc in final_state.get("tool_calls", [])
    ]

    # Determine groundedness
    groundedness = None
    if route_enum == RouteType.FACT_FROM_DOCS:
        groundedness = final_state.get("is_grounded", False)

    response = QueryResponse(
        request_id=request_id,
        query=query,
        route=route_enum,
        routing_reasoning=final_state.get("routing_reasoning", ""),
        answer=final_state.get("answer", "Unable to process request."),
        confidence=final_state.get("confidence", 0.0),
        sources=sources,
        tool_calls=tool_calls,
        groundedness_check=groundedness,
        guardrails_applied=final_state.get("guardrails_applied", []),
    )

    # Log the request
    ObservabilityService.log_request(
        request_id=request_id,
        query=query,
        route=route_enum.value,
        tools_used=[tc.tool_name for tc in tool_calls],
        chunks_retrieved=len(sources),
        confidence=response.confidence,
        guardrails_applied=response.guardrails_applied,
        answer=response.answer,
        groundedness=groundedness,
    )

    return response
