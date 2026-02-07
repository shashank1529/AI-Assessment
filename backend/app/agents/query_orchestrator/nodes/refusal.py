from app.abstractions.base_node import BaseNode


class RefusalNode(BaseNode):
    """Handles out-of-scope queries with a polite refusal."""

    def execute(self, state: dict) -> dict:
        return {
            "answer": (
                "I'm sorry, but this question is outside my area of expertise. "
                "I can help with questions about TechCorp Solutions, our products, "
                "pricing, lead management, and company policies."
            ),
            "confidence": state.get("routing_confidence", 0.8),
        }
