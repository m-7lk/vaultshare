# Testing Evidence

- Latest verified suite: `py -m pytest -v` -> `4 passed` (after fixing SQLite/UTC datetime comparison in `app/routes/notes.py`).
- CI workflow: `.github/workflows/ci.yml` runs `pytest -q` on `push` and `pull_request` to `main`.
- Latest CI run: https://github.com/m-7lk/vaultshare/actions/runs/52312944902 (commit: `9ee2922`, branch: `main`, status: Success in 26s, date: 2026-12-28).
- Verified live API flows (6 screenshots in repo root): health check (`200`), create note (`201`), redeem note (`200`), duplicate conflict (`409`), revocation & anti-enumeration (`200` / `404`), owner notes & audit logs (`200`).
- Remaining automated boundary tests (tracked as open items): concurrent PostgreSQL redemption, modified/tampered ciphertext, cross-owner revoke denial, and failed passphrase rate limits.
- Latest CI run: CI #23 (pass, 22s) on commit `c9bb82d` (`main`) — https://github.com/m-7lk/vaultshare/actions/runs/52326116190
- Local pytest run (`.venv`, Python 3.15 via Python Install Manager): `4 passed, 1 warning in 2.89s` (`StarletteDeprecationWarning` regarding `httpx2` only; does not block release).
- Known environment note: `404` responses on Render Free remain documented constraints.