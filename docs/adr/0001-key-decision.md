# ADR 0001: Database & Key Management Approach

- Status: Accepted (training iteration)
- Context: Local development and automated checks use SQLite with UTC normalization; production target in the guide is Neon PostgreSQL with Render Free.
- Decision: Keep envelope encryption and environment-based master keys while documenting PostgreSQL migration and concurrency verification as required production steps.
