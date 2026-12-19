# AutoPulse AI v6.0

## Public data without keys

Open **US recall search** in the sidebar to look up NHTSA campaigns by vehicle. The query sends only make, model and year. These records stay separate from the simulated fleet. Start the local server as described below and open [the public data view](http://127.0.0.1:8000/public-view). Refresh manually and verify dates.

Automotive product intelligence and operations — independent portfolio prototype.

## Run on Windows (Python 3.11 recommended)
Extract the ZIP; open the `autopulse` directory in VS Code. In PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:AUTOPULSE_EDITOR_PASSWORD="replace-with-a-strong-unique-password"
$env:AUTOPULSE_VIEWER_PASSWORD="replace-with-another-strong-password"
.\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and sign in as editor or viewer. Existing Phase 3 databases remain compatible. A fresh database seeds only synthetic opportunities; interviews, pilot trials, feedback and release records are empty. To keep separate demos, set `AUTOPULSE_DB` to a different file path before starting. No API key required. The `analytics` route retains the Phase 2 dashboard, `legacy` retains the Phase 3 interface, and `/docs` is API documentation. Use only sanitized demo content in static assets.

## Model reproduction (optional)
From this folder: `python train.py`, `python advanced.py`, `python complaints.py`, `python build.py`. These scripts reproduce the original offline pipelines and Phase 2 dashboard. Existing workspace opportunity records are not replaced when data files are regenerated. See PHASE2.md for original limitations. Public complaint importer requires internet; it was not live-tested here. Review and redact data before using it. The ML benchmark, sensitivity and anomaly data are precomputed; no live model serving or field validation.

## Test and deploy
Install dev requirements and run `python -m pytest -q`. `node --check web/assets/app.js` is optional if Node is installed. Dockerfile and compose.yaml support containerization. Copy `.env.example` to `.env` and set strong distinct secrets. See `docs/DEPLOYMENT.md` for hosted pilot guidance. Container runtime and live hosting have not been verified.

## Phases
- 1–3: preserved baseline dashboard, ML/NLP experiments and full-stack opportunity workflow.
- 4: redesigned responsive product workspace, vehicle schematic, model evidence, roadmap and release review.
- 5: PRD, discovery, paired pilot trials, feedback, product strategy and economics scenario.
- 6: Docker and Compose config, tests, deployment/operating guide. Public deployment and actual user research require external accounts and willing participants.

## Product artifacts
`docs/PRODUCT_BRIEF.md` — PRD, scope, RICE and metrics; `docs/VALIDATION_AND_GTM.md` — discovery and pilot protocol, commercialization hypotheses; `docs/DEPLOYMENT.md` — deployment and security checklist; `docs/PORTFOLIO_CASE_STUDY.md` — demo and interview guide. See PHASE2.md and PHASE3.md for earlier iterations. This is not a safety system or a production SaaS service. All bundled telemetry and example complaints are synthetic unless explicitly replaced and documented. No market validation, actual beta users or production safety claims.


## Local checks
Run the tests in tests/test_api.py with the development dependencies installed. Tests use an isolated database.
