# Architecture Overview

- Components: FastAPI routes, security/crypto module, SQLAlchemy models, advisory sensitivity classifier, and audit logging.
- Trust boundaries: client/browser, application server, database, and environment-managed secrets.
- Critical flow: sender creates note -> token hash stored -> recipient previews (GET) -> atomic redemption (POST) clears ciphertext/wrapped key.
- Tradeoffs: SQLite used for rapid local verification; PostgreSQL (Neon) and managed hosting (Render) targeted for production persistence.
