# API Reference

## Módulos Principales

### config.py
- `AppConfig.from_env() -> AppConfig`: Crea configuración desde env vars.

### models.py
- `DetectionResult`: Dataclass con score, reasons, severity, malicious.
- `EnrichedEvent.to_dict() -> Dict`: Convierte a dict JSON-serializable.

### kafka_client.py
- `KafkaIO`: Clase para interactuar con Kafka.
  - `__init__(bootstrap, group_id, topic_in, auto_offset_reset)`
  - `poll(timeout_s) -> Message | None`
  - `produce_json(topic, key, payload)`
  - `close()`

### processor.py
- `StreamProcessor`: Clase principal.
  - `__init__(config)`
  - `run_forever()`: Loop principal.
  - `_build_enriched(filebeat_event) -> EnrichedEvent`

### parsers/apache_combined.py
- `parse_apache_combined(line) -> ApacheCombinedParsed`: Parsea log line.
- `ApacheCombinedParseError`: Excepción en parsing.

### detection/scorer.py
- `detect(path, query, user_agent, status, alert_threshold) -> DetectionResult`

### utils/time.py
- `now_iso_utc() -> str`: Timestamp actual en ISO UTC.
- `apache_ts_to_iso_and_ms(ts_str) -> Tuple[str, int]`: Parsea timestamp Apache.

### utils/url.py
- `split_path_query(request_target) -> Tuple[str, Optional[str]]`: Split path y query.

## Formatos de Datos

### Entrada (Filebeat Event)
```json
{
  "message": "192.168.1.1 - - [17/Jan/2026:14:29:52 +0000] \"GET / HTTP/1.1\" 200 1024 \"-\" \"Mozilla/5.0\"",
  "service": "web"
}
```

### Salida (Enriched Event)
```json
{
  "service": "web",
  "client_ip": "192.168.1.1",
  "@timestamp": "2026-01-17T14:29:52Z",
  "timestamp_ms": 1737124192000,
  "method": "GET",
  "path": "/",
  "status": 200,
  "bytes": 1024,
  "malicious": false,
  "severity": "none",
  "score": 0,
  "reasons": []
}
```