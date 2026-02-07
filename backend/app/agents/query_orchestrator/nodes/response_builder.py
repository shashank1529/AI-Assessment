from app.abstractions.base_node import BaseNode


class ResponseBuilderNode(BaseNode):
    """Final node: assembles the structured response from state."""

    def execute(self, state: dict) -> dict:
        # If blocked by guardrails, override answer
        if state.get("is_blocked"):
            return {
                "answer": state.get("block_reason", "Request blocked by guardrails."),
                "route": "OUT_OF_SCOPE",
                "confidence": 1.0,
            }

        # Ensure answer exists
        if not state.get("answer"):
            return {
                "answer": "I'm unable to process this request.",
                "confidence": 0.0,
            }

        return {}
