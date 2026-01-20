# Apache Kafka ELK Stack with Real-Time Log Processing

[![Docker](https://img.shields.io/badge/Docker-Compose-blue)](https://docs.docker.com/compose/)
[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://www.python.org/)
[![Kafka](https://img.shields.io/badge/Apache_Kafka-3.x-red)](https://kafka.apache.org/)
[![Elasticsearch](https://img.shields.io/badge/Elasticsearch-9.x-green)](https://www.elastic.co/elasticsearch/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

Un stack completo de procesamiento de logs en tiempo real usando Apache Kafka, Elasticsearch y Kibana (ELK), con un procesador de streams personalizado en Python para análisis de seguridad en logs de Apache.

## 📋 Descripción

Este proyecto implementa un pipeline de logs moderno y escalable:

- **Filebeat** recolecta logs de Apache de múltiples servicios/sites.
- **Kafka** actúa como buffer y mensajería en tiempo real.
- **Stream Processor** (Python) parsea, enriquece y detecta amenazas en logs.
- **Logstash** indexa eventos en Elasticsearch.
- **Kibana** proporciona dashboards para visualización y análisis.

Ideal para monitoreo de seguridad web, detección de intrusiones y análisis de logs a gran escala.

## 🏗️ Arquitectura

![Arquitectura del Sistema](docs/apache-kafka-elk-arquitectura.jpg)

### Flujo de Datos:
1. **Ingestión**: Filebeat lee logs de Apache y los envía a Kafka con metadatos (service, timestamp).
2. **Procesamiento**: Stream Processor consume de Kafka, parsea logs, aplica reglas de detección de amenazas y reenvía eventos enriquecidos.
3. **Indexación**: Logstash consume eventos y los indexa en Elasticsearch.
4. **Visualización**: Kibana muestra dashboards para investigación y alertas de seguridad.

Para más detalles técnicos, ver [Arquitectura del Stream Processor](stream-processor/docs/architecture.md).

### Componentes Principales:
- **Filebeat**: Recolector de logs ligero.
- **Kafka**: Broker de mensajes con topics para raw, enriched, alerts y DLQ.
- **Stream Processor**: Servicio Python con parsing regex, detección MVP (SQLi, XSS, etc.) y scoring.
- **Logstash**: Transformador e indexador.
- **Elasticsearch**: Motor de búsqueda y almacenamiento.
- **Kibana**: Interfaz de visualización.

### Topics de Kafka
- `apache_access_raw`: Logs crudos enviados por Filebeat.
- `apache_access_enriched`: Eventos normalizados y enriquecidos por el Stream Processor.
- `apache_access_alerts`: Eventos detectados como potencialmente maliciosos.
- `apache_access_dlq`: Dead Letter Queue (DLQ) para mensajes que no pudieron procesarse (errores de parsing, payloads inválidos). DLQ es un patrón para aislar mensajes fallidos sin bloquear el flujo principal.

## 🚀 Inicio Rápido

### Prerrequisitos
- Docker y Docker Compose instalados.
- Puertos libres: 9092 (Kafka), 9200 (Elasticsearch), 5601 (Kibana), 5066 (Filebeat HTTP).

### Instalación y Ejecución
1. **Clona el repositorio**:
   ```bash
   git clone https://github.com/tu-usuario/apache-kafka-elk.git
   cd apache-kafka-elk
   ```

2. **Levanta el stack**:
   ```bash
   docker-compose up -d
   ```

3. **Crea topics en Kafka** (después de que Kafka esté listo):
   ```bash
   docker-compose exec kafka kafka-topics.sh --create --topic apache_access_raw --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
   docker-compose exec kafka kafka-topics.sh --create --topic apache_access_enriched --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
   docker-compose exec kafka kafka-topics.sh --create --topic apache_access_alerts --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
   docker-compose exec kafka kafka-topics.sh --create --topic apache_access_dlq --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1
   ```

4. **Verifica servicios**:
   - Kafka: `docker-compose logs kafka`
   - Elasticsearch: `curl http://localhost:9200`
   - Kibana: Abre http://localhost:5601
   - Stream Processor: `docker-compose logs stream-processor`

## 📊 Dashboards de Ejemplo

### Dashboard de Investigación
![Kibana Investigation Dashboard](docs/kibana-investigation-dashboard.png)

Muestra métricas generales: requests por hora, status codes, top IPs, etc.

### Dashboard de Seguridad
![Kibana Security Dashboard](docs/kibana-security-dashboard.png)

Enfocado en alertas: scores de malicia, tipos de ataques detectados, IPs sospechosas.

## 🛠️ Desarrollo y Configuración

### Estructura del Proyecto
```
apache-kafka-elk/
├── docker-compose.yml          # Definición de servicios
├── docs/                       # Imágenes y documentación
├── filebeat/                   # Config Filebeat (inputs, output Kafka)
├── logstash/                   # Config Logstash (pipeline, indexación ES)
├── stream-processor/           # Procesador Python
│   ├── src/                    # Código fuente
│   ├── tests/                  # Tests unitarios
│   ├── Dockerfile              # Imagen del procesador
│   └── requirements.txt        # Dependencias Python
└── README.md                   # Este archivo
```

### Configuración Avanzada
- **Filebeat**: Edita `filebeat/filebeat.yml` para añadir más inputs o campos.
- **Stream Processor**: Variables de entorno en `docker-compose.yml` (umbral de alertas, topics).
- **Logstash**: Pipeline en `logstash/pipeline/logstash.conf`.
- **Elasticsearch/Kibana**: Configuraciones en `docker-compose.yml`.

### Tests
Ejecuta tests del stream-processor:
```bash
cd stream-processor
pytest tests/
```

## 🔍 Uso y Monitoreo

### Enviar Logs de Prueba
Simula logs enviando a Kafka:
```bash
echo '{"message": "127.0.0.1 - - [17/Jan/2026:14:29:53 +0100] \"GET / HTTP/1.1\" 200 9478 \"-\" \"Mozilla/5.0\"", "service": "test"}' | docker-compose exec -T kafka kafka-console-producer.sh --topic apache_access_raw --bootstrap-server localhost:9092
```

### Consultar Datos en Elasticsearch
```bash
# Logs enriquecidos
curl -s "http://localhost:9200/apache_access_logs-*/_search?size=5&pretty"

# Alertas
curl -s "http://localhost:9200/apache_access_alerts-*/_search?size=5&pretty"
```

### Logs de Servicios
```bash
docker-compose logs -f stream-processor  # Procesador Python
docker-compose logs -f logstash          # Indexación
docker-compose logs -f filebeat          # Ingestión
```

## 🤝 Contribución

1. Fork el proyecto.
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`).
3. Commit tus cambios (`git commit -am 'Añade nueva funcionalidad'`).
4. Push a la rama (`git push origin feature/nueva-funcionalidad`).
5. Abre un Pull Request.

## 🙏 Agradecimientos

- Apache Kafka, Elasticsearch, Kibana por sus poderosas herramientas.
- Comunidad open-source por inspiración y contribuciones.
- Mi profesor [Ignacio Pérez](https://www.linkedin.com/in/ignacio-perez-torres-a077244/) por su enseñanza en la asignatura de Análisis y Diseño de Sistemas en Tiempo Real.

---

¡Si encuentras issues o tienes ideas, abre un issue en GitHub! Gracias por usar y contribuir a este proyecto.