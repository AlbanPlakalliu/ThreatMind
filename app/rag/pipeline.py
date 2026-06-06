from app.rag.retriever import DocumentRetriever
from app.rag.generator import AnswerGenerator
from app.rag.prompt_builder import PromptBuilder
from app.ingestion.loader import DocumentLoader
from app.ingestion.chunker import DocumentChunker
from app.ingestion.parser import DocumentParser
from app.vectorstore.vector_db import VectorDatabase
from app.utils.helpers import get_logger, get_timestamp

logger = get_logger(__name__)

# ── RAG Pipeline ──────────────────────────────────────────────
class RAGPipeline:
    """
    Pipeline kryesore e ThreatMind-AI.
    Lidh: Ingestion → Embedding → Retrieval → Generation
    """

    def __init__(self):
        # Ingestion
        self.loader = DocumentLoader()
        self.parser = DocumentParser()
        self.chunker = DocumentChunker()

        # Vector Store
        self.vector_db = VectorDatabase()

        # RAG
        self.retriever = DocumentRetriever()
        self.prompt_builder = PromptBuilder()
        self.generator = AnswerGenerator()

        logger.info("RAG Pipeline inicializuar me sukses")

    # ── Ingestion ─────────────────────────────────────────
    def ingest_document(self, file_path: str) -> dict:
        """
        Ingeston një dokument të ri në knowledge base.
        Load → Parse → Chunk → Embed → Store
        """
        logger.info(f"Duke ingestionuar: {file_path}")

        try:
            # 1. Load
            document = self.loader.load(file_path)

            # 2. Parse
            document = self.parser.parse(document)

            # 3. Chunk
            chunks = self.chunker.chunk(document)

            if not chunks:
                return {
                    "status": "error",
                    "message": "Dokumenti është bosh ose nuk u lexua",
                    "filename": document["metadata"]["filename"]
                }

            # 4. Embed + Store
            added = self.vector_db.add_chunks(chunks)

            logger.info(
                f"Ingestion kompletuar — "
                f"{document['metadata']['filename']} → "
                f"{added} chunks"
            )

            return {
                "status": "success",
                "filename": document["metadata"]["filename"],
                "doc_type": document["metadata"]["doc_type"],
                "chunks_added": added,
                "timestamp": get_timestamp()
            }

        except Exception as e:
            logger.error(f"Gabim gjatë ingestion: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "timestamp": get_timestamp()
            }

    # ── Query ─────────────────────────────────────────────
    def query(self, question: str) -> dict:
        """
        Përgjigjet pyetjes së analistit.
        Retrieve → Build Prompt → Generate
        """
        logger.info(f"Query: '{question[:80]}'")

        try:
            # 1. Retrieve kontekstin relevant
            context = self.retriever.retrieve_as_context(question)

            # 2. Detekto tipin e prompt-it
            prompt_type = self.prompt_builder.detect_prompt_type(question)

            # 3. Ndërto prompt-in
            prompt = self.prompt_builder.build(
                question=question,
                context=context,
                prompt_type=prompt_type
            )

            # 4. Gjenero përgjigjen
            result = self.generator.generate(prompt)

            # 5. Shto metadata shtesë
            result["question"] = question
            result["prompt_type"] = prompt_type
            result["context_length"] = len(context)

            return result

        except Exception as e:
            logger.error(f"Gabim gjatë query: {str(e)}")
            return {
                "status": "error",
                "question": question,
                "answer": f"Error: {str(e)}",
                "timestamp": get_timestamp()
            }

    def query_stream(self, question: str):
        """Përgjigje në stream për UI real-time."""
        context = self.retriever.retrieve_as_context(question)
        prompt_type = self.prompt_builder.detect_prompt_type(question)
        prompt = self.prompt_builder.build(
            question=question,
            context=context,
            prompt_type=prompt_type
        )
        for chunk in self.generator.generate_stream(prompt):
            yield chunk

    # ── Stats ─────────────────────────────────────────────
    def get_stats(self) -> dict:
        """Kthen statistika të sistemit."""