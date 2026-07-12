# Architecture Overview

## System Context

The platform provides telemedicine operations for:

- Authentication and session renewal
- Doctor availability and appointment booking
- Consultation lifecycle and prescriptions
- Payment recording
- Notification inboxes
- Administrative analytics and audit trails

## Backend Layers

### API Layer (FastAPI)

- Route modules grouped by domain under `backend/app/api/routes`
- Pydantic request/response schemas for input and output validation
- RBAC and ownership checks in endpoint handlers

### Domain and Persistence Layer (SQLAlchemy)

- Domain models under `backend/app/models`
- Session/engine management in `backend/app/core/database.py`
- Idempotent write behavior in appointment booking

### Security and Control Plane

- JWT access and refresh tokens
- Bcrypt password hashing
- Login rate-limiting middleware
- Secure headers middleware
- Audit log capture for critical events

### Performance and Reliability

- Query filtering and pagination on list endpoints
- Cache layer with Redis backend support and in-memory fallback, with invalidation on writes
- Health/readiness probes
- Non-root production container runtime

### Observability

- Request IDs and trace IDs on responses
- Structured JSON request logging
- Metrics endpoint (`/metrics`) with request counters and duration summary

## Data Flow Highlights

1. Client authenticates via `/api/v1/auth/login`.
2. Patient books appointment with idempotency key.
3. Booking write emits audit event + notifications and invalidates list caches.
4. Doctors create consultations and prescriptions.
5. Payments are recorded per appointment.
6. Admin retrieves analytics and audit logs.

## Runtime Topology

- Frontend static runtime served by unprivileged Nginx container
- Backend FastAPI service in hardened non-root Python container
- PostgreSQL database container with health checks
- Optional external cache/observability stack can be layered later
