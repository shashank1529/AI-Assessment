from app.abstractions.base_node import BaseNode
from app.agents.query_orchestrator.config import config
from app.agents.query_orchestrator.prompts.small_talk import SMALL_TALK_SYSTEM_PROMPT
from langchain_core.messages import SystemMessage, HumanMessage


class SmallTalkNode(BaseNode):
    """Handles casual conversation with a direct LLM response (no RAG, no tools)."""

    def execute(self, state: dict) -> dict:
        query = state["query"]

        try:
            llm = config.llm_service.llm
            messages = [
                SystemMessage(content=SMALL_TALK_SYSTEM_PROMPT),
                HumanMessage(content=query),
            ]
            response = llm.invoke(messages)
            answer = response.content
        except Exception:
            answer = "Hello! I'm TechCorp's assistant. How can I help you today?"

        return {
            "answer": answer,
            "confidence": state.get("routing_confidence", 0.95),
        }
