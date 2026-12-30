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
@'

## Live Deployment & Verification
- Live API: https://vaultshare-gwjk.onrender.com (PostgreSQL / Neon)
- Fix applied in commit `4f7768a`: resolved offset-naive/offset-aware datetime comparison in `redeem_note` (`synchronize_session=False` + UTC).
- Verified flows: note creation (`201`), one-time redemption (`200`), duplicate conflict (`409`), owner notes & audit logs (`200`), revocation (`200`), post-revoke redeem anti-enumeration (`404`), and health check (`200`).
 ### API Verification Screenshots
Uploaded to the repository root (`WhatsApp Image 2026-12-28 at ...`):
- Health check (`200`)
- Create note (`201`)
- Redeem note (`200`)
- Duplicate conflict (`409`)
- Revocation & anti-enumeration (`200` / `404`)
- Owner notes & audit logs (`200`)
## Demo Video
[VaultShare Walkthrough](https://drive.google.com/file/d/1gLcFo_qbfir7Gw7hu7dhkFRrmfSz3rPA/view?usp=sharing)
