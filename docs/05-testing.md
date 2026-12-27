# Testing Evidence

- Latest verified suite: `py -m pytest -v` -> `4 passed` (after fixing SQLite/UTC datetime comparison in `app/routes/notes.py`).
- CI workflow: `.github/workflows/ci.yml` configured to run `pytest -q` on `push` and `pull_request` to `main`.
- Pending boundary tests: concurrent DB redemption, invalid/tampered ciphertext, cross-owner revoke, and failed passphrase rate limits.
