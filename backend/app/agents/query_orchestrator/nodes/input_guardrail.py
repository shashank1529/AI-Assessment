from app.abstractions.base_node import BaseNode
from app.guardrails.input_guardrails import InputGuardrails


class InputGuardrailNode(BaseNode):
    """Node that runs input guardrails (blocked topics + length limit)."""

    def execute(self, state: dict) -> dict:
        query = state["query"]
        passed, guardrails_applied, rejection_reason = InputGuardrails.run_all(query)

        return {
            "is_blocked": not passed,
            "block_reason": rejection_reason,
            "guardrails_applied": guardrails_applied,
        }
