<<<<<<< HEAD
# Amrutam Telemedicine Platform

## Project Overview

Production-grade backend and frontend stack for Amrutam's Telemedicine Platform. The system supports authentication, doctor availability, appointment booking, consultations, prescriptions, payments, notifications, analytics, auditability, observability, and production security controls.

## Architecture

- FastAPI backend with domain-based route modules.
- SQLAlchemy persistence layer with PostgreSQL in containerized deployments.
- React + Vite frontend served by Nginx in Docker.
- Security middleware for headers, CSP, and login throttling.
- Observability with structured logs, request tracing metadata, and metrics.

See full details in [docs/architecture.md](docs/architecture.md).

## Features

- JWT authentication with refresh token rotation and revocation tracking.
- Role-based authorization and ownership checks across domain endpoints.
- Doctor availability and idempotent appointment booking.
- Consultation lifecycle and prescription workflows.
- Payment recording and listing.
- Notification inbox and read tracking.
- Admin analytics summary and audit log retrieval.
- Search, filtering, pagination, and cache headers for list APIs.
- OpenAPI, Swagger UI, and ReDoc support.

## Technology Stack

- Backend: FastAPI, SQLAlchemy, Pydantic, Uvicorn.
- Frontend: React, Redux Toolkit, Vite, Tailwind CSS.
- Database: PostgreSQL.
- Quality: Pytest, Ruff, MyPy.
- Delivery: Docker, Docker Compose, GitHub Actions.

## Folder Structure

```text
backend/
	app/
		api/routes/
		core/
		models/
		schemas/
		services/
frontend/
	src/
docs/
docker/
tests/
.github/workflows/
```

## Prerequisites

- Python 3.11+
- Node.js 20+
- Docker 24+ and Docker Compose v2

## Docker Setup

```bash
docker compose up -d --build
```

Services:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- PostgreSQL: localhost:5432

## Local Setup

Backend:

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev -- --host=127.0.0.1 --port=3000
```

## Environment Variables

- DATABASE_URL
- SECRET_KEY
- ACCESS_TOKEN_EXPIRE_MINUTES
- REFRESH_TOKEN_EXPIRE_DAYS
- CORS_ORIGINS
- LOGIN_RATE_LIMIT_MAX
- LOGIN_RATE_LIMIT_WINDOW_SECONDS
- CACHE_TTL_SECONDS
- REDIS_URL
- OTEL_EXPORT_CONSOLE
- TESTING

## Run Tests

```bash
python -m pytest -q
python -m ruff check backend tests
python -m mypy backend
```

## API and Ops URLs

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json
- Health: http://localhost:8000/health
- Readiness: http://localhost:8000/readyz
- Metrics: http://localhost:8000/metrics

## Production Features

- Non-root container runtime.
- Health checks for backend, frontend, and database.
- Security headers and route-aware CSP.
- Rate-limited login flow.
- Cache invalidation strategy on write operations.

## Security

- Bcrypt password hashing.
- JWT access tokens and hashed refresh token persistence.
- RBAC and ownership checks.
- Audit logging for critical actions.

## CI/CD

- GitHub Actions workflow at [/.github/workflows/ci.yml](.github/workflows/ci.yml).
- Pipeline runs Ruff, MyPy, and Pytest on push and pull requests.

## Observability

- Structured JSON HTTP request logs.
- Request ID and trace ID response headers.
- Prometheus-style metrics endpoint.
- Optional OpenTelemetry console export.

## Known Limitations

- Local compose uses static database credentials for development convenience.
- CI currently does not include dependency vulnerability scanning.
- Default docs assets are loaded from jsdelivr CDN.

## Future Improvements

- Add dependency and container vulnerability scanning in CI.
- Add managed secret store integration for production.
- Add database migrations to replace auto-create schema strategy.

## Documentation Index

- [docs/api.md](docs/api.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/er-diagram.md](docs/er-diagram.md)
- [docs/booking-sequence-diagram.md](docs/booking-sequence-diagram.md)
- [docs/threat-model.md](docs/threat-model.md)
- [docs/security-checklist.md](docs/security-checklist.md)
- [docs/deployment-guide.md](docs/deployment-guide.md)
- [docs/assignment-checklist.md](docs/assignment-checklist.md)
=======
# amrutam-telemedicine-backend
>>>>>>> 5e33681e6004df46eac6beb2c542864dd720eae3
