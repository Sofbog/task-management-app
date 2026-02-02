# CLAUDE.md - Task Management App

## Project Overview

Multi-container task management application with three main components:
- **Frontend**: ReactJS (port 3000)
- **Backend**: Python Flask REST API (port 5000)
- **Database**: PostgreSQL (port 5432)

## Project Structure

```
task_management_app/
├── frontend/           # ReactJS application
│   ├── Dockerfile
│   ├── package.json
│   └── src/
├── backend/            # Flask API
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── run.py
│   └── app/
│       ├── __init__.py
│       ├── models.py
│       └── routes.py
├── database/           # PostgreSQL config
├── nginx/              # Reverse proxy
│   ├── Dockerfile
│   └── nginx.conf
├── prometheus/         # Monitoring
│   ├── Dockerfile
│   └── prometheus.yml
├── logstash/           # Log processing
│   ├── Dockerfile
│   └── logstash.conf
├── filebeat/           # Log collection
│   ├── Dockerfile
│   └── filebeat.yml
├── grafana/            # Metrics visualization
├── compose.yaml        # Main Docker Compose
└── docker-compose.test.yml  # Test environment
```

## Quick Commands

```bash
# Start all services
docker compose up --build

# Start test environment
docker compose -f docker-compose.test.yml up --build

# View logs
docker compose logs

# Run backend tests
cd backend && python -m unittest discover

# Run frontend tests
cd frontend && npm test

# Build individual images
docker build -t task_management_frontend ./frontend
docker build -t task_management_backend ./backend
```

## Service URLs

| Service      | URL                    | Purpose                |
|--------------|------------------------|------------------------|
| Frontend     | http://localhost:3000  | React UI               |
| Backend API  | http://localhost:5000  | REST API               |
| Nginx        | http://localhost:80    | Reverse proxy          |
| Prometheus   | http://localhost:9090  | Metrics collection     |
| Grafana      | http://localhost:3033  | Metrics visualization  |
| Kibana       | http://localhost:5601  | Log analysis           |
| Elasticsearch| http://localhost:9200  | Log storage            |

## Database Configuration

```
Host: database (internal) / localhost (external)
Port: 5432
Database: taskdb
User: taskuser
Password: taskpassword
Connection URL: postgresql://taskuser:taskpassword@database:5432/taskdb
```

## API Endpoints

### Authentication
- `POST /register` - Register new user (username, password)
- `POST /login` - Login, returns JWT access_token

### Tasks (requires JWT in Authorization header)
- `GET /tasks` - List all tasks for current user
- `POST /tasks` - Create task (title, description, owner_id, status)
- `GET /tasks/:id` - Get single task
- `PUT /tasks/:id` - Update task
- `DELETE /tasks/:id` - Delete task

### Users
- `GET /users` - List all users
- `GET /users/:id` - Get user details
- `PUT /users/:id` - Update user
- `DELETE /users/:id` - Delete user

## Data Models

### User
```python
id: Integer (primary key)
username: String(80), unique, required
password: String(120), required (hashed)
tasks: relationship to Task
```

### Task
```python
id: Integer (primary key)
title: String(120), required
description: Text, optional
owner_id: Integer (foreign key to User)
status: String(20), default="невиконана"
```

## Key Dependencies

### Backend (requirements.txt)
- Flask
- Flask-SQLAlchemy
- Flask-JWT-Extended
- psycopg2-binary
- Werkzeug (password hashing)

### Frontend
- React
- Axios (HTTP client)
- Jest + React Testing Library (testing)

## Docker Network

All services connect via `task-network` (bridge driver).

## Volumes

- `db-data` - PostgreSQL data persistence at `/var/lib/postgresql/data`

## Security Notes

- JWT authentication for API protection
- Passwords hashed with Werkzeug (sha256)
- HTTPS via Nginx with Let's Encrypt certificates
- Database user with limited privileges recommended for production

## Environment Variables

### Backend
- `DATABASE_URL` - PostgreSQL connection string
- `JWT_SECRET_KEY` - Secret key for JWT tokens

### Database
- `POSTGRES_DB` - Database name
- `POSTGRES_USER` - Database user
- `POSTGRES_PASSWORD` - Database password

## Testing

### Unit Tests
- Frontend: Jest + React Testing Library
- Backend: Python unittest

### Integration Tests
- Selenium for UI automation
- Separate docker-compose.test.yml (ports 3001, 5001)

## Monitoring Stack

- **Prometheus**: Scrapes metrics from backend:5000 and frontend:3000
- **Grafana**: Dashboards for CPU, memory, network metrics
- **ELK Stack**: Elasticsearch, Logstash, Kibana for centralized logging
- **Filebeat**: Collects Docker container logs

## Common Issues

1. **Database connection fails**: Ensure `depends_on: database` and database container is healthy
2. **CORS errors**: Backend needs CORS configuration for frontend requests
3. **JWT expired**: Default token expiration, refresh or re-login required
