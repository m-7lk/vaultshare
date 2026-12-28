# Deployment & Release Notes

- Live URL: https://vaultshare-gwjk.onrender.com
- Stack: Render Free (web service) + Neon Free (persistent PostgreSQL).
- Required environment variables (names only, no secrets): `DATABASE_URL`, `SESSION_SECRET`, `MASTER_KEY`, `ACTIVE_KEY_ID`.

| Check | Commit | Result | Notes |
| --- | --- | --- | --- |
| `/health` | `9ee2922` | 200 | Verified on live service |
| Core workflow | `9ee2922` | Pass | Create, redeem, duplicate 409, revoke, audit logs |
| Post-redeploy persistence | `9ee2922` | Pending re-check | Confirm unconsumed note survives redeploy & decrypts |

- Free-plan limits: Render Free may sleep after idle time (cold starts) and uses ephemeral local disk; keep state in Neon and avoid paid workers/keep-alive traffic.