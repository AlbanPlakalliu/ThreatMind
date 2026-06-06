from app.vectorstore.vector_db import VectorDatabase
from app.config.settings import settings
from app.utils.helpers import get_logger

logger = get_logger(__name__)

# ── Retriever ─────────────────────────────────────────────────
class DocumentRetriever:
    """
    Kërkon dokumentet më relevante nga ChromaDB
    për një pyetje të dhënë.
    """

    def __init__(self):
        self.vector_db = VectorDatabase()
        logger.info("Retriever inicializuar")

    def retrieve(self, query: str, k: int = None) -> list[dict]:
        """
        Kërkon top-k dokumentet më relevante.
        Kthen listë me content, metadata dhe score.
        """
        if k is None:
            k = settings.MAX_RETRIEVAL_DOCS

        logger.info(f"Duke kërkuar: '{query[:80]}...' — top {k} rezultate")

        results = self.vector_db.search(query=query, k=k)

        if not results:
            logger.warning("Asnjë dokument relevant u gjet në knowledge base")
            return []

        # Filtro rezultate me score shumë të ulët
        filtered = [r for r in results if r["relevance_score"] > 0.1]

        logger.info(
            f"U gjetën {len(filtered)} dokumente relevante "
            f"(nga {len(results)} totale)"
        )

        return filtered

    def retrieve_as_context(self, query: str, k: int = None) -> str:
        """
        Kërkon dhe kthen kontekstin si tekst të formatuar
        gati për t'u dërguar te LLM.
        """
        results = self.retrieve(query=query, k=k)

        if not results:
            return "No relevant documents found in the knowledge base."

        context_parts = []
        for i, result in enumerate(results, 1):
            filename = result["metadata"].get("filename", "unknown")
            doc_type = result["metadata"].get("doc_type", "document")
            score = result["relevance_score"]

            context_parts.append(
                f"[Source {i}: {filename} | Type: {doc_type} | "
                f"Relevance: {score}]\n{result['content']}"
            )

        context = "\n\n---\n\n".join(context_parts)
        logger.info(f"Konteksti u ndërtua — {len(context)} karaktere")
        return context

    def get_stats(self) -> dict:
        """Kthen statistika të knowledge base."""
        return self.vector_db.get_collection_stats()