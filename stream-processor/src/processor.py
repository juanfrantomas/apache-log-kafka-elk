"""
Stream processor core.

Responsibilities:
- Read Filebeat event JSON from Kafka
- Extract Apache access log line from 'message'
- Parse and normalize into enriched model
- Run detection/scoring
- Route to enriched/alerts, or DLQ on parse errors
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, Optional

from src.config import AppConfig
from src.kafka_client import KafkaIO
from src.models import EnrichedEvent
from src.parsers.apache_combined import parse_apache_combined, ApacheCombinedParseError
from src.utils.time import apache_ts_to_iso_and_ms, now_iso_utc
from src.utils.url import split_path_query
from src.detection.scorer import detect

logger = logging.getLogger("processor")


class StreamProcessor:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.kafka = KafkaIO(
            bootstrap=config.kafka_bootstrap,
            group_id=config.group_id,
            topic_in=config.topic_in,
            auto_offset_reset=config.auto_offset_reset,
        )

    def run_forever(self) -> None:
        logger.info(
            "Consuming %s -> %s/%s (dlq=%s)",
            self.config.topic_in,
            self.config.topic_enriched,
            self.config.topic_alerts,
            self.config.topic_dlq,
        )

        try:
            while True:
                msg = self.kafka.poll(1.0)
                if msg is None:
                    continue

                raw = msg.value()
                if raw is None:
                    continue

                try:
                    filebeat_event = json.loads(raw.decode("utf-8"))
                    enriched = self._build_enriched(filebeat_event)
                    key = f"{enriched.service}|{enriched.client_ip}".encode("utf-8")

                    self.kafka.produce_json(self.config.topic_enriched, key, enriched.to_dict())

                    if enriched.malicious:
                        self.kafka.produce_json(self.config.topic_alerts, key, enriched.to_dict())

                except Exception as e:
                    self._send_to_dlq(error=str(e), raw_value=raw)

        except KeyboardInterrupt:
            logger.info("Shutdown requested (KeyboardInterrupt).")
        finally:
            self.kafka.close()

    def _send_to_dlq(self, error: str, raw_value: bytes) -> None:
        payload = {
            "@timestamp": now_iso_utc(),
            "error": error,
            "raw": raw_value.decode("utf-8", errors="replace"),
        }
        self.kafka.produce_json(self.config.topic_dlq, b"dlq", payload)

    def _build_enriched(self, filebeat_event: Dict[str, Any]) -> EnrichedEvent:
        """
        Transforms a Filebeat event into an EnrichedEvent.

        Expected Filebeat input:
          - 'message' contains Apache combined log line
          - 'service' set by filebeat.inputs.fields
        """
        msg = filebeat_event.get("message")
        if not isinstance(msg, str):
            raise ValueError("missing_or_invalid_message")

        service = filebeat_event.get("service") or self.config.service_default
        host = self._extract_host(filebeat_event)

        try:
            parsed = parse_apache_combined(msg)
        except ApacheCombinedParseError as e:
            raise ValueError(str(e))

        ts_iso, ts_ms = apache_ts_to_iso_and_ms(parsed.ts_raw)
        path, query = split_path_query(parsed.request_target)

        det = detect(
            path=path,
            query=query,
            user_agent=parsed.user_agent or "",
            status=parsed.status,
            alert_threshold=self.config.alert_threshold,
        )

        return EnrichedEvent(
            service=service,
            host=host,
            client_ip=parsed.client_ip,
            timestamp_iso=ts_iso,
            timestamp_ms=ts_ms,
            method=parsed.method,
            path=path,
            query=query,
            status=parsed.status,
            bytes_sent=parsed.bytes_sent,
            referer=parsed.referer,
            user_agent=parsed.user_agent,
            raw=msg,
            malicious=det.malicious,
            severity=det.severity,
            score=det.score,
            reasons=det.reasons,
        )

    @staticmethod
    def _extract_host(filebeat_event: Dict[str, Any]) -> Optional[str]:
        host_obj = filebeat_event.get("host") or {}
        agent_obj = filebeat_event.get("agent") or {}
        return host_obj.get("hostname") or agent_obj.get("name")