from abc import ABC, abstractmethod
import json
import os
from typing import Any, Dict


class OutputStrategy(ABC):
    @abstractmethod
    def send(self, payload: Dict[str, Any]):
        raise NotImplementedError


class ConsoleOutputStrategy(OutputStrategy):
    def send(self, payload: Dict[str, Any]):
        # Simple deterministic JSON output to console
        print(json.dumps(payload, ensure_ascii=False))


class KafkaOutputStrategy(OutputStrategy):
    def __init__(self, bootstrap_servers: str = "localhost:9092", topic: str = "apps"):
        # delayed import to avoid hard dependency at module import time
        from kafka import KafkaProducer

        self.topic = topic
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers.split(","),
            value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
        )

    def send(self, payload: Dict[str, Any]):
        # fire-and-forget; caller may flush/close if needed
        self.producer.send(self.topic, payload)


def build_strategy_from_config(cfg: Dict[str, Any]):
    mode = cfg.get("output", os.environ.get("OUTPUT_MODE", "console"))
    if mode == "kafka":
        kcfg = cfg.get("kafka", {})
        bootstrap = kcfg.get("bootstrap_servers", os.environ.get("KAFKA_BOOTSTRAP", "localhost:9092"))
        topic = kcfg.get("topic", os.environ.get("KAFKA_TOPIC", "apps"))
        return KafkaOutputStrategy(bootstrap_servers=bootstrap, topic=topic)
    # default
    return ConsoleOutputStrategy()
