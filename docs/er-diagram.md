# ER Diagram

```mermaid
erDiagram
    USERS {
        int id PK
        string email
        string full_name
        string role
        bool is_active
        datetime created_at
    }

    REFRESH_TOKENS {
        int id PK
        int user_id
        string token_hash
        datetime expires_at
        bool revoked
    }

    AVAILABILITY_SLOTS {
        int id PK
        int doctor_id
        datetime start_time
        datetime end_time
        string slot_type
        string status
    }

    APPOINTMENTS {
        int id PK
        int patient_id
        int doctor_id
        int slot_id
        string status
        string idempotency_key
        string notes
    }

    CONSULTATIONS {
        int id PK
        int appointment_id
        int doctor_id
        int patient_id
        string status
        text summary
        text diagnosis
    }

    PRESCRIPTIONS {
        int id PK
        int consultation_id
        int doctor_id
        int patient_id
        string medication_name
        string dosage
        string frequency
        string duration
    }

    PAYMENTS {
        int id PK
        int appointment_id
        int patient_id
        int doctor_id
        int amount_cents
        string currency
        string provider
        string status
    }

    NOTIFICATIONS {
        int id PK
        int user_id
        string type
        string title
        text message
        bool is_read
    }

    AUDIT_LOGS {
        int id PK
        int actor_id
        string action
        string entity_type
        int entity_id
        text details
    }

    USERS ||--o{ REFRESH_TOKENS : has
    USERS ||--o{ AVAILABILITY_SLOTS : creates
    USERS ||--o{ APPOINTMENTS : books
    USERS ||--o{ APPOINTMENTS : attends
    USERS ||--o{ CONSULTATIONS : writes
    USERS ||--o{ CONSULTATIONS : receives
    USERS ||--o{ PRESCRIPTIONS : writes
    USERS ||--o{ PRESCRIPTIONS : receives
    USERS ||--o{ PAYMENTS : pays
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ AUDIT_LOGS : triggers

    AVAILABILITY_SLOTS ||--o| APPOINTMENTS : reserves
    APPOINTMENTS ||--o| CONSULTATIONS : results_in
    CONSULTATIONS ||--o{ PRESCRIPTIONS : emits
    APPOINTMENTS ||--o{ PAYMENTS : billed_by
```
