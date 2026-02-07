import os
import json
import logging
from datetime import datetime, timezone
from app.abstractions.base_service import BaseService
from app.config import settings

logger = logging.getLogger(__name__)


class FeedbackService(BaseService):
    """Stores and retrieves user feedback (thumbs up/down)."""

    @staticmethod
    def _ensure_dir(filepath: str):
        dirpath = os.path.dirname(filepath)
        if dirpath:
            os.makedirs(dirpath, exist_ok=True)

    @staticmethod
    def store(request_id: str, feedback: str, comment: str = None):
        feedback_file = settings.feedback_file
        FeedbackService._ensure_dir(feedback_file)

        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "request_id": request_id,
            "feedback": feedback,
            "comment": comment,
        }

        feedbacks = []
        if os.path.exists(feedback_file):
            try:
                with open(feedback_file, "r", encoding="utf-8") as f:
                    feedbacks = json.load(f)
            except (json.JSONDecodeError, Exception):
                feedbacks = []

        feedbacks.append(entry)

        try:
            with open(feedback_file, "w", encoding="utf-8") as f:
                json.dump(feedbacks, f, indent=2)
        except Exception as e:
            logger.error(f"Feedback storage error: {e}")

    @staticmethod
    def get_stats() -> dict:
        feedback_file = settings.feedback_file
        if not os.path.exists(feedback_file):
            return {"total": 0, "positive": 0, "negative": 0, "satisfaction_rate": 0.0}

        try:
            with open(feedback_file, "r", encoding="utf-8") as f:
                feedbacks = json.load(f)
        except Exception:
            return {"total": 0, "positive": 0, "negative": 0, "satisfaction_rate": 0.0}

        total = len(feedbacks)
        positive = sum(1 for f in feedbacks if f.get("feedback") == "positive")
        negative = sum(1 for f in feedbacks if f.get("feedback") == "negative")

        return {
            "total": total,
            "positive": positive,
            "negative": negative,
            "satisfaction_rate": round(positive / total, 2) if total > 0 else 0.0,
            "recent_feedback": feedbacks[-10:] if feedbacks else [],
        }
