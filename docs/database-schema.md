# Database Schema

## Core tables

- users
- refresh_tokens
- availability_slots
- appointments
- consultations
- prescriptions
- payments
- notifications
- audit_logs
- interactions
- sessions

## Notes

- `refresh_tokens` stores `token_hash` (not raw refresh token values).
- `appointments` enforces uniqueness for `(patient_id, idempotency_key)`.
- `payments` enforces one payment per appointment.
- Consultation and appointment flows are linked in application logic and represented in the ER diagram.
