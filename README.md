# VaultShare

Encrypted, expiring, one-time note sharing project (`m-7lk/vaultshare`).

## Current Status
- Baseline repository on `main` with initial setup and environment template.
- Local SQLite database (`vaultshare.db`) exists for local development only; target is PostgreSQL (Neon) with envelope encryption.

## Setup & Environment
1. Copy `.env.example` to `.env` and fill in required environment variables (never commit `.env`).
2. Install dependencies: `pip install -r requirements.txt`

## Requirements Status (R01-R06)
- **R01** (Sender accounts & anonymous recipients): In progress / pending verification.
- **R02** (Note limits, expiry 10m-7d, optional passphrase): Pending.
- **R03** (Envelope encryption & key rotation): Pending.
- **R04** (Secure tokens & SHA-256 hash storage): Pending.
- **R05** (Atomic one-time redemption): Pending.
- **R06** (Sensitivity advisor, dashboard, revoke, audit log): Pending.