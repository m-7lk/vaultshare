# Deployment & Release Notes

- Target free stack: Neon PostgreSQL (persistent storage) + Render Free (web service).
- Required environment variables: `DATABASE_URL`, `SESSION_SECRET`, `MASTER_KEY`, `ACTIVE_KEY_ID`.
- Verification checklist before final defense: live HTTPS URL, post-restart note decryption check, cold-start/sleep behavior notes, and known limits.
- Post-redeploy persistence check (2026-12-28 15:22:28 GMT): Fail / Open investigation — `GET /notes/{token}/meta` and `POST /notes/{token}/redeem` both returned `404 Not found` (`{"detail": "Note not found."}`) for token `uchJeTRna9YDvKGDwKt2FJmA_uR00F0DrZLpnimvdXQ` after service restart on Render (`vaultshare-gwjk.onrender.com`).
- Deployment notes: Live HTTPS URL verified (`vaultshare-gwjk.onrender.com`); free Render instance exhibits cold-start/sleep delays; authenticated demo account `vaultshare.demo+20261228@example.com` (`id: f0314451...`).