from app.config import settings
from app.models.response import RouteType


class OutputGuardrails:
    """Non-prompt output guardrails: confidence threshold + schema validation."""

    @staticmethod
    def check_confidence_threshold(confidence: float) -> tuple[bool, str]:
        """Guardrail 3: Reject low-confidence retrieval results."""
        if confidence < settings.confidence_threshold:
            return False, (
                f"Retrieval confidence ({confidence:.2f}) below threshold "
                f"({settings.confidence_threshold}). Insufficient information."
            )
        return True, ""

    @staticmethod
    def validate_output_schema(response: dict) -> tuple[bool, str]:
        """Guardrail 4: Ensure response has required fields and valid values."""
        required_fields = ["request_id", "query", "route", "routing_reasoning", "answer", "confidence"]
        missing = [f for f in required_fields if f not in response]
        if missing:
            return False, f"Response missing required fields: {missing}"

        valid_routes = [r.value for r in RouteType]
        if response.get("route") not in valid_routes:
            return False, f"Invalid route: {response.get('route')}. Must be one of {valid_routes}"

        conf = response.get("confidence", 0)
        if not (0.0 <= conf <= 1.0):
            return False, f"Confidence {conf} out of range [0.0, 1.0]"

        return True, ""
