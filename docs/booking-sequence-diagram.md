# Booking Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    participant P as Patient Client
    participant API as FastAPI Backend
    participant DB as Database
    participant C as Cache
    participant N as Notification Store
    participant A as Audit Log

    P->>API: POST /api/v1/auth/login
    API->>DB: validate credentials
    DB-->>API: user + role
    API-->>P: access + refresh tokens

    P->>API: POST /api/v1/appointments
    API->>DB: check idempotency_key
    alt replay detected
        DB-->>API: existing appointment
        API-->>P: 200 replay response
    else new booking
        API->>DB: verify availability slot
        API->>DB: create appointment + mark slot booked
        API->>A: write appointment_created event
        API->>N: create patient + doctor notifications
        API->>C: invalidate appointments:list cache
        DB-->>API: persisted appointment
        API-->>P: 201 appointment payload
    end

    P->>API: GET /api/v1/appointments
    API->>C: lookup cache key
    alt cache hit
        C-->>API: cached payload
        API-->>P: 200 + X-Cache: HIT
    else cache miss
        API->>DB: query filtered appointments
        DB-->>API: appointment list
        API->>C: store payload with TTL
        API-->>P: 200 + X-Cache: MISS
    end
```
