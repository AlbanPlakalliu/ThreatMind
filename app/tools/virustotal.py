import requests
import base64
from app.config.settings import settings
from app.utils.helpers import get_logger

logger = get_logger(__name__)

VT_BASE = "https://www.virustotal.com/api/v3"

class VirusTotalClient:
    def __init__(self):
        self.api_key = settings.VIRUSTOTAL_API_KEY
        self.headers = {"x-apikey": self.api_key}
        logger.info("VirusTotal client inicializuar")

    def check_ip(self, ip: str) -> dict:
        """Kontrollon nëse një IP është malicious."""
        logger.info(f"Duke kontrolluar IP: {ip}")
        try:
            r = requests.get(
                f"{VT_BASE}/ip_addresses/{ip}",
                headers=self.headers,
                timeout=10
            )
            if r.status_code != 200:
                return {"error": f"VirusTotal error: {r.status_code}"}

            data = r.json().get("data", {}).get("attributes", {})
            stats = data.get("last_analysis_stats", {})
            malicious = stats.get("malicious", 0)
            suspicious = stats.get("suspicious", 0)

            verdict = "🚨 MALICIOUS" if malicious > 3 else "⚠️ SUSPICIOUS" if suspicious > 2 else "✅ CLEAN"

            return {
                "ip": ip,
                "verdict": verdict,
                "malicious_engines": malicious,
                "suspicious_engines": suspicious,
                "clean_engines": stats.get("undetected", 0),
                "country": data.get("country", "unknown"),
                "owner": data.get("as_owner", "unknown"),
                "reputation": data.get("reputation", 0)
            }
        except Exception as e:
            logger.error(f"Gabim VirusTotal IP: {str(e)}")
            return {"error": str(e)}

    def check_hash(self, file_hash: str) -> dict:
        """Analizon një file hash."""
        logger.info(f"Duke kontrolluar hash: {file_hash}")
        try:
            r = requests.get(
                f"{VT_BASE}/files/{file_hash}",
                headers=self.headers,
                timeout=10
            )
            if r.status_code == 404:
                return {"error": "Hash not found in VirusTotal database"}
            if r.status_code != 200:
                return {"error": f"VirusTotal error: {r.status_code}"}

            data = r.json().get("data", {}).get("attributes", {})
            stats = data.get("last_analysis_stats", {})
            malicious = stats.get("malicious", 0)

            verdict = "🚨 MALICIOUS" if malicious > 5 else "⚠️ SUSPICIOUS" if malicious > 0 else "✅ CLEAN"

            return {
                "hash": file_hash,
                "verdict": verdict,
                "malicious_engines": malicious,
                "file_name": data.get("meaningful_name", "unknown"),
                "file_type": data.get("type_description", "unknown"),
                "file_size": data.get("size", 0),
                "tags": data.get("tags", []),
                "threat_label": data.get("popular_threat_classification", {}).get("suggested_threat_label", "unknown")
            }
        except Exception as e:
            logger.error(f"Gabim VirusTotal hash: {str(e)}")
            return {"error": str(e)}

    def check_url(self, url: str) -> dict:
        """Kontrollon nëse një URL është malicious."""
        logger.info(f"Duke kontrolluar URL: {url}")
        try:
            url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")
            r = requests.get(
                f"{VT_BASE}/urls/{url_id}",
                headers=self.headers,
                timeout=10
            )
            if r.status_code != 200:
                return {"error": f"VirusTotal error: {r.status_code}"}

            data = r.json().get("data", {}).get("attributes", {})
            stats = data.get("last_analysis_stats", {})
            malicious = stats.get("malicious", 0)

            verdict = "🚨 MALICIOUS" if malicious >= 3 else "⚠️ SUSPICIOUS" if malicious >= 1 else "✅ CLEAN"

            return {
                "url": url,
                "verdict": verdict,
                "malicious_engines": malicious,
                "categories": data.get("categories", {}),
                "reputation": data.get("reputation", 0)
            }
        except Exception as e:
            logger.error(f"Gabim VirusTotal URL: {str(e)}")
            return {"error": str(e)}