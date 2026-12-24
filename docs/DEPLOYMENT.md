# CineMatch Deployment Guide

## Production Checklist

1. Set `APP_ENV=production` and configure a high-entropy `SECRET_KEY`.
2. Set `COOKIE_SECURE=true` when serving behind HTTPS/TLS.
3. Persist the SQLite database on a durable volume (e.g. `/app/instance/cinematch.db`).
4. Run behind a production WSGI server (`gunicorn` or `waitress`), never the Flask development server.

## Docker Deployment

```bash
SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))") docker compose up -d --build
```

## Health Probes

- `GET /health`: Liveness check (`200 OK`).
- `GET /ready`: Readiness check verifying SQLite connectivity (`200 OK` or `503 Service Unavailable`).
