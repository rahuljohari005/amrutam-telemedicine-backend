# Deployment Guide

## 1. Prerequisites

- Docker 24+
- Docker Compose v2
- Python 3.11 (for local validation)

## 2. Environment Variables

Set these before deployment:

- DATABASE_URL
- SECRET_KEY
- ACCESS_TOKEN_EXPIRE_MINUTES
- REFRESH_TOKEN_EXPIRE_DAYS
- CORS_ORIGINS (optional)
- LOGIN_RATE_LIMIT_MAX (optional)
- LOGIN_RATE_LIMIT_WINDOW_SECONDS (optional)
- CACHE_TTL_SECONDS (optional)
- REDIS_URL (optional)
- OTEL_EXPORT_CONSOLE (optional)

## 3. Build and Run with Compose

```bash
docker compose build
docker compose up -d
```

## 4. Health Validation

```bash
curl http://localhost:8000/health
curl http://localhost:8000/readyz
curl http://localhost:8000/metrics
curl http://localhost:3000/
```

## 5. Operational Checks

- Verify backend container health is `healthy`.
- Verify DB healthcheck succeeds.
- Verify `/openapi.json` and `/docs` load.
- Verify audit logs and admin analytics endpoints are accessible to admin role.

## 6. Rollback Strategy

- Keep previous image tags in registry.
- On failure: stop current revision and redeploy prior known-good tag.
- Restore DB from backup if schema changes are introduced.

## 7. CI/CD Integration

- GitHub Actions workflow `.github/workflows/ci.yml` runs lint, mypy, and tests.
- Enforce branch protection requiring successful CI before merge.
