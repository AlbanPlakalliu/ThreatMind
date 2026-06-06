from langchain_ollama import OllamaEmbeddings
from app.config.settings import settings
from app.utils.helpers import get_logger

logger = get_logger(__name__)

class DocumentEmbedder:
    def __init__(self):
        logger.info(f"Duke inicializuar embedder me model: {settings.OLLAMA_MODEL}")
        self.embeddings = OllamaEmbeddings(
            model=settings.OLLAMA_MODEL
        )
        logger.info("Embedder i inicializuar me sukses")

    def get_embeddings(self):
        return self.embeddings

    def embed_text(self, text: str) -> list[float]:
        vector = self.embeddings.embed_query(text)
        return vector