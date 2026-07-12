# Security Checklist

## Authentication and Authorization

- [x] JWT access tokens
- [x] Refresh token rotation, revocation tracking, and hashed refresh token persistence
- [x] Role-based access control on protected routes
- [x] Password hashing with bcrypt

## Request and Input Security

- [x] Pydantic request validation on domain APIs
- [x] Idempotency key protection for booking writes
- [x] Login rate limiting for repeated failed attempts
- [x] Secure response headers middleware

## Secrets and Configuration

- [x] Environment-based secrets/config via settings
- [x] Test environment overrides isolated via env variables
- [ ] External secret manager integration (future hardening)

## Observability and Forensics

- [x] Audit logs for critical actions
- [x] Request IDs and trace IDs on responses
- [x] Structured JSON request logging
- [x] Prometheus-style metrics endpoint

## Platform and Supply Chain

- [x] Non-root container runtime users
- [x] Container healthchecks
- [x] CI checks: lint, type checking, tests
- [ ] Dependency vulnerability scanning in CI (future hardening)

## OWASP Top 10 Coverage

- [x] A01 Broken Access Control mitigation via RBAC checks
- [x] A02 Cryptographic Failures mitigation via bcrypt and token signing
- [x] A03 Injection mitigation via ORM and typed validation
- [x] A05 Security Misconfiguration mitigation via secure headers and hardened containers
- [x] A07 Identification and Authentication Failures mitigation via JWT + refresh flow + throttling
- [x] A09 Security Logging and Monitoring Failures mitigation via audit logs + structured logs + metrics
