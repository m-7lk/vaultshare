# VaultShare

Encrypted, expiring, one-time notes application built with FastAPI and SQLAlchemy, with an advisory sensitivity classifier and audit logging.

## Core Requirements Covered (R01-R06)
- Sender accounts and anonymous recipient redemption links.
- Note creation up to 5,000 characters, expiry from 10 minutes to 7 days, and optional passphrase.
- Envelope encryption with per-note data keys and environment-based master keys.
- Secure random link tokens with SHA-256 hash storage.
- Atomic one-time redemption and owner revocation.
- Advisory sensitivity classifier and owner audit log without plaintext.

## Local Setup & Run
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

## Run Tests
py -m pytest -v

## Environment Variables (Examples Only)
- DATABASE_URL
- SESSION_SECRET
- MASTER_KEY / ACTIVE_KEY_ID
