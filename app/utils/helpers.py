import os
import hashlib
import logging
from pathlib import Path
from datetime import datetime
from app.config.settings import settings

# ── Logger ────────────────────────────────────────────────────
def get_logger(name: str) -> logging.Logger:
    """Kthen logger të konfiguruar për çdo modul."""
    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(settings.LOG_LEVEL)

        # Format
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # Console handler
        console = logging.StreamHandler()
        console.setFormatter(formatter)
        logger.addHandler(console)

        # File handler
        log_path = Path(settings.LOG_FILE)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# ── File Utilities ────────────────────────────────────────────
def is_allowed_file(filename: str) -> bool:
    """Kontrollon nëse extensioni i skedarit është i lejuar."""
    ext = Path(filename).suffix.lower()
    return ext in settings.ALLOWED_EXTENSIONS


def get_file_hash(file_path: str) -> str:
    """Gjeneron SHA256 hash të skedarit."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def get_file_size_mb(file_path: str) -> float:
    """Kthen madhësinë e skedarit në MB."""
    size_bytes = os.path.getsize(file_path)
    return round(size_bytes / (1024 * 1024), 2)


def ensure_uploads_dir() -> str:
    """Krijon folderin uploads nëse nuk ekziston."""
    Path(settings.UPLOADS_DIR).mkdir(parents=True, exist_ok=True)
    return settings.UPLOADS_DIR


# ── Text Utilities ────────────────────────────────────────────
def clean_text(text: str) -> str:
    """Pastron tekstin nga karaktere të panevojshme."""
    text = text.replace("\x00", "")
    text = " ".join(text.split())
    return text.strip()


def truncate_text(text: str, max_chars: int = 500) -> str:
    """Shkurton tekstin për preview."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "..."


# ── Timestamp ─────────────────────────────────────────────────
def get_timestamp() -> str:
    """Kthen timestamp aktual të formatuar."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")