from app.config import settings


class InputGuardrails:
    """Non-prompt input guardrails: blocked topics + input length limit."""

    @staticmethod
    def check_blocked_topics(query: str) -> tuple[bool, str]:
        """Guardrail 1: Hard refusal for dangerous/banned topics."""
        query_lower = query.lower()
        for topic in settings.blocked_topics:
            if topic.lower() in query_lower:
                return False, f"Query contains blocked topic: '{topic}'. This request cannot be processed."
        return True, ""

    @staticmethod
    def check_input_length(query: str) -> tuple[bool, str]:
        """Guardrail 2: Token budget enforcement — reject overly long queries."""
        if len(query) > settings.max_query_length:
            return False, f"Query exceeds maximum length of {settings.max_query_length} characters ({len(query)} provided)."
        return True, ""

    @staticmethod
    def run_all(query: str) -> tuple[bool, list[str], str]:
        """Run all input guardrails. Returns (passed, guardrails_applied, rejection_reason)."""
        guardrails_applied = []

        passed, reason = InputGuardrails.check_blocked_topics(query)
        guardrails_applied.append("blocked_topic_filter")
        if not passed:
            return False, guardrails_applied, reason

        passed, reason = InputGuardrails.check_input_length(query)
        guardrails_applied.append("input_length_limit")
        if not passed:
            return False, guardrails_applied, reason

        return True, guardrails_applied, ""
