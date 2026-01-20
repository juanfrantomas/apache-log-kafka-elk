# Arquitectura del Stream Processor

## Visión General
El `stream-processor` es un servicio de procesamiento de streams en tiempo real que consume eventos de logs de Apache desde Kafka, los parsea, enriquece con detección de amenazas y los reenvía a topics apropiados.

## Componentes Principales

### 1. Configuración (`config.py`)
- Usa variables de entorno para configuración.
- Proporciona una fuente única de verdad para settings runtime.

### 2. Modelos (`models.py`)
- `DetectionResult`: Resultado de la detección (score, razones, severidad, flag malicioso).
- `EnrichedEvent`: Evento normalizado con todos los campos parseados y enriquecidos.

### 3. Cliente Kafka (`kafka_client.py`)
- Wrapper alrededor de `confluent-kafka` para consumer/producer.
- Maneja polling, producción JSON y errores.

### 4. Procesador Core (`processor.py`)
- Orquesta el flujo: consume -> parsea -> detecta -> produce.
- Maneja errores enviando al topic DLQ.

### 5. Parsers (`parsers/`)
- `apache_combined.py`: Parser regex para formato Apache combined.

### 6. Detección (`detection/`)
- `rules.py`: Definiciones de patrones para SQLi, XSS, traversal, etc.
- `scorer.py`: Motor de scoring con heurísticas.

### 7. Utilidades (`utils/`)
- `time.py`: Parsing de timestamps Apache.
- `url.py`: Splitting de path/query.

## Flujo de Datos
1. **Entrada**: JSON de Filebeat con `message` (log Apache) y `service`.
2. **Parsing**: Extrae campos del log usando regex.
3. **Enriquecimiento**: Normaliza timestamps, split path/query.
4. **Detección**: Aplica reglas y calcula score.
5. **Salida a Kafka**: Produce a `apache_access_enriched` siempre, `apache_access_alerts` si malicioso, `apache_access_dlq` en errores.
6. **Indexación en Elasticsearch**: Logstash consume de `apache_access_enriched` y `apache_access_alerts`, transforma los datos y los envía a índices de Elasticsearch para visualización en Kibana.

## Topics de Kafka Utilizados
- `apache_access_raw`: Topic de entrada con eventos JSON de Filebeat (logs crudos de Apache).
- `apache_access_enriched`: Topic de salida con eventos normalizados, enriquecidos y con detección aplicada.
- `apache_access_alerts`: Topic para eventos marcados como maliciosos (score >= ALERT_THRESHOLD).
- `apache_access_dlq`: Dead Letter Queue para mensajes que fallan en parsing o procesamiento.