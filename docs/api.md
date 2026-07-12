# API Documentation

## Base

- API Base: `/api/v1`
- Health: `GET /health`
- Readiness: `GET /readyz`
- Metrics: `GET /metrics`
- OpenAPI: `GET /openapi.json`
- Swagger UI: `GET /docs`
- ReDoc: `GET /redoc`

## Auth

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `GET /api/v1/auth/me`

## Availability and Booking

- `POST /api/v1/availability/slots`
- `GET /api/v1/availability/slots`
- `POST /api/v1/appointments/`
- `GET /api/v1/appointments/` (search/filter/pagination + cache headers)

## Clinical Workflow

- `POST /api/v1/consultations/`
- `GET /api/v1/consultations/` (search/filter/pagination + cache headers)
- `GET /api/v1/consultations/{consultation_id}`
- `PATCH /api/v1/consultations/{consultation_id}`
- `POST /api/v1/consultations/{consultation_id}/prescriptions`
- `POST /api/v1/prescriptions/`
- `GET /api/v1/prescriptions/`

## Financial and Notifications

- `POST /api/v1/payments/`
- `GET /api/v1/payments/`
- `GET /api/v1/notifications/`
- `PATCH /api/v1/notifications/{notification_id}/read`

## Admin

- `GET /api/v1/admin/analytics/summary`
- `GET /api/v1/audit-logs/`

## Interactions

- `POST /api/v1/interactions/`
- `GET /api/v1/interactions/`
