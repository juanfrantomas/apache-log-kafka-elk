"""
Configuration module.

Reads environment variables and provides a single source of truth for runtime settings.
"""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AppConfig:
    kafka_bootstrap: str
    group_id: str

    topic_in: str
    topic_enriched: str
    topic_alerts: str
    topic_dlq: str

    alert_threshold: int
    service_default: str

    auto_offset_reset: str = "earliest"

    @staticmethod
    def from_env() -> "AppConfig":
        return AppConfig(
            kafka_bootstrap=os.getenv("KAFKA_BOOTSTRAP", "kafka:29092"),
            group_id=os.getenv("GROUP_ID", "apache-stream-processor"),
            topic_in=os.getenv("TOPIC_IN", "apache_access_raw"),
            topic_enriched=os.getenv("TOPIC_ENRICHED", "apache_access_enriched"),
            topic_alerts=os.getenv("TOPIC_ALERTS", "apache_access_alerts"),
            topic_dlq=os.getenv("TOPIC_DLQ", "apache_access_dlq"),
            alert_threshold=int(os.getenv("ALERT_THRESHOLD", "60")),
            service_default=os.getenv("SERVICE_DEFAULT", "unknown"),
        )