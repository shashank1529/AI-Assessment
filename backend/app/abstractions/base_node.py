from abc import ABC, abstractmethod
from typing import Any


class BaseNode(ABC):
    """Abstract base class for all LangGraph nodes (Single Responsibility + Open/Closed)."""

    @abstractmethod
    def execute(self, state: dict) -> dict:
        """Execute node logic and return updated state fields."""
        pass

    def __call__(self, state: dict) -> dict:
        """Make the node callable for LangGraph integration."""
        return self.execute(state)
