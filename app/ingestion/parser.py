import re
from app.utils.helpers import get_logger

logger = get_logger(__name__)

# ── Document Parser ───────────────────────────────────────────
class DocumentParser:
    """
    Pastron dhe përgatit tekstin e dokumentit.
    Heq noise-in, karakteret e padëshiruara,
    dhe identifikon tipin e dokumentit.
    """

    def parse(self, document: dict) -> dict:
        """
        Merr dokumentin nga loader,
        pastron content-in dhe kthen dokumentin e gatshëm.
        """
        content = document["content"]
        metadata = document["metadata"]
        file_type = metadata.get("file_type", "txt")

        logger.info(f"Duke parse-uar: {metadata.get('filename')}")

        # Pastrim bazë
        content = self._clean_basic(content)

        # Pastrim specifik sipas tipit
        if file_type == "pdf":
            content = self._clean_pdf(content)
        elif file_type == "log":
            content = self._clean_log(content)
        elif file_type == "json":
            content = self._clean_json(content)

        # Detekto tipin e dokumentit (CVE, playbook, log, etj)
        doc_type = self._detect_document_type(content)
        metadata["doc_type"] = doc_type

        logger.info(f"Parsed — tipi: {doc_type}, karaktere: {len(content)}")

        return {
            "content": content,
            "metadata": metadata
        }

    # ── Pastrime ──────────────────────────────────────────
    def _clean_basic(self, text: str) -> str:
        """Pastrim i përgjithshëm për të gjitha tipet."""
        # Hiq karaktere null
        text = text.replace("\x00", "")
        # Hiq whitespace të tepërt
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)
        # Hiq karaktere jo-printable
        text = re.sub(r'[^\x09\x0A\x0D\x20-\x7E\x80-\xFF]', '', text)
        return text.strip()

    def _clean_pdf(self, text: str) -> str:
        """Pastron artefakte tipike të PDF-ve."""
        # Hiq numrat e faqeve të vetmuara
        text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
        # Hiq headers/footers të përsëritura (linja < 4 fjalë)
        lines = text.split('\n')
        cleaned = [l for l in lines if len(l.split()) >= 3 or l.strip() == ""]
        return '\n'.join(cleaned)

    def _clean_log(self, text: str) -> str:
        """Normalizo formatin e log-eve."""
        # Normalize timestamp formatet e ndryshme
        text = re.sub(
            r'\d{4}[-/]\d{2}[-/]\d{2}[T ]\d{2}:\d{2}:\d{2}',
            '[TIMESTAMP]',
            text
        )
        return text

    def _clean_json(self, text: str) -> str:
        """Pastron JSON për lexueshmëri më të mirë."""
        text = re.sub(r'[{}\[\]"]', ' ', text)
        text = re.sub(r',\s*', '\n', text)
        return text

    # ── Detektim i tipit ──────────────────────────────────
    def _detect_document_type(self, text: str) -> str:
        """
        Identifikon automatikisht tipin e dokumentit
        bazuar në fjalë kyçe.
        """
        text_lower = text.lower()

        if re.search(r'cve-\d{4}-\d+', text_lower):
            return "cve_report"
        elif any(kw in text_lower for kw in ["attack pattern", "mitre", "ttp", "tactic", "technique"]):
            return "mitre_attack"
        elif any(kw in text_lower for kw in ["playbook", "incident response", "runbook"]):
            return "playbook"
        elif any(kw in text_lower for kw in ["firewall", "denied", "allowed", "src=", "dst="]):
            return "firewall_log"
        elif any(kw in text_lower for kw in ["alert", "siem", "detection", "triggered"]):
            return "siem_alert"
        elif any(kw in text_lower for kw in ["malware", "trojan", "ransomware", "virus"]):
            return "malware_report"
        else:
            return "general_document"