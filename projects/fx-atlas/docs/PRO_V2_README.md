# FX Atlas Pro 2.0

Local quantitative forex research and paper-trading application. Read-only provider adapters, chronological ML research, fixed strategy comparison, uncertainty diagnostics, independent risk gates and evidence passports. No broker integration, real-money orders, or guaranteed profit. Demo data is synthetic. A provider connection is not evidence of a profitable strategy.

## Run on Windows (PowerShell)

Extract the ZIP, open the `fx_atlas_pro` directory in VS Code. Python 3.11 or 3.12 recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:OMP_NUM_THREADS="1"
$env:OPENBLAS_NUM_THREADS="1"
.\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Initial demo uses no credentials. Use `Analyze` for research, `Paper cycle` for virtual ledger advancement. On Linux/macOS replace the Windows executable with `.venv/bin/python`. The application is unauthenticated and intended for single-user localhost only. Do not expose it publicly. Ctrl+C stops the server. Pause cancels pending entries, not existing positions. Existing positions are managed by subsequent valid paper cycles.

## Connect real data

Obtain your own API keys; entitlements, delays and quotas depend on the account. Set environment variables before starting/restarting the server. Never commit keys or include them in screenshots.

```powershell
$env:TWELVE_DATA_API_KEY="YOUR_KEY"
$env:ALPHA_VANTAGE_API_KEY="YOUR_KEY"
$env:TRADING_ECONOMICS_API_KEY="YOUR_KEY"
.\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Choose Connected data and Analyze. Market data uses Twelve Data hourly closed candles. Refresh indicative rate requests the provider's latest exchange rate separately, with timestamp and 180-second freshness check; this is not an executable bid/ask quote. News is cached for 15 minutes; the checkbox refreshes research every 15 minutes while the page stays open. It does not advance paper trades. Calendar uses high-importance events for the pair's countries for yesterday through three days ahead; events within one hour or estimated-time events on the current UTC date veto new entries. Empty/unavailable calendar or news blocks connected entries; no silent demo fallback. Coverage is not guaranteed. Optional fallback for calendar only: set `FX_CALENDAR_CSV` to your reviewed, current file (columns `time_utc,currency,impact,event`); remove the calendar API key to use it. The example CSV is old and deliberately unsuitable for connected paper entries. Supported pairs EUR/USD, GBP/USD, AUD/USD, NZD/USD. Prices/news may be delayed or missing; market-closure and outage behavior is conservative. Verify provider contracts and licensing before redistributing stored data or reports.

Provider documentation:
- https://twelvedata.com/docs/ and https://twelvedata.com/forex
- https://www.alphavantage.co/documentation/ (NEWS_SENTIMENT)
- https://docs.tradingeconomics.com/economic_calendar/country/ and https://docs.tradingeconomics.com/economic_calendar/schema/

## Local autonomous paper loop

```powershell
.\.venv\Scripts\python.exe run.py --mode connected --all --paper --watch --seconds 900
```

Omit `--paper` for read-only research; use `--pair EUR/USD` in place of `--all` to conserve quota. Each all-pair pass requests market candles and calendar for each pair, plus a cached monetary news feed; rate refreshes are extra. Keep the machine on and monitor quotas. Run only one active paper-advancement process per database. UI and CLI share SQLite. Each pair uses an independent virtual USD book of $10,000, not a single shared portfolio. Portfolio observatory is diagnostic only. The browser does not automatically read CLI results; load saved history/portfolio or refresh analysis. No hosted service or background process is included.

## Research lab and audit

- Fixed logistic candidate, histogram gradient boosting challenger, three expanding walk-forward folds with one-row label embargo. Target: next observed close direction; can span market gaps. No post-hoc model promotion.
- Causal volatility regimes use trailing 120 observations, past-only 85th percentile; EMA/ATR trend rule, RSI range rule. High volatility or strong challenger opposition vetoes new paper entries. Challenger strategy is tested in the arena, not automatically deployed.
- Five strategies replayed under identical price-only assumptions: fixed ML, adaptive challenger, trend, range, no trade. Costs doubled in stress replay. Reported results are exploratory, not independent final holdout performance. Backtests omit historical news/calendar, true bid/ask, financing/swaps and variable spreads. The historical arena does not reproduce live committee vetoes. Paper fills are retrospective next-bar replay, not observed executable fills. Losses can exceed stops. Current news gating on queued orders can use information later than the simulated open.
- Historical empirical 10th/90th percentile range of contiguous hourly returns and observed OOS coverage. No coverage guarantee. Brier score and reliability bins, regime-specific error, smoothed PSI drift diagnostics. No online retraining or auto promotion.
- Six coordinated deterministic analyst modules. News scores are provider context rather than trained predictive features. No fabricated consensus confidence, LLM, or independent autonomous language agents.
- Evidence passport contains model output, full bar snapshot, relevant news, calendar, policy, decision, pre/post paper book and timestamp. SHA-256 verifies content integrity but is not a signed or immutable audit log. Latest 100 scans retained, export JSON if needed. Provider data licensing applies.
- Cross-pair correlations use aligned contiguous returns from saved scans. Gross and net base exposure and common base-currency shock are diagnostic, not VaR or enforceable portfolio limits. Stale scans are labeled; notional estimates are not live valuations.

## Licensed historical research

CSV columns `time_utc,open,high,low,close`, at least 320 unique UTC hourly opening timestamps, positive finite OHLC and valid ranges. For a meaningful evaluation use much longer histories with multiple regimes, unseen holdout periods, point-in-time news and actual spread/fee assumptions. Only use data you may lawfully retain.

```powershell
.\.venv\Scripts\python.exe research_csv.py your_hourly_data.csv --output historical_report.json
```

This never touches the paper book. The report contains a digest, model metrics and strategy laboratory. No historical feed is included beyond the deterministic synthetic generator.

## Test and deployment

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Optional browser smoke: `pip install playwright`; `python -m playwright install chromium`; run from project root with `PYTHONPATH=.` (PowerShell `$env:PYTHONPATH='.'`) and `python scripts/browser_smoke.py`. The test uses an in-process API bridge, not an external server. Docker configuration is supplied: copy `.env.example` to `.env`, add keys locally, then `docker compose up --build`. Docker execution and live provider requests have not been tested in this environment. CI workflow supplied but not remotely executed. Do not publish the unauthenticated app. Public hosting would require auth, TLS, secret handling, operational monitoring and provider permissions.

## India and financial limitations

This application is research and paper simulation only, not a broker, investment advisor or signal service. Indian residents must comply with applicable RBI/SEBI requirements for permitted forex transactions and authorised venues/persons. No real execution, leverage, broker credentials, or order-routing functionality is included. See https://www.rbi.org.in/CommonPerson/english/scripts/FAQs.aspx?Id=3347 . Model predictions, simulated profits and drawdown limits do not establish real-market performance. Real data and extended forward paper validation remain necessary.
