"""
Detection and scoring engine (MVP).

Given normalized request attributes, it assigns:
- reasons (list of triggered rules),
- score (0-100),
- severity,
- malicious flag (score >= threshold).
"""

import re
from typing import List, Optional

from src.models import DetectionResult
from src.detection.rules import (
    SQLI_PATTERNS,
    XSS_PATTERNS,
    TRAVERSAL_PATTERNS,
    SENSITIVE_PATHS,
    SCANNER_UA,
)


def _match_any(patterns: List[str], value: str) -> bool:
    return any(re.search(p, value) for p in patterns)


def detect(path: str, query: Optional[str], user_agent: str, status: int, alert_threshold: int) -> DetectionResult:
    reasons: List[str] = []
    score = 0

    target = f"{path}?{query}" if query else path

    if _match_any(SQLI_PATTERNS, target):
        reasons.append("pattern:sqli")
        score += 60

    if _match_any(XSS_PATTERNS, target):
        reasons.append("pattern:xss")
        score += 55

    if _match_any(TRAVERSAL_PATTERNS, target):
        reasons.append("pattern:traversal_lfi")
        score += 70

    if any(path.lower() == p.lower() for p in SENSITIVE_PATHS):
        reasons.append("probe:sensitive_path")
        score += 40

    if _match_any(SCANNER_UA, user_agent or ""):
        reasons.append("ua:scanner")
        score += 50

    # Lightweight heuristics
    if status in (401, 403):
        reasons.append("status:auth_denied")
        score += 10

    if status == 404 and any(path.lower() == p.lower() for p in SENSITIVE_PATHS):
        reasons.append("status:404_sensitive")
        score += 15

    score = min(score, 100)

    malicious = score >= alert_threshold

    if score >= 80:
        severity = "high"
    elif score >= 60:
        severity = "medium"
    elif score >= 30:
        severity = "low"
    else:
        severity = "none"

    return DetectionResult(score=score, reasons=reasons, severity=severity, malicious=malicious)