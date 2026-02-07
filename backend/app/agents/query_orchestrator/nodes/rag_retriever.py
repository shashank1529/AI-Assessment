from app.abstractions.base_node import BaseNode
from app.agents.query_orchestrator.config import config
from app.agents.query_orchestrator.prompts.rag import RAG_PROMPT
from app.guardrails.output_guardrails import OutputGuardrails


class RAGRetrieverNode(BaseNode):
    """Retrieves top-K chunks from vector store and generates an answer."""

    def execute(self, state: dict) -> dict:
        query = state["query"]

        # Retrieve chunks
        chunks = config.rag_service.retrieve(query)

        if not chunks:
            return {
                "retrieved_chunks": [],
                "avg_relevance": 0.0,
                "rag_answer": "I don't have enough information in my documents to answer this question.",
                "sources": [],
                "guardrails_applied": ["confidence_threshold"],
                "is_grounded": False,
            }

        avg_relevance = sum(c["relevance_score"] for c in chunks) / len(chunks)

        # Confidence threshold guardrail
        passed, reason = OutputGuardrails.check_confidence_threshold(avg_relevance)
        if not passed:
            return {
                "retrieved_chunks": chunks,
                "avg_relevance": avg_relevance,
                "rag_answer": (
                    f"I found some documents but the relevance is too low (score: {avg_relevance:.2f}) "
                    "to give a confident answer. Could you rephrase your question?"
                ),
                "sources": chunks,
                "guardrails_applied": ["confidence_threshold"],
                "is_grounded": False,
            }

        # Generate answer from context
        context_text = "\n\n---\n\n".join(
            [f"[Source: {c['source']}]\n{c['content']}" for c in chunks]
        )
        prompt = RAG_PROMPT.format(context=context_text, query=query)

        try:
            answer = config.llm_service.invoke(prompt)
        except Exception as e:
            answer = f"Error generating answer: {e}"

        return {
            "retrieved_chunks": chunks,
            "avg_relevance": avg_relevance,
            "rag_answer": answer,
            "sources": chunks,
            "guardrails_applied": ["confidence_threshold"],
        }
