# Застосунок для управління завданнями

Багатоконтейнерний застосунок для управління завданнями з ReactJS фронтендом, Flask бекендом, базою даних PostgreSQL та повним стеком моніторингу.

## Швидкий старт

```bash
# Збірка та запуск всіх сервісів
docker compose up --build

# Доступ до застосунку
# Фронтенд: http://localhost:80 (через Nginx) або http://localhost:3000
# Backend API: http://localhost:5001
```

## Архітектура

```
+-------------+       +-------------+       +--------------+
|             |       |             |       |              |
|  Frontend   +------->   Backend   +------->   Database   |
|  (ReactJS)  |       |   (Flask)   |       | (PostgreSQL) |
|             |       |             |       |              |
+-------------+       +-------------+       +--------------+
       |                    |
       +--------+-----------+
                |
          +-----v-----+
          |   Nginx   |
          |  (Proxy)  |
          +-----------+
```

## Сервіси та URL-адреси доступу

| Сервіс        | URL                          | Облікові дані    | Опис                           |
|---------------|------------------------------|------------------|--------------------------------|
| Фронтенд      | http://localhost:80          | -                | Головний застосунок (через Nginx) |
| Фронтенд      | http://localhost:3000        | -                | Прямий доступ до React         |
| Backend API   | http://localhost/api/        | -                | REST API (через Nginx)         |
| Backend API   | http://localhost:5000        | -                | REST API (прямий доступ)       |
| Grafana       | http://localhost:3033        | admin / admin    | Панелі метрик                  |
| Prometheus    | http://localhost:9090        | -                | Збір метрик                    |
| Kibana        | http://localhost:5601        | -                | Аналіз логів                   |
| Elasticsearch | http://localhost:9200        | -                | API сховища логів              |
| PostgreSQL    | localhost:5432               | taskuser / taskpassword | База даних            |

## Демонстраційний тестовий користувач

Тестовий користувач доступний для швидкого тестування:

| Ім'я користувача | Пароль        |
|------------------|---------------|
| testuser         | testpass123   |

Ви можете використати ці облікові дані для входу за адресою http://localhost:80 або створити власний обліковий запис через сторінку реєстрації.

### Створення тестового користувача через командний рядок

Якщо тестовий користувач не існує, створіть його цією командою:

```bash
curl -X POST http://localhost/api/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'
```

Очікувана відповідь:
```json
{
  "message": "User created",
  "user": {
    "id": 1,
    "username": "testuser"
  }
}
```

## Як користуватися застосунком

### Крок 1: Запуск застосунку
```bash
cd task_management_app
docker compose up --build
```
Зачекайте, поки всі сервіси запустяться (може зайняти 2-3 хвилини при першому запуску).

### Крок 2: Відкрийте фронтенд
Відкрийте браузер та перейдіть за адресою: **http://localhost:80**

### Крок 3: Реєстрація нового користувача
1. Натисніть на посилання "Register"
2. Введіть ім'я користувача та пароль
3. Натисніть кнопку "Register"
4. Вас буде перенаправлено на сторінку входу

### Крок 4: Вхід
1. Введіть ваше ім'я користувача та пароль
2. Натисніть кнопку "Login"
3. Вас буде перенаправлено на панель управління завданнями

### Крок 5: Управління завданнями
Після входу ви можете:

- **Створити завдання**: Заповніть форму вгорі:
  - Назва завдання (обов'язково)
  - Опис (необов'язково)
  - Призначити користувачу (необов'язково)
  - Статус: Очікує, В процесі або Виконано
  - Натисніть "Create Task"

- **Переглянути завдання**: Всі ваші завдання відображаються як картки нижче

- **Фільтрувати завдання**: Використовуйте випадаючий список для фільтрації за статусом:
  - Всі
  - Очікує
  - В процесі
  - Виконано

- **Редагувати завдання**: Натисніть кнопку "Edit" на будь-якій картці завдання для його зміни

- **Видалити завдання**: Натисніть кнопку "Delete" для видалення завдання

- **Вийти**: Натисніть кнопку "Logout" у заголовку

## Можливості

- Реєстрація та автентифікація користувачів (JWT)
- Створення, читання, оновлення, видалення завдань
- Фільтрація завдань за статусом (очікує, в процесі, виконано)
- Призначення завдань користувачам
- Централізоване логування (ELK Stack)
- Моніторинг метрик (Prometheus + Grafana)

## API Endpoints

### Автентифікація
- `POST /api/register` - Реєстрація нового користувача
- `POST /api/login` - Вхід, повертає JWT токен

### Завдання (потрібен JWT)
- `GET /api/tasks` - Список завдань (фільтр по `?status=`)
- `POST /api/tasks` - Створити завдання
- `GET /api/tasks/:id` - Отримати завдання
- `PUT /api/tasks/:id` - Оновити завдання
- `DELETE /api/tasks/:id` - Видалити завдання

### Користувачі (потрібен JWT)
- `GET /api/users` - Список користувачів
- `GET /api/users/:id` - Отримати користувача

### Тестування API за допомогою curl

```bash
# Реєстрація нового користувача
curl -X POST http://localhost/api/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'

# Вхід та отримання токена
curl -X POST http://localhost/api/login \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "testpass123"}'

# Створення завдання (замініть YOUR_TOKEN на фактичний токен з відповіді входу)
curl -X POST http://localhost/api/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"title": "Моє перше завдання", "description": "Опис завдання", "status": "pending"}'

# Отримати всі завдання
curl -X GET http://localhost/api/tasks \
  -H "Authorization: Bearer YOUR_TOKEN"

# Фільтрувати завдання за статусом
curl -X GET "http://localhost/api/tasks?status=pending" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Моніторинг та логи

Цей проєкт включає повний стек моніторингу для production-ready спостережуваності.

### Архітектура моніторингу

```
+------------------+     +------------------+     +------------------+
|    Filebeat      |---->|    Logstash      |---->|  Elasticsearch   |
| (Збір логів)     |     | (Обробка логів)  |     |  (Сховище логів) |
+------------------+     +------------------+     +--------+---------+
                                                          |
+------------------+     +------------------+              v
|    Backend       |---->|   Prometheus     |     +------------------+
|    /metrics      |     |(Збирач метрик)   |     |     Kibana       |
+------------------+     +--------+---------+     | (Аналіз логів)   |
                                  |               +------------------+
                                  v
                         +------------------+
                         |     Grafana      |
                         |  (Дашборди)      |
                         +------------------+
```

### URL-адреси швидкого доступу

| Інструмент    | URL                     | Облікові дані    | Призначення                    |
|---------------|-------------------------|------------------|--------------------------------|
| Grafana       | http://localhost:3033   | admin / admin    | Дашборди метрик та алерти      |
| Prometheus    | http://localhost:9090   | -                | Запити метрик та цілі          |
| Kibana        | http://localhost:5601   | -                | Пошук та візуалізація логів    |
| Elasticsearch | http://localhost:9200   | -                | API сховища логів              |

---

### Початкове налаштування

#### 1. Налаштування Kibana (Логи)

1. Відкрийте http://localhost:5601
2. Зачекайте, поки Kibana повністю завантажиться (може зайняти 1-2 хвилини при першому запуску)
3. Натисніть **☰ Меню** (іконка гамбургера, вгорі ліворуч)
4. Перейдіть до **Stack Management** → **Data Views**
5. Натисніть **Create data view**
6. Заповніть:
   - **Name**: `filebeat`
   - **Index pattern**: `filebeat-*`
   - **Timestamp field**: `@timestamp`
7. Натисніть **Save data view to Kibana**
8. Перейдіть до **☰ Меню** → **Discover** для пошуку логів

#### 2. Налаштування Grafana (Метрики)

1. Відкрийте http://localhost:3033
2. Увійдіть з **admin** / **admin**
3. Пропустіть зміну пароля (або встановіть новий)
4. Джерела даних попередньо налаштовані (Prometheus + Elasticsearch)
5. Створіть ваш перший дашборд:
   - Натисніть іконку **+** → **Dashboard**
   - Натисніть **Add visualization**
   - Виберіть **Prometheus** як джерело даних
   - Введіть запит: `up` та натисніть **Run queries**
   - Натисніть **Apply** для збереження панелі

#### 3. Налаштування Prometheus (Запити метрик)

1. Відкрийте http://localhost:9090
2. Перейдіть до **Status** → **Targets** для перевірки роботи збору:
   - `backend` повинен показувати **UP**
   - `prometheus` повинен показувати **UP**
3. Перейдіть до вкладки **Graph** для виконання запитів

---

### Kibana (Централізований аналіз логів)

Найкраще для: **Пошуку логів у всіх контейнерах, фільтрації та створення візуалізацій**

**Корисні фільтри в Discover:**
- `container.name: task_backend` - Тільки логи бекенду
- `container.name: task_frontend` - Тільки логи фронтенду
- `message: *error*` - Пошук помилок
- `log.level: ERROR` - Логи рівня помилок

**Приклади KQL запитів:**
```
container.name: task_backend AND message: "Task created"
container.name: task_backend AND log.level: ERROR
message: *exception* OR message: *error*
```

---

### Grafana (Дашборди метрик)

Найкраще для: **Метрик реального часу, моніторингу продуктивності, алертів**

**ID готових дашбордів для імпорту:**
- `1860` - Node Exporter Full
- `3662` - Prometheus 2.0 Overview
- `11074` - Node Exporter for Prometheus

**Для імпорту дашборду:**
1. Натисніть **+** → **Import dashboard**
2. Введіть ID дашборду (наприклад, `3662`)
3. Натисніть **Load**
4. Виберіть **Prometheus** як джерело даних
5. Натисніть **Import**

---

### Prometheus (Запити метрик)

Найкраще для: **Ad-hoc запитів метрик, налагодження, перевірки цілей**

1. Відкрийте http://localhost:9090
2. Перейдіть до **Status** → **Targets** для перевірки збору
3. Використовуйте вкладку **Graph** для запитів

**Корисні PromQL запити:**
```promql
# Перевірка чи сервіси працюють
up

# Частота HTTP запитів (запитів на секунду)
rate(flask_http_request_total[5m])

# Тривалість HTTP запиту (95-й перцентиль)
histogram_quantile(0.95, rate(flask_http_request_duration_seconds_bucket[5m]))

# Частота помилок
rate(flask_http_request_total{status=~"5.."}[5m])

# Використання пам'яті
process_resident_memory_bytes

# Використання CPU
rate(process_cpu_seconds_total[5m])
```

---

### Elasticsearch API (Прямий доступ до логів)

Найкраще для: **Скриптів, автоматизації, API доступу до логів**

```bash
# Перевірка здоров'я кластера
curl http://localhost:9200/_cluster/health?pretty

# Список всіх індексів
curl http://localhost:9200/_cat/indices?v

# Пошук останніх логів
curl -X GET "http://localhost:9200/filebeat-*/_search?pretty" \
  -H "Content-Type: application/json" \
  -d '{"query": {"match": {"container.name": "task_backend"}}, "size": 10}'

# Пошук помилок
curl -X GET "http://localhost:9200/filebeat-*/_search?pretty" \
  -H "Content-Type: application/json" \
  -d '{"query": {"match": {"message": "error"}}, "size": 10}'
```

---

### Docker Compose логи (Швидкий доступ)

Найкраще для: **Швидкого налагодження, потокового перегляду логів у реальному часі**

```bash
# Всі сервіси (режим слідкування)
docker compose logs -f

# Конкретний сервіс
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f database

# Тільки останні N рядків
docker compose logs --tail=100 backend

# Декілька сервісів одразу
docker compose logs backend database

# Фільтр за часом (останні 30 хвилин)
docker compose logs --since 30m backend

# Зберегти логи у файл
docker compose logs backend > backend.log
```

## Розробка

### Запуск тестів
```bash
docker compose -f docker-compose.test.yml up --build
```

### Зупинка сервісів
```bash
docker compose down
```

### Видалення volumes (скидання бази даних)
```bash
docker compose down -v
```

### Перезбірка конкретного сервісу
```bash
docker compose up --build backend
```

## Змінні середовища

Дивіться файл `.env` для опцій конфігурації:
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`
- `JWT_SECRET_KEY`

## Усунення несправностей

### Порт вже використовується
```bash
# Перевірте, що використовує порт
lsof -i :80
lsof -i :5000

# Завершіть процес або змініть порти у compose.yaml
```

### Проблеми з підключенням до бази даних
```bash
# Перевірте чи база даних здорова
docker compose ps

# Перегляд логів бази даних
docker compose logs database
```

### Фронтенд не завантажується
```bash
# Перевірте логи фронтенду
docker compose logs frontend

# Перезберіть фронтенд
docker compose up --build frontend
```
