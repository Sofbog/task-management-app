# ЛЕКЦІЯ: Моніторинг та логування в мікросервісній архітектурі

**Тривалість:** 45-60 хвилин
**Тема:** Система спостережуваності (Observability) на прикладі Task Management App

---

## ЗМІСТ

1. [Вступ: Навіщо потрібна спостережуваність?](#1-вступ-навіщо-потрібна-спостережуваність)
2. [Три стовпи спостережуваності](#2-три-стовпи-спостережуваності)
3. [ELK Stack: Централізоване логування](#3-elk-stack-централізоване-логування)
4. [Prometheus + Grafana: Метрики](#4-prometheus--grafana-метрики)
5. [Як все працює разом](#5-як-все-працює-разом)
6. [Практичні приклади](#6-практичні-приклади)
7. [Контрольні питання](#7-контрольні-питання)

---

## 1. Вступ: Навіщо потрібна спостережуваність?

### 1.1 Проблема мікросервісів

У моноліті все просто — один застосунок, один лог-файл:

```
┌─────────────────────────┐
│       МОНОЛІТ           │
│  ┌───────────────────┐  │
│  │  application.log  │  │  ← Один файл, все зрозуміло
│  └───────────────────┘  │
└─────────────────────────┘
```

У мікросервісній архітектурі — **хаос**:

```
┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│ Frontend │  │ Backend  │  │ Database │  │  Nginx   │
│  logs    │  │  logs    │  │  logs    │  │  logs    │
└──────────┘  └──────────┘  └──────────┘  └──────────┘
     │             │             │             │
     └─────────────┴─────────────┴─────────────┘
                         │
                    ??? Де шукати помилку ???
```

### 1.2 Типові питання DevOps/SRE

- "Чому сайт працює повільно?"
- "Коли почалися проблеми?"
- "Який сервіс викликає помилки?"
- "Скільки запитів обробляємо за секунду?"
- "Чи достатньо ресурсів серверу?"

**Без системи спостережуваності відповісти на ці питання НЕМОЖЛИВО!**

---

## 2. Три стовпи спостережуваності

```
┌─────────────────────────────────────────────────────────────────┐
│                    OBSERVABILITY (Спостережуваність)            │
├─────────────────────┬─────────────────────┬─────────────────────┤
│       LOGS          │       METRICS       │       TRACES        │
│      (Логи)         │      (Метрики)      │    (Трасування)     │
├─────────────────────┼─────────────────────┼─────────────────────┤
│ ЩО сталося?         │ СКІЛЬКИ/ЯК ШВИДКО?  │ ДЕ проблема?        │
├─────────────────────┼─────────────────────┼─────────────────────┤
│ • Текстові записи   │ • Числові значення  │ • Шлях запиту       │
│ • Події, помилки    │ • CPU, RAM, RPS     │ • Між сервісами     │
│ • Деталі контексту  │ • Latency, Errors   │ • Час на кожному    │
├─────────────────────┼─────────────────────┼─────────────────────┤
│    ELK Stack        │ Prometheus+Grafana  │   Jaeger/Zipkin     │
│ (Filebeat+Logstash+ │                     │   (не в цьому       │
│  Elasticsearch+     │                     │    проєкті)         │
│  Kibana)            │                     │                     │
└─────────────────────┴─────────────────────┴─────────────────────┘
```

### У нашому проєкті реалізовано:

| Стовп | Технології | Призначення |
|-------|------------|-------------|
| **Логи** | Filebeat → Logstash → Elasticsearch → Kibana | Централізований збір та аналіз логів |
| **Метрики** | Prometheus → Grafana | Збір числових показників та візуалізація |

---

## 3. ELK Stack: Централізоване логування

### 3.1 Загальна архітектура

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           ELK + Beats Stack                              │
│                                                                          │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐             │
│  │ Backend  │   │ Frontend │   │  Nginx   │   │ Database │             │
│  │ Container│   │ Container│   │ Container│   │ Container│             │
│  └────┬─────┘   └────┬─────┘   └────┬─────┘   └────┬─────┘             │
│       │              │              │              │                     │
│       │    Docker зберігає логи у JSON форматі     │                     │
│       │         /var/lib/docker/containers/        │                     │
│       └──────────────┴──────────────┴──────────────┘                     │
│                              │                                           │
│                              ▼                                           │
│                    ┌──────────────────┐                                 │
│                    │     FILEBEAT     │  ← Збирач логів                 │
│                    │  (Log Shipper)   │                                 │
│                    └────────┬─────────┘                                 │
│                             │ TCP :5044                                 │
│                             ▼                                           │
│                    ┌──────────────────┐                                 │
│                    │     LOGSTASH     │  ← Процесор логів               │
│                    │  (Log Pipeline)  │                                 │
│                    └────────┬─────────┘                                 │
│                             │ HTTP :9200                                │
│                             ▼                                           │
│                    ┌──────────────────┐                                 │
│                    │  ELASTICSEARCH   │  ← Сховище + Пошук              │
│                    │ (Search Engine)  │                                 │
│                    └────────┬─────────┘                                 │
│                             │                                           │
│                             ▼                                           │
│                    ┌──────────────────┐                                 │
│                    │      KIBANA      │  ← Візуалізація                 │
│                    │   (Dashboard)    │                                 │
│                    └──────────────────┘                                 │
│                             │                                           │
│                         :5601                                           │
│                             ▼                                           │
│                    ┌──────────────────┐                                 │
│                    │   Користувач     │                                 │
│                    │   (Браузер)      │                                 │
│                    └──────────────────┘                                 │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.2 FILEBEAT — Збирач логів

**Що це?** Легковісний агент для збору та пересилання логів.

**Чому Filebeat, а не читати файли напряму?**
- Мінімальне споживання ресурсів (~10-15 MB RAM)
- Гарантована доставка (зберігає позицію читання)
- Автоматичне виявлення нових контейнерів
- Збагачення метаданими Docker

#### Конфігурація Filebeat

```yaml
# filebeat/filebeat.yml

# ===== ВХІДНІ ДАНІ (Inputs) =====
filebeat.inputs:
  - type: container                    # Тип: контейнерні логи
    paths:
      - '/var/lib/docker/containers/*/*.log'  # Шлях до логів Docker

    # Парсинг JSON-логів Docker
    json.keys_under_root: true         # JSON-ключі на верхньому рівні
    json.add_error_key: false          # Не додавати ключ помилки парсингу
    json.ignore_decoding_error: true   # Ігнорувати помилки декодування
    json.message_key: message          # Поле з основним повідомленням

# ===== ПРОЦЕСОРИ (Processors) =====
processors:
  - add_host_metadata: ~               # Додати інформацію про хост

  - add_docker_metadata:               # Додати метадані Docker
      host: "unix:///var/run/docker.sock"  # Сокет Docker
      match_source: true               # Зіставляти з джерелом
      match_source_index: 4            # Індекс в шляху файлу

# ===== ВИХІД (Output) =====
output.logstash:
  hosts: ["logstash:5044"]             # Адреса Logstash

# ===== ЛОГУВАННЯ =====
logging.level: info                    # Рівень логування Filebeat
```

#### Пояснення ключових параметрів:

| Параметр | Значення | Пояснення |
|----------|----------|-----------|
| `type: container` | container | Спеціальний тип для Docker контейнерів |
| `json.keys_under_root` | true | JSON-поля піднімаються на верхній рівень документа |
| `json.add_error_key` | false | Не створювати поле `error` при помилках парсингу |
| `json.ignore_decoding_error` | true | Продовжувати роботу при помилках декодування JSON |
| `json.message_key` | message | Вказує, яке поле містить основне повідомлення |
| `add_docker_metadata` | - | Додає інформацію про контейнер (ім'я, image, labels) |

#### Що додає Filebeat до кожного лог-запису?

```json
{
  "message": "User logged in: admin",
  "container": {
    "id": "abc123...",
    "name": "task_backend",
    "image": {
      "name": "task_management_backend"
    }
  },
  "host": {
    "name": "docker-host",
    "os": {
      "platform": "linux"
    }
  },
  "@timestamp": "2024-01-15T10:30:45.123Z"
}
```

### 3.3 LOGSTASH — Конвеєр обробки логів

**Що це?** Серверний процесор даних з можливістю трансформації.

**Навіщо потрібен Logstash?**
- Парсинг складних форматів (regex, grok)
- Фільтрація та збагачення даних
- Маршрутизація до різних сховищ
- Буферизація при піковому навантаженні

#### Архітектура Logstash Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                      LOGSTASH PIPELINE                          │
│                                                                  │
│   ┌─────────┐      ┌─────────┐      ┌─────────┐                │
│   │  INPUT  │ ───► │ FILTER  │ ───► │ OUTPUT  │                │
│   └─────────┘      └─────────┘      └─────────┘                │
│                                                                  │
│   • beats          • grok           • elasticsearch             │
│   • tcp            • mutate         • stdout                    │
│   • http           • date           • file                      │
│   • file           • geoip          • kafka                     │
└─────────────────────────────────────────────────────────────────┘
```

#### Конфігурація Logstash

```ruby
# logstash/logstash.conf

# ===== INPUT: Звідки отримувати дані =====
input {
  beats {
    port => 5044                # Порт для Filebeat
  }
}

# ===== FILTER: Як обробляти дані =====
filter {
  # 1. Парсинг JSON з поля message (якщо це JSON)
  if [message] =~ /^\{.*\}$/ {
    json {
      source => "message"
      target => "parsed"
    }
  }

  # 2. Парсинг Nginx access logs
  if [container][name] =~ /nginx/ {
    grok {
      match => {
        "message" => '%{IPORHOST:client_ip} - - \[%{HTTPDATE:timestamp}\] "%{WORD:method} %{URIPATHPARAM:request} HTTP/%{NUMBER:http_version}" %{NUMBER:status} %{NUMBER:bytes}'
      }
    }

    # Конвертація типів
    mutate {
      convert => {
        "status" => "integer"
        "bytes" => "integer"
      }
    }
  }

  # 3. Визначення рівня логу
  if [message] =~ /ERROR|CRITICAL|FATAL/ {
    mutate {
      add_field => { "log_level" => "error" }
    }
  } else if [message] =~ /WARN/ {
    mutate {
      add_field => { "log_level" => "warning" }
    }
  } else {
    mutate {
      add_field => { "log_level" => "info" }
    }
  }

  # 4. Додавання тегу сервісу
  if [container][name] {
    mutate {
      add_field => { "service" => "%{[container][name]}" }
    }
  }
}

# ===== OUTPUT: Куди відправляти дані =====
output {
  elasticsearch {
    hosts => ["http://elasticsearch:9200"]
    index => "logs-%{+YYYY.MM.dd}"      # Індекс по даті
  }

  # Для налагодження: вивід у консоль
  # stdout { codec => rubydebug }
}
```

#### Приклад трансформації логу

**Вхід (raw log від Nginx):**
```
192.168.1.1 - - [15/Jan/2024:10:30:45 +0000] "GET /api/tasks HTTP/1.1" 200 1234
```

**Вихід (після Logstash):**
```json
{
  "@timestamp": "2024-01-15T10:30:45.000Z",
  "client_ip": "192.168.1.1",
  "method": "GET",
  "request": "/api/tasks",
  "http_version": "1.1",
  "status": 200,
  "bytes": 1234,
  "service": "task_nginx",
  "log_level": "info"
}
```

#### Grok Patterns — розбір тексту

Grok — це бібліотека регулярних виразів з іменованими патернами:

| Pattern | Опис | Приклад |
|---------|------|---------|
| `%{IP:field}` | IP адреса | 192.168.1.1 |
| `%{WORD:field}` | Слово | GET, POST |
| `%{NUMBER:field}` | Число | 200, 1234 |
| `%{HTTPDATE:field}` | HTTP дата | 15/Jan/2024:10:30:45 +0000 |
| `%{URIPATHPARAM:field}` | URI шлях | /api/tasks?id=1 |
| `%{GREEDYDATA:field}` | Все інше | будь-який текст |

### 3.4 ELASTICSEARCH — Сховище та пошуковий движок

**Що це?** Розподілена пошукова система на базі Apache Lucene.

**Ключові особливості:**
- Горизонтальне масштабування (шардінг)
- Повнотекстовий пошук
- Агрегації та аналітика
- RESTful API

#### Базові концепції Elasticsearch

```
┌─────────────────────────────────────────────────────────────────┐
│                    ELASTICSEARCH CONCEPTS                        │
│                                                                  │
│  Cluster     ─── Група вузлів (nodes)                           │
│     │                                                            │
│     └── Node ─── Один сервер Elasticsearch                      │
│            │                                                     │
│            └── Index ─── "База даних" (logs-2024.01.15)         │
│                   │                                              │
│                   └── Shard ─── Частина індексу                 │
│                          │      (для розподілу навантаження)     │
│                          │                                       │
│                          └── Document ─── Один запис (лог)      │
│                                                                  │
│  Аналогія з SQL:                                                │
│  • Index    ≈ Database                                          │
│  • Type     ≈ Table (deprecated в ES 7+)                        │
│  • Document ≈ Row                                               │
│  • Field    ≈ Column                                            │
└─────────────────────────────────────────────────────────────────┘
```

#### Структура даних в Elasticsearch

```
┌─────────────────────────────────────────────────────────────────┐
│                      ELASTICSEARCH                               │
├─────────────────────────────────────────────────────────────────┤
│  Cluster: task-management-logs                                  │
│  ├── Index: logs-2024.01.15                                     │
│  │   ├── Shard 0 (Primary)   ← Частина даних                   │
│  │   │   ├── Document 1: {"message": "User login...", ...}     │
│  │   │   ├── Document 2: {"message": "Task created...", ...}   │
│  │   │   └── ...                                                │
│  │   ├── Shard 0 (Replica)   ← Копія для надійності           │
│  │   ├── Shard 1 (Primary)                                      │
│  │   └── Shard 1 (Replica)                                      │
│  │                                                              │
│  ├── Index: logs-2024.01.14                                     │
│  └── Index: logs-2024.01.13                                     │
└─────────────────────────────────────────────────────────────────┘
```

#### Приклади запитів до Elasticsearch

```bash
# 1. Перевірка здоров'я кластера
curl -X GET "localhost:9200/_cluster/health?pretty"

# 2. Список всіх індексів
curl -X GET "localhost:9200/_cat/indices?v"

# 3. Пошук всіх помилок за останню годину
curl -X GET "localhost:9200/logs-*/_search" -H 'Content-Type: application/json' -d'
{
  "query": {
    "bool": {
      "must": [
        { "match": { "log_level": "error" } }
      ],
      "filter": [
        { "range": { "@timestamp": { "gte": "now-1h" } } }
      ]
    }
  }
}'

# 4. Агрегація: кількість запитів по статус-кодах
curl -X GET "localhost:9200/logs-*/_search" -H 'Content-Type: application/json' -d'
{
  "size": 0,
  "aggs": {
    "status_codes": {
      "terms": { "field": "status" }
    }
  }
}'

# 5. Пошук логів конкретного контейнера
curl -X GET "localhost:9200/logs-*/_search?q=container.name:task_backend"

# 6. Підрахунок документів в індексі
curl -X GET "localhost:9200/logs-2024.01.15/_count"
```

### 3.5 KIBANA — Візуалізація та аналіз

**Що це?** Веб-інтерфейс для візуалізації даних з Elasticsearch.

**Можливості:**
- Інтерактивний пошук логів (Discover)
- Створення візуалізацій (Visualize)
- Побудова дашбордів (Dashboard)
- Налаштування алертів (Alerting)

#### Основні розділи Kibana

| Розділ | Призначення | Використання |
|--------|-------------|--------------|
| **Discover** | Пошук та перегляд логів у реальному часі | Дебаг, розслідування інцидентів |
| **Visualize** | Створення графіків, діаграм, таблиць | Побудова окремих візуалізацій |
| **Dashboard** | Об'єднання візуалізацій на одному екрані | Моніторинг в реальному часі |
| **Dev Tools** | Консоль для запитів до Elasticsearch | Тестування запитів |
| **Stack Management** | Налаштування індексів, ролей, просторів | Адміністрування |

#### Kibana Query Language (KQL)

```
# Пошук по конкретному сервісу
service: "task_backend"

# Пошук помилок
log_level: "error"

# Комбінований пошук
service: "task_backend" AND log_level: "error"

# Пошук по тексту повідомлення
message: "connection timeout"

# Виключення
NOT service: "nginx"

# Діапазон значень
status >= 400 AND status < 500

# Wildcard пошук
message: "user*login"
```

#### Приклад Dashboard в Kibana

```
┌─────────────────────────────────────────────────────────────────────┐
│                    TASK MANAGEMENT - LOGS DASHBOARD                  │
├─────────────────────────────────────────────────────────────────────┤
│  Time Range: [Last 24 hours ▼]        [Refresh ↻]                   │
├─────────────────────────────┬───────────────────────────────────────┤
│  📊 Logs by Service         │  📈 Error Rate Over Time              │
│  ┌─────────────────────┐    │  ┌─────────────────────────────────┐ │
│  │ backend    ████ 45% │    │  │     ╱╲                          │ │
│  │ nginx      ███  30% │    │  │    ╱  ╲    ╱╲                   │ │
│  │ frontend   ██   15% │    │  │___╱    ╲__╱  ╲___________       │ │
│  │ database   █    10% │    │  │ 00:00   06:00   12:00   18:00   │ │
│  └─────────────────────┘    │  └─────────────────────────────────┘ │
├─────────────────────────────┼───────────────────────────────────────┤
│  🔴 Recent Errors           │  📊 HTTP Status Codes                 │
│  ┌─────────────────────┐    │  ┌─────────────────────────────────┐ │
│  │ 10:30 DB connection │    │  │  200 ██████████████████ 85%     │ │
│  │ 10:25 Auth failed   │    │  │  404 ███                  8%     │ │
│  │ 10:20 Timeout error │    │  │  500 ██                   5%     │ │
│  │ 10:15 Parse error   │    │  │  401 █                    2%     │ │
│  └─────────────────────┘    │  └─────────────────────────────────┘ │
├─────────────────────────────┴───────────────────────────────────────┤
│  📜 Live Log Stream (Discover)                                       │
│  ┌─────────────────────────────────────────────────────────────────┐│
│  │ 10:30:45 [backend]  INFO  Task created: id=123                  ││
│  │ 10:30:44 [nginx]    INFO  GET /api/tasks 200 45ms               ││
│  │ 10:30:43 [backend]  INFO  User authenticated: user=admin        ││
│  │ 10:30:42 [nginx]    INFO  POST /api/login 200 120ms             ││
│  └─────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────┘
```

---

## 4. Prometheus + Grafana: Метрики

### 4.1 Загальна архітектура

```
┌─────────────────────────────────────────────────────────────────────┐
│                    METRICS STACK                                     │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                     ЗАСТОСУНКИ                                │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │   │
│  │  │   Backend    │  │   Frontend   │  │    Nginx     │        │   │
│  │  │   :5000      │  │    :3000     │  │     :80      │        │   │
│  │  │  /metrics ◄──┼──┼──────────────┼──┼───────────── │        │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘        │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                              ▲                                       │
│                              │ HTTP GET /metrics (кожні 15 сек)     │
│                              │ (Pull model)                          │
│                    ┌─────────┴─────────┐                            │
│                    │    PROMETHEUS     │                            │
│                    │     :9090         │                            │
│                    │  ┌─────────────┐  │                            │
│                    │  │  Time-Series│  │ ← Зберігання метрик        │
│                    │  │  Database   │  │                            │
│                    │  └─────────────┘  │                            │
│                    │  ┌─────────────┐  │                            │
│                    │  │   PromQL    │  │ ← Мова запитів             │
│                    │  └─────────────┘  │                            │
│                    │  ┌─────────────┐  │                            │
│                    │  │  Alerting   │  │ ← Правила алертів          │
│                    │  └─────────────┘  │                            │
│                    └─────────┬─────────┘                            │
│                              │                                       │
│                              ▼                                       │
│                    ┌──────────────────┐                             │
│                    │     GRAFANA      │                             │
│                    │      :3033       │                             │
│                    │  ┌─────────────┐ │                             │
│                    │  │ Dashboards  │ │ ← Візуалізація              │
│                    │  └─────────────┘ │                             │
│                    └──────────────────┘                             │
│                              │                                       │
│                          :3033                                       │
│                              ▼                                       │
│                    ┌──────────────────┐                             │
│                    │   Користувач     │                             │
│                    └──────────────────┘                             │
└─────────────────────────────────────────────────────────────────────┘
```

### 4.2 PROMETHEUS — Збір метрик

**Що це?** Time-series база даних для метрик з власною мовою запитів.

**Ключова особливість: Pull Model**

```
┌────────────────────────────────────────────────────────────────┐
│                      PUSH vs PULL                               │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│   PUSH Model (Graphite, InfluxDB):                             │
│   ┌─────────┐                    ┌─────────────┐               │
│   │   App   │ ──── push ────►    │   Server    │               │
│   └─────────┘                    └─────────────┘               │
│   Застосунок сам відправляє метрики                            │
│   ❌ Проблема: Server не знає, чи App живий                    │
│                                                                 │
│   PULL Model (Prometheus):                                      │
│   ┌─────────┐                    ┌─────────────┐               │
│   │   App   │ ◄─── pull ────     │ Prometheus  │               │
│   │/metrics │                    └─────────────┘               │
│   └─────────┘                                                  │
│   Prometheus сам забирає метрики                               │
│   ✅ Якщо /metrics недоступний — сервіс "мертвий"              │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

#### Переваги Pull Model:

1. **Виявлення недоступності** — якщо сервіс не відповідає, Prometheus це знає
2. **Контроль навантаження** — Prometheus контролює частоту запитів
3. **Простіша конфігурація** — сервіси не потребують знання про Prometheus
4. **Легке тестування** — можна відкрити /metrics у браузері

#### Конфігурація Prometheus

```yaml
# prometheus/prometheus.yml

global:
  scrape_interval: 15s        # Як часто збирати метрики (за замовчуванням)
  evaluation_interval: 15s    # Як часто оцінювати правила алертів
  scrape_timeout: 10s         # Таймаут для scrape запитів

# ===== ДЖЕРЕЛА МЕТРИК (Scrape Configs) =====
scrape_configs:
  # Backend Flask API
  - job_name: 'backend'
    static_configs:
      - targets: ['backend:5000']
    metrics_path: /metrics    # Endpoint для метрик
    scrape_interval: 10s      # Частіше для важливого сервісу

  # Frontend (якщо експортує метрики)
  - job_name: 'frontend'
    static_configs:
      - targets: ['frontend:3000']

  # Prometheus сам себе моніторить
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  # Node Exporter (системні метрики)
  - job_name: 'node'
    static_configs:
      - targets: ['node-exporter:9100']

# ===== ПРАВИЛА АЛЕРТІВ =====
alerting:
  alertmanagers:
    - static_configs:
        - targets: ['alertmanager:9093']

rule_files:
  - 'alerts/*.yml'
```

#### Як Flask експортує метрики?

```python
# backend/app/__init__.py
from flask import Flask
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

# Автоматично експортуються:
# - flask_http_request_total (кількість запитів)
# - flask_http_request_duration_seconds (час відповіді)
# - flask_http_request_exceptions_total (помилки)

# Кастомні метрики:
@metrics.counter('tasks_created_total', 'Total tasks created')
def create_task():
    # логіка створення задачі
    pass
```

#### Формат метрик Prometheus (OpenMetrics)

```
# HELP flask_http_request_total Total number of HTTP requests
# TYPE flask_http_request_total counter
flask_http_request_total{method="GET",endpoint="/tasks",status="200"} 1523
flask_http_request_total{method="POST",endpoint="/tasks",status="201"} 89
flask_http_request_total{method="GET",endpoint="/tasks",status="500"} 12

# HELP flask_http_request_duration_seconds HTTP request duration in seconds
# TYPE flask_http_request_duration_seconds histogram
flask_http_request_duration_seconds_bucket{le="0.01"} 850
flask_http_request_duration_seconds_bucket{le="0.05"} 1200
flask_http_request_duration_seconds_bucket{le="0.1"} 1400
flask_http_request_duration_seconds_bucket{le="+Inf"} 1523
flask_http_request_duration_seconds_sum 45.67
flask_http_request_duration_seconds_count 1523

# HELP process_cpu_seconds_total Total user and system CPU time
# TYPE process_cpu_seconds_total counter
process_cpu_seconds_total 123.45
```

### 4.3 Типи метрик у Prometheus

| Тип | Опис | Приклад | Використання |
|-----|------|---------|--------------|
| **Counter** | Завжди зростає (лічильник) | Кількість запитів, помилок | `rate()`, `increase()` |
| **Gauge** | Може зростати/зменшуватись | CPU %, активні з'єднання, температура | Пряме значення |
| **Histogram** | Розподіл значень по bucket'ах | Час відповіді, розмір відповіді | `histogram_quantile()` |
| **Summary** | Квантилі (percentiles) | p50, p90, p99 latency | Пряме значення квантилів |

#### Детальніше про Histogram

```
                    Histogram Buckets

    Запити │                              ┌───┐
           │                         ┌───┐│   │
           │                    ┌───┐│   ││   │
           │               ┌───┐│   ││   ││   │
           │          ┌───┐│   ││   ││   ││   │
           │     ┌───┐│   ││   ││   ││   ││   │
           └─────┴───┴┴───┴┴───┴┴───┴┴───┴┴───┴────► Час (мс)
                 10   25   50   100  250  500  +Inf

    bucket{le="0.01"} = 850   (запитів < 10ms)
    bucket{le="0.05"} = 1200  (запитів < 50ms)
    bucket{le="0.1"}  = 1400  (запитів < 100ms)
    bucket{le="+Inf"} = 1523  (всі запити)
```

### 4.4 PromQL — мова запитів

#### Базові запити

```promql
# Поточне значення метрики
flask_http_request_total

# Фільтрація по labels
flask_http_request_total{method="GET"}
flask_http_request_total{status=~"5.."}  # regex: 5xx помилки

# Виключення
flask_http_request_total{method!="OPTIONS"}
```

#### Функції для Counter

```promql
# rate() — швидкість зміни за період (запитів/сек)
rate(flask_http_request_total[5m])

# increase() — абсолютний приріст за період
increase(flask_http_request_total[1h])

# irate() — миттєва швидкість (останні 2 точки)
irate(flask_http_request_total[5m])
```

#### Агрегації

```promql
# Сума по всіх instances
sum(flask_http_request_total)

# Сума з групуванням
sum by (method) (rate(flask_http_request_total[5m]))
sum by (endpoint, status) (rate(flask_http_request_total[5m]))

# Середнє значення
avg(flask_http_request_duration_seconds_sum / flask_http_request_duration_seconds_count)

# Максимум/Мінімум
max(process_resident_memory_bytes)
min(process_cpu_seconds_total)
```

#### Практичні приклади запитів

```promql
# 1. Запити в секунду (RPS) загалом
sum(rate(flask_http_request_total[5m]))

# 2. RPS по endpoint'ах
sum by (endpoint) (rate(flask_http_request_total[1m]))

# 3. Відсоток помилок (5xx)
sum(rate(flask_http_request_total{status=~"5.."}[5m]))
  / sum(rate(flask_http_request_total[5m])) * 100

# 4. Середній час відповіді
rate(flask_http_request_duration_seconds_sum[5m])
  / rate(flask_http_request_duration_seconds_count[5m])

# 5. 95-й перцентиль часу відповіді (p95)
histogram_quantile(0.95,
  sum by (le) (rate(flask_http_request_duration_seconds_bucket[5m]))
)

# 6. 99-й перцентиль часу відповіді по endpoint'ах
histogram_quantile(0.99,
  sum by (le, endpoint) (rate(flask_http_request_duration_seconds_bucket[5m]))
)

# 7. Топ-5 найповільніших endpoints
topk(5,
  avg by (endpoint) (rate(flask_http_request_duration_seconds_sum[5m])
    / rate(flask_http_request_duration_seconds_count[5m]))
)

# 8. Використання пам'яті в MB
process_resident_memory_bytes / 1024 / 1024

# 9. Аптайм сервісу
time() - process_start_time_seconds
```

### 4.5 GRAFANA — Візуалізація

**Що це?** Платформа для візуалізації метрик з багатьох джерел.

**Можливості:**
- Підтримка 50+ джерел даних (Prometheus, Elasticsearch, InfluxDB, MySQL...)
- Потужний редактор дашбордів
- Система алертів
- Annotations (мітки подій)
- Templating (змінні)
- Плагіни та розширення

#### Типи візуалізацій у Grafana

| Тип | Використання |
|-----|--------------|
| **Time series** | Графіки зміни метрик у часі |
| **Stat** | Одне велике число (RPS, Error Rate) |
| **Gauge** | Напівкруглий індикатор (CPU %, Memory %) |
| **Bar gauge** | Горизонтальні бари порівняння |
| **Table** | Табличне представлення даних |
| **Heatmap** | Розподіл значень (latency buckets) |
| **Pie chart** | Кругова діаграма (статуси, методи) |
| **Logs** | Перегляд логів (з Loki/Elasticsearch) |

#### Приклад Dashboard в Grafana

```
┌─────────────────────────────────────────────────────────────────────┐
│              TASK MANAGEMENT - PERFORMANCE DASHBOARD                 │
├─────────────────────────────────────────────────────────────────────┤
│  Service: [Backend ▼]   Time: [Last 6 hours ▼]   [↻ 30s]            │
├─────────────────────┬─────────────────────┬─────────────────────────┤
│   📈 Requests/sec   │  ⏱️ Avg Latency     │  ❌ Error Rate          │
│   ┌─────────────┐   │  ┌─────────────┐    │  ┌─────────────┐        │
│   │             │   │  │             │    │  │             │        │
│   │    45.2     │   │  │   23ms      │    │  │   0.8%      │        │
│   │   req/s     │   │  │             │    │  │             │        │
│   └─────────────┘   │  └─────────────┘    │  └─────────────┘        │
├─────────────────────┴─────────────────────┴─────────────────────────┤
│   📊 Request Rate Over Time                                          │
│   ┌─────────────────────────────────────────────────────────────┐   │
│   │  80│      ╱╲                                                 │   │
│   │  60│     ╱  ╲    ╱╲                                         │   │
│   │  40│____╱    ╲__╱  ╲________╱╲_____________________________ │   │
│   │  20│                                                        │   │
│   │   0└────────────────────────────────────────────────────────│   │
│   │    00:00    02:00    04:00    06:00    08:00    10:00       │   │
│   └─────────────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────────────┤
│   ⏱️ Response Time Distribution (p50, p90, p99)                      │
│   ┌─────────────────────────────────────────────────────────────┐   │
│   │ 200ms│                                          ___p99      │   │
│   │ 150ms│                               ____------             │   │
│   │ 100ms│              ____-----========         p90           │   │
│   │  50ms│_____=========                                  p50   │   │
│   │   0ms└──────────────────────────────────────────────────────│   │
│   └─────────────────────────────────────────────────────────────┘   │
├─────────────────────────────┬───────────────────────────────────────┤
│   🖥️ System Resources       │   📊 Top Endpoints by Requests        │
│   ┌─────────────────────┐   │   ┌─────────────────────────────────┐ │
│   │ CPU:  ████░░░░ 45%  │   │   │ GET /tasks      ████████ 1.2k   │ │
│   │ RAM:  ██████░░ 72%  │   │   │ POST /tasks     ███      320    │ │
│   │ Disk: ███░░░░░ 35%  │   │   │ GET /users      ██       180    │ │
│   └─────────────────────┘   │   │ POST /login     █        95     │ │
│                             │   └─────────────────────────────────┘ │
└─────────────────────────────┴───────────────────────────────────────┘
```

#### Конфігурація Datasource

```yaml
# grafana/provisioning/datasources/datasources.yml

apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    url: http://prometheus:9090
    isDefault: true
    access: proxy
    editable: false

  - name: Elasticsearch
    type: elasticsearch
    url: http://elasticsearch:9200
    database: "logs-*"
    access: proxy
    jsonData:
      timeField: "@timestamp"
      esVersion: "8.0.0"
```

---

## 5. Як все працює разом

### 5.1 Повна картина системи спостережуваності

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    ПОВНА АРХІТЕКТУРА СПОСТЕРЕЖУВАНОСТІ                       │
│                                                                              │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                         ЗАСТОСУНКИ                                   │   │
│   │  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐         │   │
│   │  │ Frontend │   │ Backend  │   │  Nginx   │   │ Database │         │   │
│   │  │  :3000   │   │  :5000   │   │   :80    │   │  :5432   │         │   │
│   │  └────┬─────┘   └────┬─────┘   └────┬─────┘   └────┬─────┘         │   │
│   │       │              │              │              │                │   │
│   │       │    stdout/stderr (JSON logs)               │                │   │
│   │       └──────────────┴──────────────┴──────────────┘                │   │
│   └───────────────────────────────┬─────────────────────────────────────┘   │
│                                   │                                          │
│           ┌───────────────────────┼───────────────────────┐                 │
│           │                       │                       │                  │
│           ▼                       │                       ▼                  │
│   ┌───────────────┐               │               ┌───────────────┐         │
│   │   ЛОГУВАННЯ   │               │               │    МЕТРИКИ    │         │
│   │               │               │               │               │         │
│   │  ┌─────────┐  │               │               │ ┌───────────┐ │         │
│   │  │Filebeat │◄─┼───────────────┘               │ │Prometheus │ │         │
│   │  └────┬────┘  │                               │ └─────┬─────┘ │         │
│   │       │       │     /var/lib/docker/          │       │       │         │
│   │       │ :5044 │     containers/*/*.log        │  pull │:5000  │         │
│   │       ▼       │                               │  /metrics     │         │
│   │  ┌─────────┐  │                               │       │       │         │
│   │  │Logstash │  │                               │       ▼       │         │
│   │  └────┬────┘  │                               │ ┌───────────┐ │         │
│   │       │ :9200 │                               │ │  Grafana  │ │         │
│   │       ▼       │                               │ │   :3033   │ │         │
│   │ ┌───────────┐ │                               │ └───────────┘ │         │
│   │ │Elastic-   │ │                               │               │         │
│   │ │search     │ │                               └───────────────┘         │
│   │ └─────┬─────┘ │                                       │                  │
│   │       │       │                                       │                  │
│   │       ▼       │                                       │                  │
│   │  ┌─────────┐  │                                       │                  │
│   │  │ Kibana  │  │                                       │                  │
│   │  │  :5601  │  │                                       │                  │
│   │  └─────────┘  │                                       │                  │
│   │               │                                       │                  │
│   └───────────────┘                                       │                  │
│           │                                               │                  │
│           └─────────────────┬─────────────────────────────┘                  │
│                             │                                                │
│                             ▼                                                │
│                    ┌─────────────────┐                                       │
│                    │   КОРИСТУВАЧ    │                                       │
│                    │                 │                                       │
│                    │ Kibana → логи   │                                       │
│                    │ Grafana → метрики│                                      │
│                    └─────────────────┘                                       │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 5.2 Коли що використовувати?

| Сценарій | Інструмент | Чому? |
|----------|------------|-------|
| "Скільки RPS зараз?" | Grafana | Числова метрика в реальному часі |
| "Чому помилка 500?" | Kibana | Потрібен текст помилки, stack trace |
| "Коли почалась проблема?" | Grafana | Графік покаже момент зміни |
| "Що робив користувач X?" | Kibana | Пошук по user_id в логах |
| "Чи є тренд зростання latency?" | Grafana | Візуалізація трендів |
| "Який запит викликав помилку?" | Kibana | Деталі конкретного запиту |

### 5.3 Сценарій: Розслідування інциденту

**Ситуація:** Користувачі скаржаться на повільну роботу застосунку.

#### Крок 1: Grafana — Огляд метрик

```
1. Відкриваємо Grafana Dashboard (http://localhost:3033)
2. Обираємо часовий діапазон: Last 1 hour
3. Аналізуємо:

   ┌────────────────────────────────────────────┐
   │ Response Time                              │
   │ ┌────────────────────────────────────────┐ │
   │ │         ╱╲                             │ │
   │ │ 500ms  ╱  ╲    ← Стрибок о 14:00      │ │
   │ │       ╱    ╲                           │ │
   │ │  50ms╱      ╲──────────────            │ │
   │ └────────────────────────────────────────┘ │
   │      13:00    14:00    15:00              │
   └────────────────────────────────────────────┘

4. Бачимо: Response Time зріс з 50ms до 500ms о 14:00
5. Бачимо: Error Rate зріс до 5%
6. Бачимо: Database connections = 100 (максимум!)

Висновок: Проблема пов'язана з базою даних
```

#### Крок 2: Kibana — Аналіз логів

```
1. Відкриваємо Kibana Discover (http://localhost:5601)
2. Фільтруємо:
   - service: "task_backend"
   - log_level: "error"
3. Часовий діапазон: 13:55 - 14:05

Результати:
┌────────────────────────────────────────────────────────────┐
│ @timestamp          service       message                   │
├────────────────────────────────────────────────────────────┤
│ 14:00:15.123       task_backend  Database connection       │
│                                  timeout after 30s          │
├────────────────────────────────────────────────────────────┤
│ 14:00:16.456       task_backend  Too many connections      │
│                                  (max: 100)                 │
├────────────────────────────────────────────────────────────┤
│ 14:00:17.789       task_backend  Database connection       │
│                                  timeout after 30s          │
└────────────────────────────────────────────────────────────┘

Висновок: Закінчились з'єднання до БД
```

#### Крок 3: Кореляція даних

```
Grafana (метрики):                Kibana (логи):
┌────────────────────┐            ┌────────────────────┐
│ 14:00 Latency ↑    │            │ 14:00 DB timeout   │
│ 14:00 DB conn = 100│ ◄────────► │ 14:00 Max conn     │
│ 14:00 Errors ↑     │            │ 14:00 Connection   │
└────────────────────┘            │       timeout      │
                                  └────────────────────┘

Причина: Вичерпано пул з'єднань до бази даних
Рішення:
  1. Збільшити max_connections в PostgreSQL
  2. Оптимізувати запити (закривати з'єднання)
  3. Додати connection pooling (PgBouncer)
```

### 5.4 Порівняння інструментів

| Аспект | ELK Stack (Логи) | Prometheus+Grafana (Метрики) |
|--------|------------------|------------------------------|
| **Тип даних** | Текстові події | Числові значення |
| **Питання** | "Що сталося?" | "Скільки/як швидко?" |
| **Зберігання** | Тижні-місяці | Дні-тижні |
| **Розмір даних** | Великий (GB/день) | Малий (MB/день) |
| **Пошук** | Повнотекстовий | По мітках (labels) |
| **Використання** | Debug, audit, compliance | Alerting, trending, capacity |
| **Затримка** | Секунди | Реальний час |
| **Кардинальність** | Висока (унікальні події) | Низька (агреговані метрики) |

---

## 6. Практичні приклади

### 6.1 Docker Compose конфігурація

```yaml
# compose.yaml (витяг для моніторингу)

version: '3.8'

services:
  # ===== ELK STACK =====

  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
    container_name: task_elasticsearch
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
    ports:
      - "9200:9200"
    volumes:
      - es-data:/usr/share/elasticsearch/data
    networks:
      - task-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9200"]
      interval: 30s
      timeout: 10s
      retries: 5

  logstash:
    build: ./logstash
    container_name: task_logstash
    ports:
      - "5044:5044"
    depends_on:
      elasticsearch:
        condition: service_healthy
    networks:
      - task-network

  kibana:
    image: docker.elastic.co/kibana/kibana:8.11.0
    container_name: task_kibana
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
    ports:
      - "5601:5601"
    depends_on:
      elasticsearch:
        condition: service_healthy
    networks:
      - task-network

  filebeat:
    build: ./filebeat
    container_name: task_filebeat
    user: root  # Потрібен доступ до Docker socket
    volumes:
      - /var/lib/docker/containers:/var/lib/docker/containers:ro
      - /var/run/docker.sock:/var/run/docker.sock:ro
    depends_on:
      - logstash
    networks:
      - task-network

  # ===== METRICS STACK =====

  prometheus:
    build: ./prometheus
    container_name: task_prometheus
    ports:
      - "9090:9090"
    networks:
      - task-network

  grafana:
    build: ./grafana
    container_name: task_grafana
    ports:
      - "3033:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    depends_on:
      - prometheus
    networks:
      - task-network

volumes:
  es-data:
    driver: local

networks:
  task-network:
    driver: bridge
```

### 6.2 Запуск та перевірка

```bash
# Запуск всіх сервісів
docker compose up -d

# Перевірка статусу
docker compose ps

# Очікуємо запуску (особливо Elasticsearch)
docker compose logs -f elasticsearch

# Перевірка Elasticsearch
curl http://localhost:9200/_cluster/health?pretty

# Очікуваний результат:
# {
#   "cluster_name" : "docker-cluster",
#   "status" : "green",
#   "number_of_nodes" : 1
# }

# Перевірка Prometheus targets
curl http://localhost:9090/api/v1/targets | jq '.data.activeTargets[].health'

# Очікуваний результат: "up" для всіх targets

# Відкриття інтерфейсів
# Kibana:     http://localhost:5601
# Grafana:    http://localhost:3033 (admin/admin)
# Prometheus: http://localhost:9090
```

### 6.3 Корисні команди для діагностики

```bash
# ===== FILEBEAT =====

# Перевірка конфігурації
docker compose exec filebeat filebeat test config

# Перевірка з'єднання з Logstash
docker compose exec filebeat filebeat test output

# Логи Filebeat
docker compose logs -f filebeat

# ===== LOGSTASH =====

# Логи Logstash
docker compose logs -f logstash

# Перевірка pipeline
docker compose exec logstash curl -s localhost:9600/_node/pipelines?pretty

# ===== ELASTICSEARCH =====

# Здоров'я кластера
curl http://localhost:9200/_cluster/health?pretty

# Список індексів
curl http://localhost:9200/_cat/indices?v

# Кількість документів в індексі
curl http://localhost:9200/logs-*/_count

# Останні 5 документів
curl "http://localhost:9200/logs-*/_search?size=5&sort=@timestamp:desc" | jq

# ===== PROMETHEUS =====

# Список targets
curl http://localhost:9090/api/v1/targets | jq

# Виконання запиту
curl 'http://localhost:9090/api/v1/query?query=up' | jq

# Метрики backend
curl http://localhost:5000/metrics

# ===== GRAFANA =====

# Перевірка datasources
curl -u admin:admin http://localhost:3033/api/datasources | jq
```

### 6.4 Приклад Alert Rules для Prometheus

```yaml
# prometheus/alerts/backend.yml

groups:
  - name: backend_alerts
    rules:
      # Високий Error Rate
      - alert: HighErrorRate
        expr: |
          sum(rate(flask_http_request_total{status=~"5.."}[5m]))
          / sum(rate(flask_http_request_total[5m])) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value | humanizePercentage }}"

      # Високий Latency
      - alert: HighLatency
        expr: |
          histogram_quantile(0.95,
            sum by (le) (rate(flask_http_request_duration_seconds_bucket[5m]))
          ) > 0.5
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High latency detected"
          description: "p95 latency is {{ $value | humanizeDuration }}"

      # Сервіс недоступний
      - alert: ServiceDown
        expr: up{job="backend"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Backend service is down"
          description: "Backend has been down for more than 1 minute"
```

---

## 7. Контрольні питання

### Базовий рівень

1. Назвіть три стовпи спостережуваності (Observability).
2. Яка різниця між логами та метриками?
3. Що таке ELK Stack? Розшифруйте абревіатуру.
4. Яка роль Filebeat у системі логування?
5. Що означає Pull Model у Prometheus?
6. Для чого використовується Kibana?
7. Для чого використовується Grafana?

### Середній рівень

8. Чому Logstash потрібен, якщо Filebeat може відправляти логи напряму в Elasticsearch?
9. Які типи метрик підтримує Prometheus? Наведіть приклади для кожного.
10. Як контейнери Docker зберігають логи? Де вони знаходяться?
11. Що таке Time-Series Database і чому Prometheus є такою БД?
12. Як Grafana отримує дані з Prometheus?
13. Що таке Grok pattern у Logstash?
14. Поясніть параметр `json.keys_under_root: true` у Filebeat.

### Просунутий рівень

15. Напишіть PromQL запит для обчислення відсотка помилок 5xx за останні 5 хвилин.
16. Як налаштувати Logstash для парсингу Nginx access logs? Напишіть конфігурацію.
17. Чому важливо використовувати `json.ignore_decoding_error: true` у Filebeat?
18. Як організувати retention policy для логів в Elasticsearch?
19. Опишіть повний шлях лог-запису від контейнера до Kibana.
20. Опишіть сценарій розслідування інциденту з використанням обох систем (ELK та Prometheus/Grafana).

---

## 8. Підсумки

### Компоненти системи спостережуваності

| Компонент | Функція | Порт | URL |
|-----------|---------|------|-----|
| **Filebeat** | Збір логів з контейнерів | - | - |
| **Logstash** | Обробка та трансформація логів | 5044 | - |
| **Elasticsearch** | Зберігання та пошук логів | 9200 | http://localhost:9200 |
| **Kibana** | Візуалізація логів | 5601 | http://localhost:5601 |
| **Prometheus** | Збір та зберігання метрик | 9090 | http://localhost:9090 |
| **Grafana** | Візуалізація метрик | 3033 | http://localhost:3033 |

### Ключові концепції

- **Логи** відповідають на питання "Що сталося?"
- **Метрики** відповідають на питання "Скільки/Як швидко?"
- **Pull Model** (Prometheus) дозволяє виявляти недоступність сервісів
- **Централізоване логування** спрощує debug мікросервісів
- **Dashboards** дають швидкий огляд стану системи
- **Alerts** дозволяють проактивно реагувати на проблеми
- **Кореляція** логів та метрик дає повну картину інциденту

### Потік даних

```
ЛОГИ:    Container → Docker JSON → Filebeat → Logstash → Elasticsearch → Kibana
МЕТРИКИ: Container → /metrics endpoint ← Prometheus → Grafana
```

### Рекомендована література

1. "Prometheus: Up & Running" — Brian Brazil
2. "Elasticsearch: The Definitive Guide" — Clinton Gormley
3. "Site Reliability Engineering" — Google
4. Офіційна документація:
   - https://prometheus.io/docs/
   - https://www.elastic.co/guide/
   - https://grafana.com/docs/
