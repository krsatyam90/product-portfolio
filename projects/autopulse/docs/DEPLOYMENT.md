# Deployment and operating guide

## Local or Docker
See README for Windows launch. For Docker, install Docker Desktop, copy .env.example to .env and set both secrets. Run `docker compose up --build -d`, then open http://127.0.0.1:8000. `docker compose logs -f` shows server logs. `docker compose down` stops the app; do not use `-v` unless you intend to delete its data. Docker was not available in the build environment, so the image and Compose configuration have not been executed.

## Hosted pilot (not performed)
Use a container-capable host supporting persistent volumes and HTTPS. Push the extracted autopulse directory as the repository root (exclude .env and database). Build Dockerfile, use port 8000, mount a writable persistent volume at /data for UID 10001, configure AUTOPULSE_EDITOR_PASSWORD and AUTOPULSE_VIEWER_PASSWORD as distinct secret variables, and health check /healthz. If the host injects a port, configure it to route to 8000 or change the runtime command. Keep a separate demo database and require an access gateway/VPN for the entire service, including /analytics and /docs. Verify TLS, startup, login, role restrictions, persistence after restart, secret rotation, backup/restore and access logs before inviting a participant. No deployment URL exists until you provision an account and deploy. Hosting charges depend on the provider.

## Security and data boundaries
The application is a single-workspace prototype with two shared roles and eight-hour bearer sessions. Not multi-tenant or production-ready. The analytics page and legacy UI are publicly routed; the API requires authorization except login and health. Never embed private data in the static analytics assets. Add individual identity/SSO, tenant isolation, login throttling, authorization tests, privacy retention/deletion policy, HTTPS and monitoring before commercial use. Do not expose the service directly to the Internet without the access gateway. No rate limiter or independent security audit is included. Do not enter PII, VINs or employer-confidential material. Back up the database using SQLite's backup API, not an unsafe live file copy. Store backups securely. Example: `python -c "import sqlite3; s=sqlite3.connect('workspace.db'); d=sqlite3.connect('backup.db'); s.backup(d); d.close(); s.close()"` (adjust path for AUTOPULSE_DB). Test restore on a separate workspace.

## Release checklist
- API tests pass (`python -m pytest -q`), JS syntax checks pass.
- Validate frontend with editor and viewer, empty and populated states, mobile viewport.
- Test container build and deployment on chosen host, health, logs, auth gateway and persistent storage.
- Record release version, known limitations, rollback plan. Keep previous source and a verified backup. Do not run schema downgrades without a migration plan.
