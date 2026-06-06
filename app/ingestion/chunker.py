from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config.settings import settings
from app.utils.helpers import get_logger

logger = get_logger(__name__)

# ── Document Chunker ──────────────────────────────────────────
class DocumentChunker:
    """
    Ndan tekstin e gjatë në copa (chunks) të vogla.
    Çdo copë ka ~800 fjalë me 100 fjalë overlap mes tyre.
    """

    def __init__(self):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

    def chunk(self, document: dict) -> list[dict]:
        """
        Merr dokumentin nga loader dhe kthen listë chunks.
        Çdo chunk:
        {
            "content": "teksti i copës",
            "metadata": { ...metadata origjinale + chunk_index }
        }
        """
        content = document["content"]
        metadata = document["metadata"]

        if not content.strip():
            logger.warning(f"Dokument bosh: {metadata.get('filename', 'unknown')}")
            return []

        # Split
        raw_chunks = self.splitter.split_text(content)

        # Shto metadata për çdo chunk
        chunks = []
        for i, chunk_text in enumerate(raw_chunks):
            chunks.append({
                "content": chunk_text,
                "metadata": {
                    **metadata,
                    "chunk_index": i,
                    "chunk_total": len(raw_chunks),
                    "chunk_characters": len(chunk_text)
                }
            })

        logger.info(
            f"'{metadata.get('filename')}' u nda në "
            f"{len(chunks)} chunks — "
            f"mesatare {sum(len(c['content']) for c in chunks) // len(chunks)} karaktere/chunk"
        )

        return chunks