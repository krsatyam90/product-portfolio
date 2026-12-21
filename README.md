# Kumar Satyam Tanti
**AI engineering and product management · Bengaluru**

I build prototypes to explore decisions in payments, automotive software and AI products. Each study identifies what evidence would change my recommendation.

## New case study · [Before the Fork](projects/before-the-fork/)

Which exit should a metro rider take when the signal drops? [Read the independent Google Maps proposal](projects/before-the-fork/) and try the offline prototype. Includes a pilot design, sample-size calculation and 32 simulated decision checks.

[![Before the Fork — a saved exit instruction on a fictional Bengaluru metro trip](projects/before-the-fork/fork.svg)](projects/before-the-fork/)

## Voice ordering · [Fifteen or fifty?](projects/fifteen-or-fifty/)

A shopkeeper asks for 15 cartons of milk. Her voice assistant hears 50. [Choose when to interrupt her](projects/fifteen-or-fifty/), then test your decision against 12 fictional orders.

[![Voice ordering case study with an illustrated ₹16,800 quantity error](projects/fifteen-or-fifty/counter.svg)](projects/fifteen-or-fifty/)

## Model decisions

| Experiment | What changes the recommendation? | Refresh |
| --- | --- | --- |
| [Queue Sense](projects/queue-sense) | Raising the routing threshold can reduce wrong transfers while increasing manual work. Inspect the 12 labelled examples. | Public GitHub issue titles |
| [Forecast Bench](projects/forecast-bench) | The simple baseline wins on the saved 30-observation evaluation. Change the training window to test stability. | Frankfurter daily USD/INR history |

**Start here** · [Download ZIP](https://github.com/krsatyam90/product-portfolio/archive/refs/heads/main.zip), extract it and open index.html. The two models run in the browser. For public data, run `python serve.py` in the relevant experiment folder and open the printed address. Each data view refreshes on request.

[Run and test guide](RUNBOOK.md) · [Vehicle recall lookup](projects/recalls) · [Odia practice](projects/firsttask) · [Evidence planner](projects/careerbridge)

## Featured project — ClearTrace

What should a payment app show when a bank confirms a debit but the card issuer has yet to confirm the credit?

[Open the eight-page case study](projects/cleartrace/case-study.pdf) · [Explore the code and tests](projects/cleartrace) · [Review the metric query](projects/cleartrace/metrics.sql)

[![ClearTrace payment timeline, receipt redesign, operations workflow and synthetic experiment](projects/cleartrace/preview.png)](projects/cleartrace/case-study.pdf)

With capacity for 50 reviews, the model identified 34 repeat attempts versus 19 for oldest first. It still missed 111 of 145 attempts. That is why I would give every customer the clearer receipt. These are synthetic results and do not measure avoided losses.

## Project directory

| Project | Product decision | Evidence |
| --- | --- | --- |
| [ClearTrace](projects/cleartrace) | Which unresolved payments should an analyst review first? | Offline demo, SQL, simulated model comparison |
| [AutoPulse AI](projects/autopulse) | Which infotainment issues should block a release? | Local prototype, synthetic telemetry, API tests |
| [FX Atlas](projects/fx-atlas) | When should a research tool withhold a signal? | Paper simulation, data checks, no broker execution |
| [EvalOps](projects/evalops) | When is an AI release ready? | Interactive concept and evaluation plan |
| [CareerBridge AI](projects/careerbridge) | What work sample would demonstrate a missing skill? | Interactive evidence planner and proposed experiment |
| [First Task](projects/firsttask) | Can a new worker learn a transcription task in Odia? | Odia practice and usability plan |

## Decision labs

[Read the seven visual studies in one PDF](Portfolio-Field-Studies.pdf) · [Download the portfolio](https://github.com/krsatyam90/product-portfolio/archive/refs/heads/main.zip)

Each simulation lets you change two assumptions and inspect the individual records. The results come from fictional examples. Each folder includes a standalone demo, a test and a three-page case study.

| Study | Decision | Visual |
| --- | --- | --- |
| [Dispute Desk](projects/dispute-desk) | Which dispute should get the next review slot? | [PDF](projects/dispute-desk/case-study.pdf) |
| [Cell Watch](projects/cell-watch) | Does one low reading justify a workshop visit? | [PDF](projects/cell-watch/case-study.pdf) |
| [Site Signal](projects/site-signal) | Can an average hide a struggling site? | [PDF](projects/site-signal/case-study.pdf) |
| [Return Lens](projects/return-lens) | Where would better sizing information help most? | [PDF](projects/return-lens/case-study.pdf) |
| [Recall Check](projects/recall-check) | Who still needs practice after finishing a lesson? | [PDF](projects/recall-check/case-study.pdf) |
| [Claim Check](projects/claim-check) | Can a cited answer still be wrong? | [PDF](projects/claim-check/case-study.pdf) |
| [Voice Map](projects/voice-map) | Is the loudest issue the most widespread? | [PDF](projects/voice-map/case-study.pdf) |

## Run the portfolio

Download the repository as a ZIP, extract it and open [index.html](index.html) in a browser. Keep the projects folder beside it for the interactive studies and ClearTrace links. The résumé and keyword-based portfolio assistant work offline. External links require internet access. AutoPulse and FX Atlas have separate setup guides.

[More engineering projects](https://github.com/krsatyam90)
