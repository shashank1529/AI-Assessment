import os
import logging
import chromadb
from app.abstractions.base_service import BaseService
from app.config import settings

logger = logging.getLogger(__name__)


class RAGService(BaseService):
    """Service managing ChromaDB vector store for document retrieval."""

    _instance: "RAGService | None" = None
    _collection = None
    _client = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def initialize(self):
        """Load documents into ChromaDB collection."""
        self._client = chromadb.Client()

        try:
            self._client.delete_collection("techcorp_docs")
        except Exception:
            pass

        self._collection = self._client.create_collection(
            name="techcorp_docs",
            metadata={"hnsw:space": "cosine"}
        )

        docs_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "documents")
        docs_dir = os.path.abspath(docs_dir)

        if not os.path.exists(docs_dir):
            logger.warning(f"Documents directory not found at {docs_dir}")
            return

        documents = []
        metadatas = []
        ids = []
        doc_id = 0

        for filename in os.listdir(docs_dir):
            if not filename.endswith(".txt"):
                continue
            filepath = os.path.join(docs_dir, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            chunks = self._split_into_chunks(content)
            for chunk_text in chunks:
                if chunk_text.strip():
                    documents.append(chunk_text.strip())
                    metadatas.append({"source": filename})
                    ids.append(f"doc_{doc_id}")
                    doc_id += 1

        if documents:
            self._collection.add(documents=documents, metadatas=metadatas, ids=ids)
            sources = set(m["source"] for m in metadatas)
            logger.info(f"RAG initialized: {len(documents)} chunks from {len(sources)} documents")

    def _split_into_chunks(self, text: str, max_chunk_size: int = 500) -> list[str]:
        """Split text into chunks by paragraphs, respecting max size."""
        paragraphs = text.split("\n\n")
        chunks = []
        current_chunk = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            if len(current_chunk) + len(para) + 2 > max_chunk_size and current_chunk:
                chunks.append(current_chunk)
                current_chunk = para
            else:
                current_chunk = current_chunk + "\n\n" + para if current_chunk else para

        if current_chunk:
            chunks.append(current_chunk)
        return chunks

    def retrieve(self, query: str, top_k: int = None) -> list[dict]:
        """Retrieve top-K relevant chunks. Returns list of {content, source, relevance_score}."""
        if self._collection is None:
            return []

        if top_k is None:
            top_k = settings.top_k_chunks

        try:
            results = self._collection.query(query_texts=[query], n_results=top_k)
        except Exception as e:
            logger.error(f"RAG retrieval error: {e}")
            return []

        chunks = []
        if results and results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                distance = results["distances"][0][i] if results["distances"] else 1.0
                similarity = 1.0 - (distance / 2.0)
                source = results["metadatas"][0][i].get("source", "unknown") if results["metadatas"] else "unknown"
                chunks.append({
                    "content": doc,
                    "source": source,
                    "relevance_score": round(similarity, 4),
                })
        return chunks
