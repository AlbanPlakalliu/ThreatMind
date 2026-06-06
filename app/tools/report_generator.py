from app.rag.generator import AnswerGenerator
from app.tools.virustotal import VirusTotalClient
from app.utils.helpers import get_logger, get_timestamp
import re

logger = get_logger(__name__)

class IncidentReportGenerator:
    """
    Generates professional cybersecurity incident reports.
    Combines RAG context, VirusTotal lookups and Mistral AI.
    """

    def __init__(self):
        self.generator = AnswerGenerator()
        self.vt_client = VirusTotalClient()
        logger.info("IncidentReportGenerator initialized")

    def _extract_ips(self, text: str) -> list:
        """Extracts IP addresses from text."""
        pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        return list(set(re.findall(pattern, text)))

    def _extract_hashes(self, text: str) -> list:
        """Extracts MD5/SHA256 hashes from text."""
        pattern = r'\b[a-fA-F0-9]{32}\b|\b[a-fA-F0-9]{64}\b'
        return list(set(re.findall(pattern, text)))

    def _check_iocs(self, text: str) -> dict:
        """
        Automatically detects and checks IPs and hashes
        found in the incident description.
        """
        ioc_results = {"ips": [], "hashes": []}

        ips = self._extract_ips(text)
        for ip in ips[:5]:
            result = self.vt_client.check_ip(ip)
            ioc_results["ips"].append(result)
            logger.info(f"IP checked: {ip} -> {result.get('verdict')}")

        hashes = self._extract_hashes(text)
        for h in hashes[:3]:
            result = self.vt_client.check_hash(h)
            ioc_results["hashes"].append(result)
            logger.info(f"Hash checked: {h} -> {result.get('verdict')}")

        return ioc_results

    def generate(self, incident_data: dict) -> dict:
        """
        Generates a full incident report.

        incident_data:
        {
            "title": "Incident title",
            "description": "What happened",
            "affected_systems": "Which systems",
            "severity": "Critical/High/Medium/Low",
            "raw_logs": "Optional log data"
        }
        """
        logger.info(f"Generating report: {incident_data.get('title')}")

        # Combine all text for IOC extraction
        full_text = " ".join([
            incident_data.get("description", ""),
            incident_data.get("raw_logs", "")
        ])

        # Auto-check IPs and hashes found in text
        ioc_results = self._check_iocs(full_text)

        # Format IOC summary for prompt
        ioc_summary = self._format_ioc_summary(ioc_results)

        # Build prompt for Mistral
        prompt = f"""You are a senior cybersecurity incident responder.
Generate a professional incident report based on the following data.

INCIDENT TITLE: {incident_data.get('title', 'Unknown Incident')}
SEVERITY: {incident_data.get('severity', 'Unknown')}
AFFECTED SYSTEMS: {incident_data.get('affected_systems', 'Unknown')}

INCIDENT DESCRIPTION:
{incident_data.get('description', 'No description provided')}

RAW LOGS/EVIDENCE:
{incident_data.get('raw_logs', 'No logs provided')}

IOC ANALYSIS (VirusTotal Results):
{ioc_summary}

Generate a complete incident report with these exact sections:

## Executive Summary
(2-3 sentences summarizing the incident)

## Timeline of Events
(Chronological list of what happened)

## Attack Vector & Techniques
(MITRE ATT&CK techniques identified)

## Affected Systems & Impact
(What was compromised and business impact)

## IOC Indicators
(All malicious IPs, hashes, domains found)

## Remediation Steps
(Step by step actions to contain and recover)

## Lessons Learned
(What to improve to prevent recurrence)"""

        # Generate with Mistral
        result = self.generator.generate(prompt)

        return {
            "status": "success",
            "title": incident_data.get("title"),
            "severity": incident_data.get("severity"),
            "timestamp": get_timestamp(),
            "ioc_analysis": ioc_results,
            "report": result.get("answer", ""),
            "model": result.get("model")
        }

    def _format_ioc_summary(self, ioc_results: dict) -> str:
        """Formats IOC results for the prompt."""
        lines = []

        for ip_result in ioc_results.get("ips", []):
            if "error" not in ip_result:
                lines.append(
                    f"IP {ip_result.get('ip')}: {ip_result.get('verdict')} "
                    f"({ip_result.get('malicious_engines')} malicious engines, "
                    f"Owner: {ip_result.get('owner')})"
                )

        for hash_result in ioc_results.get("hashes", []):
            if "error" not in hash_result:
                lines.append(
                    f"Hash {hash_result.get('hash')}: {hash_result.get('verdict')} "
                    f"({hash_result.get('malicious_engines')} malicious engines, "
                    f"Threat: {hash_result.get('threat_label')})"
                )

        return "\n".join(lines) if lines else "No IOCs detected automatically"