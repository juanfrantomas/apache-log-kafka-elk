"""
Domain models used across the pipeline.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class DetectionResult:
    score: int
    reasons: List[str]
    severity: str
    malicious: bool


@dataclass(frozen=True)
class EnrichedEvent:
    service: str
    host: Optional[str]
    client_ip: str

    timestamp_iso: str
    timestamp_ms: int

    method: str
    path: str
    query: Optional[str]

    status: int
    bytes_sent: int
    referer: Optional[str]
    user_agent: Optional[str]

    raw: str

    malicious: bool
    severity: str
    score: int
    reasons: List[str]

    def to_dict(self) -> Dict[str, Any]:
        """
        Converts to a JSON-serializable dict, with field names aligned to the data model.
        """
        return {
            "service": self.service,
            "host": self.host,
            "client_ip": self.client_ip,
            "@timestamp": self.timestamp_iso,
            "timestamp_ms": self.timestamp_ms,
            "method": self.method,
            "path": self.path,
            "query": self.query,
            "status": self.status,
            "bytes": self.bytes_sent,
            "referer": self.referer,
            "user_agent": self.user_agent,
            "raw": self.raw,
            "malicious": self.malicious,
            "severity": self.severity,
            "score": self.score,
            "reasons": self.reasons,
        }