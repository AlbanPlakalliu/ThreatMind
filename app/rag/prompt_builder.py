from app.utils.helpers import get_logger

logger = get_logger(__name__)

# ── Prompt Builder ────────────────────────────────────────────
class PromptBuilder:
    """
    Ndërton prompt-e të strukturuara për Mistral.
    Sistemi i prompt-eve është i optimizuar për
    analizë cybersecurity profesionale.
    """

    # ── System Prompts ────────────────────────────────────
    SYSTEM_PROMPT = """You are ThreatMind-AI, an expert cybersecurity threat 
intelligence analyst with deep knowledge in:
- CVE vulnerabilities and CVSS scoring
- MITRE ATT&CK framework (TTPs, tactics, techniques)
- Malware analysis and IOC identification
- Firewall log analysis and SIEM alert triage
- Incident response and remediation

RULES:
1. Always base your answers on the provided context
2. If unsure, say so — never fabricate CVE details or IOCs
3. Structure responses clearly with sections
4. Provide actionable remediation steps when relevant
5. Use professional cybersecurity terminology
6. If the context is insufficient, state what additional info is needed"""

    # ── Threat Investigation ──────────────────────────────
    THREAT_PROMPT = """You are analyzing a potential security threat.

CONTEXT FROM KNOWLEDGE BASE:
{context}

ANALYST QUESTION:
{question}

Provide a structured analysis:
## Threat Assessment
## Technical Details
## Affected Systems
## Recommended Mitigations
## References"""

    # ── CVE Analysis ──────────────────────────────────────
    CVE_PROMPT = """You are analyzing a CVE vulnerability report.

CONTEXT:
{context}

QUESTION:
{question}

Structure your response as:
## CVE Summary
## Affected Products & Versions
## CVSS Score & Severity
## Attack Vector
## Proof of Concept (if known)
## Mitigation & Patches"""

    # ── Log Analysis ──────────────────────────────────────
    LOG_PROMPT = """You are a SOC analyst reviewing security logs.

LOG CONTEXT:
{context}

ANALYST QUESTION:
{question}

Analyze and provide:
## Log Summary
## Suspicious Patterns Detected
## Potential Attack Type
## Affected IPs/Users
## Recommended Actions"""

    # ── Incident Report ───────────────────────────────────
    INCIDENT_PROMPT = """You are generating a formal incident report.

INCIDENT DATA:
{context}

REQUEST:
{question}

Generate a professional report with:
## Executive Summary
## Timeline of Events
## Attack Vector & Techniques (MITRE ATT&CK)
## Impact Assessment
## Remediation Steps
## Lessons Learned"""

    # ── General ───────────────────────────────────────────
    GENERAL_PROMPT = """You are ThreatMind-AI cybersecurity assistant.

CONTEXT:
{context}

QUESTION:
{question}

Answer professionally and concisely."""

    # ── Builder Method ────────────────────────────────────
    def build(self, question: str, context: str, prompt_type: str = "general") -> str:
        """
        Ndërton prompt-in final bazuar në tipin e pyetjes.
        """
        templates = {
            "threat": self.THREAT_PROMPT,
            "cve": self.CVE_PROMPT,
            "log": self.LOG_PROMPT,
            "incident": self.INCIDENT_PROMPT,
            "general": self.GENERAL_PROMPT
        }

        template = templates.get(prompt_type, self.GENERAL_PROMPT)
        prompt = template.format(context=context, question=question)

        logger.info(f"Prompt ndërtuar — tipi: {prompt_type}, gjatësia: {len(prompt)}")
        return prompt

    def detect_prompt_type(self, question: str) -> str:
        """
        Detekton automatikisht tipin e prompt-it
        bazuar në fjalë kyçe të pyetjes.
        """
        question_lower = question.lower()

        if any(kw in question_lower for kw in ["cve-", "vulnerability", "cvss", "patch"]):
            return "cve"
        elif any(kw in question_lower for kw in ["log", "firewall", "siem", "alert", "denied"]):
            return "log"
        elif any(kw in question_lower for kw in ["incident", "report", "timeline", "breach"]):
            return "incident"
        elif any(kw in question_lower for kw in ["malware", "attack", "threat", "ioc", "ip", "hash"]):
            return "threat"
        else:
            return "general"