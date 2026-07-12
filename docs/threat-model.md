# Threat Model

## Scope

The threat model covers the FastAPI backend and related deployment artifacts for telemedicine scheduling, consultations, prescriptions, payments, notifications, and admin controls.

## Assets

- User credentials and auth tokens
- Appointment and consultation records
- Prescription and payment data
- Audit logs and operational metrics

## Trust Boundaries

- Public client to API boundary
- API to database boundary
- API runtime to container/orchestrator boundary

## Primary Threats and Mitigations

### 1. Credential stuffing and brute-force login

- Threat: attacker repeatedly attempts credential guesses.
- Mitigations: login rate limiting middleware, bcrypt password hashing, JWT tokens with hashed refresh token storage.

### 2. Horizontal privilege escalation

- Threat: patient/doctor accesses records of other users.
- Mitigations: per-route RBAC and ownership checks for appointments, consultations, prescriptions, and payments.

### 3. Replay and duplicate-write abuse

- Threat: duplicate booking requests create inconsistent records.
- Mitigations: idempotency key check + replay return path in appointment creation.

### 4. Sensitive data exposure through weak transport headers

- Threat: client-side security policy gaps and sniffing risks.
- Mitigations: strict response headers (CSP, X-Frame-Options, X-Content-Type-Options, no-store cache control).

### 5. Insufficient forensic visibility

- Threat: inability to investigate incidents.
- Mitigations: audit logs for critical actions, request IDs/trace IDs, JSON structured logs, metrics endpoint.

### 6. Container breakout blast radius

- Threat: compromised process gains excessive privileges.
- Mitigations: non-root images, dropped Linux capabilities, no-new-privileges, healthchecks.

## Residual Risks

- No external WAF/API gateway policies in local compose mode.
- No managed secret vault integration yet.
- No automated dependency vulnerability scanning in CI yet.

## Next Security Steps

1. Add secret manager integration (Vault/Cloud secret store).
2. Add dependency and container image scanning in CI.
3. Add stricter network policies at deployment layer.
