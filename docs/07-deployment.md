# Deployment & Release Notes

- Target free stack: Neon PostgreSQL (persistent storage) + Render Free (web service).
- Required environment variables: `DATABASE_URL`, `SESSION_SECRET`, `MASTER_KEY`, `ACTIVE_KEY_ID`.
- Verification checklist before final defense: live HTTPS URL, post-restart note decryption check, cold-start/sleep behavior notes, and known limits.
