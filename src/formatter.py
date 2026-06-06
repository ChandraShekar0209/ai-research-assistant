# src/formatter.py
# Structures raw agent conversation into clean JSON output

import re
import logging

logger = logging.getLogger(__name__)


def extract_credibility_score(conversation: list) -> float:
    """Extract credibility score from Critic's message"""

    for entry in conversation:
        if entry["agent"] == "Critic":
            # look for score pattern like 6/10 or 7/10
            match = re.search(r"(\d+(?:\.\d+)?)/10", entry["message"])
            if match:
                return float(match.group(1))
    return 5.0  # default if not found


def extract_verdict_fields(verdict_text: str) -> dict:
    """Parse structured verdict from Summariser"""

    fields = {
        "verdict": "",
        "credibility": "",
        "worth_implementing": "",
        "key_takeaway": "",
        "time_to_read": "",
        "difficulty": "",
        "summary": ""
    }

    patterns = {
        "verdict":            r"VERDICT:\s*(.+?)(?=\n[A-Z]|\Z)",
        "credibility":        r"CREDIBILITY:\s*(.+?)(?=\n[A-Z]|\Z)",
        "worth_implementing": r"WORTH IMPLEMENTING:\s*(.+?)(?=\n[A-Z]|\Z)",
        "key_takeaway":       r"KEY TAKEAWAY:\s*(.+?)(?=\n[A-Z]|\Z)",
        "time_to_read":       r"TIME TO READ FULL PAPER:\s*(.+?)(?=\n[A-Z]|\Z)",
        "difficulty":         r"DIFFICULTY:\s*(.+?)(?=\n[A-Z]|\Z)",
        "summary":            r"SUMMARY:\s*(.+?)(?=\n[A-Z]|\Z)",
    }

    for field, pattern in patterns.items():
        match = re.search(pattern, verdict_text, re.DOTALL | re.IGNORECASE)
        if match:
            fields[field] = match.group(1).strip()

    return fields


def format_results(
    conversation: list,
    verdict: str,
    paper_text: str,
    processing_time: float
) -> dict:
    """
    Format raw agent conversation into clean structured output
    """

    logger.info("Formatting analysis results")

    # extract messages by agent
    reader_msg    = next((e["message"] for e in conversation if e["agent"] == "Reader"), "")
    critic_msg    = next((e["message"] for e in conversation if e["agent"] == "Critic"), "")
    implementer_msg = next((e["message"] for e in conversation if e["agent"] == "Implementer"), "")

    # extract structured fields from verdict
    verdict_fields = extract_verdict_fields(verdict)

    # extract credibility score
    credibility_score = extract_credibility_score(conversation)

    # build clean output
    result = {
        "status": "success",
        "analysis": {
            "summary": {
                "what_reader_found": reader_msg[:1000] if reader_msg else "No summary available",
                "credibility_score": credibility_score,
                "verdict": verdict_fields.get("verdict", ""),
                "key_takeaway": verdict_fields.get("key_takeaway", ""),
                "overall_summary": verdict_fields.get("summary", ""),
            },
            "critique": {
                "critic_analysis": critic_msg[:1000] if critic_msg else "No critique available",
                "credibility": verdict_fields.get("credibility", ""),
                "worth_implementing": verdict_fields.get("worth_implementing", ""),
            },
            "implementation": {
                "implementer_notes": implementer_msg[:1000] if implementer_msg else "No implementation notes",
                "difficulty": verdict_fields.get("difficulty", ""),
                "time_to_read": verdict_fields.get("time_to_read", ""),
            },
            "final_verdict": verdict_fields
        },
        "agent_conversation": conversation,
        "metadata": {
            "total_messages": len(conversation),
            "processing_time_seconds": round(processing_time, 2),
            "paper_length_chars": len(paper_text),
            "agents_used": ["Reader", "Critic", "Implementer", "Summariser"]
        }
    }

    logger.info("Results formatted successfully")
    return result