import re
from app.abstractions.base_node import BaseNode
from app.agents.query_orchestrator.config import config
from app.agents.query_orchestrator.prompts.groundedness import GROUNDEDNESS_PROMPT


class GroundednessCheckerNode(BaseNode):
    """Verifies that the RAG answer is grounded in the retrieved context."""

    def execute(self, state: dict) -> dict:
        query = state["query"]
        answer = state.get("rag_answer", "")
        chunks = state.get("retrieved_chunks", [])

        # If already marked as not grounded (e.g. low confidence), skip
        if state.get("is_grounded") is False:
            return {
                "is_grounded": False,
                "groundedness_confidence": 0.0,
                "answer": answer,
                "confidence": state.get("avg_relevance", 0.0),
            }

        if not chunks or not answer:
            return {
                "is_grounded": False,
                "groundedness_confidence": 0.0,
                "answer": "I don't have enough information to answer this question.",
                "confidence": 0.0,
            }

        context_text = "\n\n---\n\n".join([c["content"] for c in chunks])
        prompt = GROUNDEDNESS_PROMPT.format(context=context_text, query=query, answer=answer)

        try:
            result_text = config.llm_service.invoke(prompt)

            # Use regex to handle whitespace variations in LLM response
            grounded_match = re.search(r'grounded\s*:\s*true', result_text.lower())
            is_grounded = grounded_match is not None
            g_confidence = 0.5
            for line in result_text.split("\n"):
                if line.upper().startswith("CONFIDENCE:"):
                    try:
                        g_confidence = float(line.split(":")[1].strip())
                    except ValueError:
                        pass

            if not is_grounded:
                return {
                    "is_grounded": False,
                    "groundedness_confidence": g_confidence,
                    "answer": (
                        "I found relevant documents but could not generate a well-grounded answer. "
                        "The available information may be insufficient for this specific question."
                    ),
                    "confidence": g_confidence,
                }

            return {
                "is_grounded": True,
                "groundedness_confidence": g_confidence,
                "answer": answer,
                "confidence": state.get("avg_relevance", g_confidence),
            }

        except Exception as e:
            return {
                "is_grounded": False,
                "groundedness_confidence": 0.0,
                "answer": answer,
                "confidence": state.get("avg_relevance", 0.0),
            }
