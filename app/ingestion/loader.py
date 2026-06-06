from pathlib import Path
from pypdf import PdfReader
from app.config.settings import settings
from app.utils.helpers import get_logger, clean_text, is_allowed_file

logger = get_logger(__name__)

# ── Document Loader ───────────────────────────────────────────
class DocumentLoader:
    """Ngarkon dokumente nga disk — PDF, TXT, LOG, JSON."""

    def load(self, file_path: str) -> dict:
        """
        Ngarkon një skedar dhe kthen:
        {
            "content": "teksti i plotë",
            "metadata": { emri, tipi, madhësia, faqet }
        }
        """
        path = Path(file_path)

        if not path.exists():
            logger.error(f"Skedari nuk u gjet: {file_path}")
            raise FileNotFoundError(f"Skedari nuk ekziston: {file_path}")

        if not is_allowed_file(path.name):
            logger.error(f"Extension i palejuar: {path.suffix}")
            raise ValueError(f"Extension i palejuar: {path.suffix}")

        ext = path.suffix.lower()

        if ext == ".pdf":
            return self._load_pdf(path)
        elif ext in [".txt", ".log", ".json"]:
            return self._load_text(path)
        else:
            raise ValueError(f"Tipi i panjohur: {ext}")

    # ── PDF ───────────────────────────────────────────────
    def _load_pdf(self, path: Path) -> dict:
        logger.info(f"Duke ngarkuar PDF: {path.name}")
        reader = PdfReader(str(path))
        pages = []

        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            text = clean_text(text)
            if text:
                pages.append(text)

        full_content = "\n\n".join(pages)
        logger.info(f"PDF ngarkuar — {len(reader.pages)} faqe, {len(full_content)} karaktere")

        return {
            "content": full_content,
            "metadata": {
                "filename": path.name,
                "file_type": "pdf",
                "file_path": str(path),
                "pages": len(reader.pages),
                "characters": len(full_content)
            }
        }

    # ── TXT / LOG / JSON ──────────────────────────────────
    def _load_text(self, path: Path) -> dict:
        logger.info(f"Duke ngarkuar {path.suffix}: {path.name}")

        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        content = clean_text(content)
        logger.info(f"Skedari ngarkuar — {len(content)} karaktere")

        return {
            "content": content,
            "metadata": {
                "filename": path.name,
                "file_type": path.suffix.lstrip("."),
                "file_path": str(path),
                "pages": 1,
                "characters": len(content)
            }
        }