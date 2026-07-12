# Telemedicine Backend Platform

Production-oriented telemedicine backend with booking, consultations, prescriptions, payments, notifications, auditability, observability, and hardened container deployment.

## Features

- JWT auth + refresh tokens + RBAC
- Doctor availability and idempotent appointment booking
- Consultation lifecycle management
- Prescription module
- Payment recording and listing
- Notification inbox and read tracking
- Search, filtering, and pagination for list APIs
- Admin analytics and audit logs
- Security hardening (rate limiting + secure headers)
- Observability (request IDs, trace IDs, structured logs, metrics)
- OpenAPI/Swagger docs

## Tech Stack

- FastAPI, SQLAlchemy, Pydantic
- PostgreSQL (via Docker Compose)
- Pytest, Ruff, MyPy
- GitHub Actions CI

## Quick Start (Local)

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Open:

- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Metrics: http://localhost:8000/metrics

## Docker Compose

```bash
docker compose build
docker compose up -d
```

Services:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Postgres: localhost:5432

## Quality Gates

```bash
python -m ruff check backend tests
python -m mypy backend
python -m pytest -q
```

## Project Documentation

- Architecture: [docs/architecture.md](docs/architecture.md)
- API: [docs/api.md](docs/api.md)
- ER diagram: [docs/er-diagram.md](docs/er-diagram.md)
- Booking sequence: [docs/booking-sequence-diagram.md](docs/booking-sequence-diagram.md)
- Threat model: [docs/threat-model.md](docs/threat-model.md)
- Security checklist: [docs/security-checklist.md](docs/security-checklist.md)
- Deployment guide: [docs/deployment-guide.md](docs/deployment-guide.md)

## Submission Status

- Backend features implemented and tested
- CI workflow included
- Docker setup hardened for production baseline
- Required architecture/security/deployment docs included
