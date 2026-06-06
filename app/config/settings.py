from pydantic_settings import BaseSettings
from pathlib import Path

# Root directory e projektit
BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    # ── Aplikacioni ──────────────────────────────────────
    APP_NAME: str = "ThreatMind-AI"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "AI-Powered Cybersecurity Threat Intelligence Assistant"
    DEBUG: bool = True

    # ── Ollama / LLM ─────────────────────────────────────
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "mistral"
    OLLAMA_TEMPERATURE: float = 0.1
    OLLAMA_TIMEOUT: int = 120

    # ── ChromaDB / Vector Store ───────────────────────────
    CHROMA_DB_PATH: str = str(BASE_DIR / "chroma_db")
    CHROMA_COLLECTION_NAME: str = "threatmind_knowledge"

    # ── Ingestion ─────────────────────────────────────────
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 100
    MAX_RETRIEVAL_DOCS: int = 10

    # ── Uploads ───────────────────────────────────────────
    UPLOADS_DIR: str = str(BASE_DIR / "uploads")
    ALLOWED_EXTENSIONS: list = [".pdf", ".txt", ".log", ".json"]
    MAX_FILE_SIZE_MB: int = 50

    # ── API Keys (nga .env) ───────────────────────────────
    VIRUSTOTAL_API_KEY: str = ""
    SHODAN_API_KEY: str = ""
    # ── Database ──────────────────────────────────────────────────
    DATABASE_URL: str = ""

    # ── Logging ───────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = str(BASE_DIR / "logs" / "app.log")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

# Instanca globale — importohet nga çdo skedar tjetër
settings = Settings()