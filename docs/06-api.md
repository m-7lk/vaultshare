# API & Operations Contract

- Health check: `GET /health`
- Interactive docs: `GET /docs`
- Notes workflow: create note, preview metadata, atomic redeem, owner revoke, and owner audit log (no plaintext).
- Operations: run migrations before startup, keep secrets in environment variables, and document rollback to previous verified commit.
