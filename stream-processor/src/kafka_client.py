"""
Kafka client wrappers (Consumer/Producer) using confluent-kafka.

This isolates Kafka-specific configuration from business logic.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, Optional, Tuple

from confluent_kafka import Consumer, Producer, KafkaException, Message

logger = logging.getLogger("kafka_client")


class KafkaIO:
    def __init__(
        self,
        bootstrap: str,
        group_id: str,
        topic_in: str,
        auto_offset_reset: str = "earliest",
    ) -> None:
        self._consumer = Consumer(
            {
                "bootstrap.servers": bootstrap,
                "group.id": group_id,
                "auto.offset.reset": auto_offset_reset,
                "enable.auto.commit": True,
            }
        )
        self._producer = Producer({"bootstrap.servers": bootstrap})
        self._topic_in = topic_in
        self._consumer.subscribe([topic_in])

    def poll(self, timeout_s: float = 1.0) -> Optional[Message]:
        msg = self._consumer.poll(timeout_s)
        if msg is None:
            self._producer.poll(0)
            return None

        if msg.error():
            raise KafkaException(msg.error())

        return msg

    def produce_json(self, topic: str, key: bytes, payload: Dict[str, Any]) -> None:
        value = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._producer.produce(topic, key=key, value=value, callback=self._delivery_report)
        self._producer.poll(0)

    def close(self) -> None:
        self._consumer.close()
        self._producer.flush(10)

    @staticmethod
    def _delivery_report(err, msg) -> None:
        if err is not None:
            logger.error("DELIVERY_FAILED: %s", err)