from langchain_community.vectorstores import Chroma
from app.config.settings import settings
from app.embeddings.embedder import DocumentEmbedder
from app.utils.helpers import get_logger
from pathlib import Path

logger = get_logger(__name__)

# ── Vector Database ───────────────────────────────────────────
class VectorDatabase:
    """
    Menaxhon ChromaDB — ruan, kërkon dhe fshin vektorë.
    Të gjitha dokumentet ruhen lokalisht në chroma_db/
    """

    def __init__(self):
        self.embedder = DocumentEmbedder()
        self.db_path = settings.CHROMA_DB_PATH
        self.collection_name = settings.CHROMA_COLLECTION_NAME
        self._db = None

        # Krijo folderin nëse nuk ekziston
        Path(self.db_path).mkdir(parents=True, exist_ok=True)
        logger.info(f"VectorDB inicializuar — path: {self.db_path}")

    def get_db(self) -> Chroma:
        """Kthen instancën e ChromaDB — krijon nëse nuk ekziston."""
        if self._db is None:
            self._db = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embedder.get_embeddings(),
                persist_directory=self.db_path
            )
            logger.info(f"ChromaDB u lidh — koleksioni: {self.collection_name}")
        return self._db

    def add_chunks(self, chunks: list[dict]) -> int:
        """
        Shton chunks në ChromaDB.
        Kthen numrin e chunks të shtuar.
        """
        if not chunks:
            logger.warning("Asnjë chunk për të shtuar")
            return 0

        db = self.get_db()
        texts = [c["content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        db.add_texts(texts=texts, metadatas=metadatas)

        logger.info(f"U shtuan {len(chunks)} chunks në ChromaDB")
        return len(chunks)

    def search(self, query: str, k: int = None) -> list[dict]:
        """
        Kërkon dokumentet më relevante për query-n.
        Kthen listë me content + metadata + score.
        """
        if k is None:
            k = settings.MAX_RETRIEVAL_DOCS

        db = self.get_db()
        results = db.similarity_search_with_relevance_scores(query, k=k)

        formatted = []
        for doc, score in results:
            formatted.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "relevance_score": round(score, 4)
            })

        logger.info(f"Kërkimi ktheu {len(formatted)} rezultate për: '{query[:50]}'")
        return formatted

    def get_collection_stats(self) -> dict:
        """Kthen statistika të koleksionit."""
        db = self.get_db()
        count = db._collection.count()
        return {
            "collection_name": self.collection_name,
            "total_chunks": count,
            "db_path": self.db_path
        }

    def delete_by_filename(self, filename: str) -> int:
        """Fshin të gjitha chunks nga një skedar specifik."""
        db = self.get_db()
        results = db._collection.get(
            where={"filename": filename}
        )
        ids = results.get("ids", [])

        if ids:
            db._collection.delete(ids=ids)
            logger.info(f"U fshinë {len(ids)} chunks nga: {filename}")

        return len(ids)