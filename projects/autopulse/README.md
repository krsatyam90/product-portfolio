# AutoPulse

Would you expand a software rollout if 982 out of 1,000 vehicles updated successfully? I built AutoPulse to put the failed updates, open blockers and the decision to proceed in one review.

[Read my decision](docs/PORTFOLIO_CASE_STUDY.md) · [Product brief](docs/PRODUCT_BRIEF.md) · [Pilot plan](docs/VALIDATION_AND_GTM.md)

## Run on Windows

Open PowerShell in this folder. Use Python 3.11 and choose two different passwords.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:AUTOPULSE_EDITOR_PASSWORD="replace-with-a-strong-unique-password"
$env:AUTOPULSE_VIEWER_PASSWORD="replace-with-another-strong-password"
.\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and sign in as editor or viewer. A fresh database seeds only synthetic opportunities; interviews, pilot trials, feedback and release records are empty. To keep separate demos, set `AUTOPULSE_DB` to a different file path before starting. No API key required. The `analytics` route retains the Phase 2 dashboard, `legacy` retains the Phase 3 interface, and `/docs` is API documentation. Use only sanitized demo content in static assets.

## Model reproduction (optional)
Run these scripts in order. `python train.py`, `python advanced.py`, `python complaints.py`, `python build.py`. These scripts reproduce the original offline pipelines and Phase 2 dashboard. Existing workspace opportunity records are not replaced when data files are regenerated. See PHASE2.md for original limitations. Public complaint importer requires internet; it was not live-tested here. Review and redact data before using it. The ML benchmark, sensitivity and anomaly data are precomputed; no live model serving or field validation.

## Test and deploy
Install `python -m pip install -r requirements-dev.txt` and run `python -m pytest -q`. `node --check web/assets/app.js` is optional if Node is installed. Dockerfile and compose.yaml support containerization. Copy `.env.example` to `.env` and set strong distinct secrets. See `docs/DEPLOYMENT.md` for hosted pilot guidance. Container runtime and live hosting have not been verified.

## Public recall records

Open **US recall search** in the sidebar. The lookup sends make, model and year to NHTSA. The results stay separate from the simulated fleet. Verify dates and applicability before drawing conclusions.

[Earlier model experiments](PHASE2.md) and [workspace notes](PHASE3.md) document the previous versions.
