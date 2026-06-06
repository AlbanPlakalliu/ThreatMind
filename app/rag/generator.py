from langchain_ollama import OllamaLLM
from app.config.settings import settings
from app.utils.helpers import get_logger, get_timestamp
from langchain_community.llms import Ollama

logger = get_logger(__name__)

# ── Answer Generator ──────────────────────────────────────────
class AnswerGenerator:
    """
    Dërgon prompt-in te Mistral përmes Ollama
    dhe kthen përgjigjen e strukturuar.
    """

    def __init__(self):
        logger.info(f"Duke inicializuar LLM: {settings.OLLAMA_MODEL}")
        self.llm = OllamaLLM(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_MODEL,
            temperature=settings.OLLAMA_TEMPERATURE,
            timeout=settings.OLLAMA_TIMEOUT
        )
        logger.info("LLM inicializuar me sukses")

    def generate(self, prompt: str) -> dict:
        """
        Gjeneron përgjigje nga Mistral.
        Kthen përgjigjen + metadata.
        """
        logger.info(f"Duke gjeneruar përgjigje — prompt: {len(prompt)} karaktere")

        try:
            response = self.llm.invoke(prompt)

            result = {
                "answer": response,
                "model": settings.OLLAMA_MODEL,
                "timestamp": get_timestamp(),
                "prompt_length": len(prompt),
                "answer_length": len(response),
                "status": "success"
            }

            logger.info(f"Përgjigja u gjenerua — {len(response)} karaktere")
            return result

        except Exception as e:
            logger.error(f"Gabim gjatë gjenerimit: {str(e)}")
            return {
                "answer": f"Error generating response: {str(e)}",
                "model": settings.OLLAMA_MODEL,
                "timestamp": get_timestamp(),
                "status": "error",
                "error": str(e)
            }

    def generate_stream(self, prompt: str):
        """
        Gjeneron përgjigje në stream — token pas tokeni.
        Përdoret për UI real-time.
        """
        logger.info("Duke gjeneruar përgjigje në stream")

        try:
            for chunk in self.llm.stream(prompt):
                yield chunk
        except Exception as e:
            logger.error(f"Gabim gjatë stream: {str(e)}")
            yield f"Error: {str(e)}"