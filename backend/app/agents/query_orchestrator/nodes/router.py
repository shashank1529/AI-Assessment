import re
from app.abstractions.base_node import BaseNode
from app.agents.query_orchestrator.config import config
from app.agents.query_orchestrator.prompts.router import ROUTER_PROMPT
from app.agents.query_orchestrator.schemas.routing import (
    SMALL_TALK_PATTERNS,
    TOOL_PATTERNS,
    OUT_OF_SCOPE_PATTERNS,
)
from app.agents.query_orchestrator.tools.registry import get_tool_descriptions


class RouterNode(BaseNode):
    """Hybrid router: rule-based patterns first, LLM fallback for ambiguous queries."""

    def execute(self, state: dict) -> dict:
        query = state["query"]

        # Stage 1: Rule-based classification (instant, zero API cost)
        route, reasoning, confidence = self._rule_based_classify(query)
        if route is not None:
            return {
                "route": route,
                "routing_reasoning": f"[Rule-Based] {reasoning}",
                "routing_confidence": confidence,
            }

        # Stage 2: LLM classification (only for ambiguous queries)
        return self._llm_classify(query)

    def _rule_based_classify(self, query: str) -> tuple[str | None, str, float]:
        query_lower = query.lower().strip()

        for pattern in SMALL_TALK_PATTERNS:
            if re.search(pattern, query_lower):
                return "SMALL_TALK", f"Matched small talk pattern: '{pattern}'.", 0.95

        for tool_name, patterns in TOOL_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, query_lower) or re.search(pattern, query):
                    return "STRUCTURED_DATA", f"Matched tool pattern for '{tool_name}': '{pattern}'.", 0.85

        for pattern in OUT_OF_SCOPE_PATTERNS:
            if re.search(pattern, query_lower):
                return "OUT_OF_SCOPE", f"Matched out-of-scope pattern: '{pattern}'.", 0.80

        return None, "", 0.0

    def _llm_classify(self, query: str) -> dict:
        tool_desc = get_tool_descriptions()
        prompt = ROUTER_PROMPT.format(query=query, tool_descriptions=tool_desc)

        try:
            result_text = config.llm_service.invoke(prompt)

            route = "FACT_FROM_DOCS"
            confidence = 0.7
            reasoning = "LLM classification"

            # Use regex for robust parsing - handles markdown, lists, extra whitespace
            route_match = re.search(r'ROUTE\s*:\s*(FACT_FROM_DOCS|STRUCTURED_DATA|SMALL_TALK|OUT_OF_SCOPE)', result_text, re.IGNORECASE)
            if route_match:
                route = route_match.group(1).upper()

            confidence_match = re.search(r'CONFIDENCE\s*:\s*([\d.]+)', result_text, re.IGNORECASE)
            if confidence_match:
                try:
                    confidence = max(0.0, min(1.0, float(confidence_match.group(1))))
                except ValueError:
                    pass

            reasoning_match = re.search(r'REASONING\s*:\s*(.+?)(?:\n|$)', result_text, re.IGNORECASE)
            if reasoning_match:
                reasoning = reasoning_match.group(1).strip()

            return {
                "route": route,
                "routing_reasoning": f"[LLM Router] {reasoning}",
                "routing_confidence": confidence,
            }
        except Exception as e:
            return {
                "route": "FACT_FROM_DOCS",
                "routing_reasoning": f"LLM classification failed ({e}). Defaulting to document retrieval.",
                "routing_confidence": 0.5,
            }
