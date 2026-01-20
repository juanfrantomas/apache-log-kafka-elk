# Configuración de Logstash

## Rol en la Arquitectura
Logstash actúa como puente entre Kafka y Elasticsearch. Consume eventos enriquecidos y de alertas desde los topics de Kafka, los transforma si es necesario, y los indexa en Elasticsearch para que puedan ser visualizados y analizados en Kibana.

## Topics Consumidos
- `apache_access_enriched`: Eventos normalizados de logs Apache (todos los accesos válidos).
- `apache_access_alerts`: Eventos marcados como potencialmente maliciosos (score >= ALERT_THRESHOLD).

## Pipeline de Logstash (`logstash/pipeline/logstash.conf`)
Un pipeline básico para consumir de Kafka y enviar a Elasticsearch:

```
input {
  kafka {
    bootstrap_servers => "${KAFKA_BOOTSTRAP_SERVERS}"
    topics => ["apache_access_enriched", "apache_access_alerts"]
    group_id => "logstash-apache"
    auto_offset_reset => "earliest"
    codec => json
  }
}

filter {
  # Opcional: Transformaciones adicionales, como agregar campos o modificar timestamps
  date {
    match => ["@timestamp", "ISO8601"]
    target => "@timestamp"
  }
}

output {
  if [malicious] == true {
    elasticsearch {
      hosts => ["${ELASTICSEARCH_HOSTS}"]
      index => "apache_access_alerts-%{+YYYY.MM.dd}"
      document_id => "%{client_ip}-%{timestamp_ms}"
    }
  } else {
    elasticsearch {
      hosts => ["${ELASTICSEARCH_HOSTS}"]
      index => "apache_access_logs-%{+YYYY.MM.dd}"
      document_id => "%{client_ip}-%{timestamp_ms}"
    }
  }
}
```

### Explicación:
- **Input**: Consume JSON de los topics especificados.
- **Filter**: Asegura que `@timestamp` esté en formato correcto para ES.
- **Output**: Indexa en índices separados para logs normales y alertas, usando `malicious` para decidir.

## Índices en Elasticsearch
- `apache_access_logs-YYYY.MM.dd`: Para eventos enriquecidos normales.
- `apache_access_alerts-YYYY.MM.dd`: Para alertas de seguridad.

Configura índices en Kibana para visualización.

## Troubleshooting
- Verifica logs de Logstash: `docker-compose logs logstash`
- Asegura que topics existan y tengan mensajes.
- Confirma conectividad a Elasticsearch (puerto 9200).