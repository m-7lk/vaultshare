# Security & STRIDE Summary

- Trust boundaries: client/browser, FastAPI app server, database, and environment secret store.
- Cryptography: envelope encryption using per-note data keys wrapped by an environment-provided master key and key ID.
- Token handling: high-entropy tokens with SHA-256 digest persistence.
- Logging rule: no plaintext note content or raw tokens in audit/application logs.
- Remaining checks to expand: parallel PostgreSQL redemption race test, tampered ciphertext test, and CSRF/headers verification.

## Key Rotation and Recovery
- Active master key is identified by `key_id` and loaded from environment variables; older keys remain configured only for decrypting existing active notes during rotation.
- Losing the master key or its secure backup makes unconsumed ciphertext irrecoverable; no key material or `.env` files are ever committed.
- Post-recovery verification: confirm one unconsumed note decrypts cleanly and no secrets or tokens appear in logs.
