# Apache Log Stream Processor (Kafka -> Python -> Kafka)

Este servicio consume eventos de `apache_access_raw` (producidos por Filebeat),
parsea `message` (Apache combined), normaliza el evento y aplica reglas MVP de detección
para producir:

- `apache_access_enriched`: evento JSON normalizado (siempre)
- `apache_access_alerts`: mismo evento, solo si `score >= ALERT_THRESHOLD`
- `apache_access_dlq`: mensajes que no se pueden parsear o payloads inválidos (DLQ - Dead Letter Queue, para aislar errores sin bloquear el flujo).

Los eventos enriquecidos y alertas son consumidos por Logstash para indexación en Elasticsearch y visualización en Kibana.

## Requisitos

- Kafka accesible desde el contenedor (en tu lab: `kafka:29092`)
- Topics creados:
  - apache_access_raw
  - apache_access_enriched
  - apache_access_alerts
  - apache_access_dlq

## Variables de entorno

| Variable | Por defecto | Descripción |
|---|---:|---|
| KAFKA_BOOTSTRAP | kafka:29092 | Bootstrap servers |
| GROUP_ID | apache-stream-processor | Consumer group |
| TOPIC_IN | apache_access_raw | Topic de entrada |
| TOPIC_ENRICHED | apache_access_enriched | Topic de salida enriquecida |
| TOPIC_ALERTS | apache_access_alerts | Topic de alertas |
| TOPIC_DLQ | apache_access_dlq | Topic de DLQ |
| ALERT_THRESHOLD | 60 | Umbral de alerta (0-100) |
| SERVICE_DEFAULT | unknown | Service por defecto si falta |
| LOG_LEVEL | INFO | Nivel de logging |

## Ejecución (Docker Compose)

1. Asegura que Kafka está arriba (desde el directorio raíz del proyecto: `docker-compose up -d kafka`).
2. Crea los topics necesarios (ejecuta estos comandos después de que Kafka esté listo):

   ```bash
   docker-compose exec kafka kafka-topics.sh --create --topic apache_access_raw --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
   docker-compose exec kafka kafka-topics.sh --create --topic apache_access_enriched --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
   docker-compose exec kafka kafka-topics.sh --create --topic apache_access_alerts --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
   docker-compose exec kafka kafka-topics.sh --create --topic apache_access_dlq --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
   ```

3. Levanta todos los servicios (incluyendo stream-processor): `docker-compose up`.

## Tests

Ejecuta los tests con pytest:

```bash
pip install -r requirements.txt
pytest tests/
```

Los tests cubren:
- Configuración
- Modelos de datos
- Parsing de logs
- Detección de amenazas
- Utilidades
- Procesador (integración mockeada)

## Documentación

- [Arquitectura](docs/architecture.md): Visión general de componentes y flujo de datos.
- [API Reference](docs/api.md): Documentación detallada de módulos y funciones.
- [Configuración de Logstash](../logstash/README.md): Detalles para consumir de Kafka e indexar en Elasticsearch.