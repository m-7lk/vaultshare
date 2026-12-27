# VaultShare Requirements & Backlog (R01-R06)

## Required Outcomes Traceability
| ID | Requirement | Target Implementation | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| R01 | Sender accounts; anonymous recipients via link | Auth + session handling + public reveal route | Planned | Pending |
| R02 | Note <= 5,000 chars, expiry 10m-7d, optional passphrase | Input validation + hashed passphrase | Planned | Pending |
| R03 | Envelope encryption (per-note DEK, env KEK, key_id rotation) | Keyring/provider module + encryption wrapper | Planned | Pending |
| R04 | Secure random link token; store SHA-256 hash only | `secrets` token + `hashlib.sha256` lookup | Planned | Pending |
| R05 | Atomic one-time redemption under concurrency | PostgreSQL/Neon transaction + conditional update | Planned | Pending |
| R06 | Advisory sensitivity classifier + owner dashboard + revoke + audit log | Baseline/ML classifier + owner routes + redaction | Planned | Pending |

## Non-Functional Requirements (NFR)
- **NFR-01 (Security & Privacy):** Zero plaintext notes, passphrases, or raw link tokens in logs or analytics.
- **NFR-02 (Durability):** Persistent storage survives restarts/redeploys via Neon PostgreSQL.
- **NFR-03 (Concurrency):** At-most-once successful redemption under parallel requests.

## Known Gaps (Current Baseline)
- Initial repository setup (`m-7lk/vaultshare`) and `README.md` are in place; `docs/`, `app/` security/encryption modules, `tests/`, CI, and live deployment are still being built.