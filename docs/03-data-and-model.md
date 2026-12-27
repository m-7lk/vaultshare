# Data & Model Notes

- Storage entities: users, notes (owner_id, token_hash, ciphertext, wrapped_key, key_id, state timestamps), and audit events.
- Sensitivity advisor: advisory-only classifier (credential, personal data, ordinary text); never replaces encryption, expiry, or access rules.
- Evaluation status: synthetic dataset generation (600+ examples) and baseline vs. TF-IDF + Logistic Regression comparison pending full run.
