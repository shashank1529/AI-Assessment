from langgraph.graph import StateGraph, END
from app.agents.query_orchestrator.state import OrchestratorState
from app.agents.query_orchestrator.nodes import (
    InputGuardrailNode,
    RouterNode,
    RAGRetrieverNode,
    GroundednessCheckerNode,
    ToolExecutorNode,
    SmallTalkNode,
    RefusalNode,
    ResponseBuilderNode,
)


def _route_after_guardrail(state: dict) -> str:
    """Conditional edge: if blocked go straight to response, else route."""
    if state.get("is_blocked"):
        return "response_builder"
    return "router"


def _route_after_router(state: dict) -> str:
    """Conditional edge: dispatch to the correct handler based on route."""
    route = state.get("route", "")
    route_map = {
        "FACT_FROM_DOCS": "rag_retriever",
        "STRUCTURED_DATA": "tool_executor",
        "SMALL_TALK": "small_talk",
        "OUT_OF_SCOPE": "refusal",
    }
    return route_map.get(route, "refusal")


def build_graph() -> StateGraph:
    """
    Construct the LangGraph StateGraph for the query orchestrator.

    Flow:
      START → input_guardrail → [blocked?]
        yes → response_builder → END
        no  → router → [route?]
          FACT_FROM_DOCS  → rag_retriever → groundedness_checker → response_builder → END
          STRUCTURED_DATA → tool_executor → response_builder → END
          SMALL_TALK      → small_talk → response_builder → END
          OUT_OF_SCOPE    → refusal → response_builder → END
    """
    graph = StateGraph(OrchestratorState)

    # Register nodes
    graph.add_node("input_guardrail", InputGuardrailNode())
    graph.add_node("router", RouterNode())
    graph.add_node("rag_retriever", RAGRetrieverNode())
    graph.add_node("groundedness_checker", GroundednessCheckerNode())
    graph.add_node("tool_executor", ToolExecutorNode())
    graph.add_node("small_talk", SmallTalkNode())
    graph.add_node("refusal", RefusalNode())
    graph.add_node("response_builder", ResponseBuilderNode())

    # Entry point
    graph.set_entry_point("input_guardrail")

    # Conditional: guardrail → router OR response_builder
    graph.add_conditional_edges("input_guardrail", _route_after_guardrail)

    # Conditional: router → handler node
    graph.add_conditional_edges("router", _route_after_router)

    # Linear edges to response_builder
    graph.add_edge("rag_retriever", "groundedness_checker")
    graph.add_edge("groundedness_checker", "response_builder")
    graph.add_edge("tool_executor", "response_builder")
    graph.add_edge("small_talk", "response_builder")
    graph.add_edge("refusal", "response_builder")

    # Terminal
    graph.add_edge("response_builder", END)

    return graph.compile()


# Singleton compiled graph
compiled_graph = build_graph()
