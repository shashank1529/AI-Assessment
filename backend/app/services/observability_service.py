import os
import json
import logging
from datetime import datetime, timezone
from app.abstractions.base_service import BaseService
from app.config import settings

logger = logging.getLogger(__name__)


class ObservabilityService(BaseService):
    """Structured JSON logging for every request."""

    @staticmethod
    def _ensure_dir(filepath: str):
        dirpath = os.path.dirname(filepath)
        if dirpath:
            os.makedirs(dirpath, exist_ok=True)

    @staticmethod
    def log_request(
        request_id: str,
        query: str,
        route: str,
        tools_used: list[str] = None,
        chunks_retrieved: int = 0,
        confidence: float = 0.0,
        guardrails_applied: list[str] = None,
        answer: str = "",
        groundedness: bool | None = None,
        extra: dict = None,
    ):
        log_file = settings.log_file
        ObservabilityService._ensure_dir(log_file)

        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "request_id": request_id,
            "query": query,
            "route": route,
            "tools_used": tools_used or [],
            "chunks_retrieved": chunks_retrieved,
            "confidence": confidence,
            "guardrails_applied": guardrails_applied or [],
            "response_length": len(answer),
            "groundedness_check": groundedness,
        }
        if extra:
            entry["extra"] = extra

        try:
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception as e:
            logger.error(f"Logging error: {e}")

    @staticmethod
    def get_recent_logs(limit: int = 50) -> list[dict]:
        log_file = settings.log_file
        if not os.path.exists(log_file):
            return []
        try:
            with open(log_file, "r", encoding="utf-8") as f:
                lines = f.readlines()
            logs = []
            for line in lines[-limit:]:
                line = line.strip()
                if line:
                    try:
                        logs.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
            return logs
        except Exception as e:
            logger.error(f"Error reading logs: {e}")
            return []
