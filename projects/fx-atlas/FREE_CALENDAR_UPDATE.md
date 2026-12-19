# FX Atlas Ultimate 3.1 — free calendar update

Stop the running application. Extract this update directly into the existing fx_atlas_ultimate directory and allow replacement of matching files. Keep a backup. No new dependencies. In the same PowerShell terminal as your market and news environment variables, run:

```powershell
$env:FX_CALENDAR_PROVIDER="forexfactory"
.\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Select Connected data and Analyze. Inspect the Economic Calendar and risk reasons. No credentials are bundled. FRED and OpenAI remain optional; free market/news plans may be limited. The weekly calendar has no guaranteed coverage or actual releases; missing/invalid data fails closed. Cached records expire after 15 minutes. The adapter was tested with fixtures, not a live request from the app.
