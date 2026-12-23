# Running the portfolio

Extract the entire repository first. Use Python 3.11 or 3.12 for the local servers. Keep the servers on localhost. Press Ctrl+C in the terminal to stop a server.

| What to try | Start here | What to check |
| --- | --- | --- |
| Portfolio and EvalOps | Open index.html | Ask about Queue Sense. In EvalOps, adjust the maximum unsafe acceptance rate. |
| ClearTrace | Open projects/cleartrace/index.html | Compare the two queues. Run `node test.cjs` and `python verify.py` in its folder. |
| First Task and CareerBridge | Open index.html in either project folder | Check an Odia phrase or edit the evidence text. Audio depends on available voices. |
| Seven decision labs | Open each lab’s index.html | Change the assumptions, reset and export JSON. Run `node test.cjs` in the lab folder. |
| Queue Sense | In projects/queue-sense run `python serve.py` | Visit http://127.0.0.1:8011 and try public issue titles. Only titles are retrieved for display. The text you type stays local. |
| Forecast Bench | In projects/forecast-bench run `python serve.py` | Visit http://127.0.0.1:8012 and refresh the daily series. Compare it with the saved sample. |
| US vehicle recalls | In projects/recalls run `python serve.py` | Visit http://127.0.0.1:8013 and check the sample model year. |
| AutoPulse | [Local setup](projects/autopulse) | Set distinct local passwords for the viewer and editor. Open the recall search from the sidebar. |
| FX Atlas | [Local setup](projects/fx-atlas) | Use demo mode and the daily benchmark. Load Federal Reserve announcements independently. |

Both larger apps default to port 8000. To run them together, use port 8001 for one of them. For the browser checks, install Playwright with `python -m pip install playwright` and `python -m playwright install chromium`, then run `python test_portfolio.py`. Use a separate environment in each larger application and install both requirements.txt and requirements-dev.txt before running `python -m pytest -q` there.

## Data boundaries

Public sources refresh only on request. Each source can impose limits or be temporarily unavailable. Check observation and release dates before interpreting a result. A download timestamp is not the publication time.

- [GitHub issues](https://docs.github.com/en/rest/issues/issues) supply optional examples for Queue Sense. They have no ground-truth labels in this project.
- [Frankfurter](https://frankfurter.dev/) supplies published reference rates. The saved sample covers June to December 2026. The benchmark excludes transaction costs and is for model comparison.
- [Federal Reserve RSS](https://www.federalreserve.gov/feeds/feeds.htm) contains official monetary policy releases. It is not a general news service.
- [NHTSA](https://www.nhtsa.gov/nhtsa-datasets-and-apis) returns model-level US recall campaigns. Check individual applicability with the manufacturer.

The existing connected FX strategy still requires authenticated market and news sources. Neither public reference data nor the offline simulations are used to place orders.


## Updating the offline page

Edit knowledge.json, retrieval.js or interactive.js and run `python rebuild.py` from the repository root. The script refreshes the embedded notes and downloads from artifacts/ and preserves the existing public résumé. Run `node check_search.cjs` after any change. For the voice-ordering study, run `python projects/fifteen-or-fifty/replay.py` and `node projects/fifteen-or-fifty/test.cjs`.
