# CyberKavach AI

CyberKavach AI is the on-premises, bilingual investigation and digital-forensics platform specified for the Amroha Police Cyber Cell. This repository implements the documented seven-layer architecture: ingestion, PostgreSQL/Neo4j/Redis storage, graph intelligence, ForensIQ orchestration, forensic tool wrappers, FastAPI business logic, and the React officer console.

## Security boundary

- The application is designed for an intranet-only deployment behind Nginx TLS.
- Raw evidence and victim PII are never sent to an AI provider. External AI receives only anonymised prompts and structured technical findings.
- Evidence is accepted only after client/server SHA-256 agreement and is re-verified before every forensic job.
- External VirusTotal/OSINT calls can be disabled per forensic job.
- The repository contains no credentials, operational case data, or pre-seeded personal data.

## Start the complete stack

Prerequisites are Docker 25+ and Docker Compose 2+ on an Ubuntu 24.04 host with LUKS-encrypted mounts at `/mnt/secure/evidence` and `/mnt/secure/forensic_outputs`.

1. Copy `.env.example` to `.env` and replace every `CHANGE_ME` value.
2. Create the RS256 private/public JWT key pair and Docker secrets described in `secrets/README.md`.
3. Run `docker compose up --build`.
4. Create the first admin by setting `CK_DEV_ADMIN_PASSWORD` for the first boot only, then remove it after login and password rotation.

For local Compose, the console is served at `http://localhost:8080`. API documentation is available to administrators at `/api/docs` inside the intranet.

## Implemented stack

- React 18, Tailwind 3, vis-network, Leaflet-ready heatmap view, Recharts, and i18next.
- FastAPI 0.110, Pydantic 2, SQLAlchemy/Alembic, PyJWT RS256, Argon2id, DOCX/PDF report generation.
- PostgreSQL 15, Neo4j 5, Redis 7, Nginx, graph worker, ForensIQ orchestrator, and ForensIQ tools container.
- ForensIQ plans and wrappers for memory dumps, disk images, APKs, packet captures, logs, e-mail artefacts, documents, and unknown binaries.

## Local secrets

Generate RS256 keys:

```powershell
.\scripts\generate-jwt-keys.ps1
```

Generate a Fernet key for encrypted PII storage:

```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Set `CK_PII_ENCRYPTION_KEY` and `CK_DEV_ADMIN_PASSWORD` before first development startup.

## Development

Backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m compileall app
python -m unittest discover tests
uvicorn app.main:app --reload
```

Frontend:

```powershell
cd frontend
npm install
npm run build
```

Forensic tools are invoked only through allow-listed argument arrays; no officer input is interpolated into a shell command. If a required binary or API key is unavailable, that step is recorded as failed or skipped and the report explicitly identifies the partial result.
