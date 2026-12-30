# Kumar Satyam Tanti

**Machine learning engineer moving into product management · Bengaluru, India**

[LinkedIn](https://www.linkedin.com/in/satyam-gangwal/) · [GitHub](https://github.com/krsatyam90) · [Download all demos](https://github.com/krsatyam90/product-portfolio/archive/refs/heads/main.zip)

My work in automotive testing taught me to ask what a passing test actually proves. I keep coming back to that question in product work. A speech model can be confident and still order the wrong quantity. A bank can confirm a debit while the bill is still unpaid.

## Standalone repositories

[AutoPulse](https://github.com/krsatyam90/autopulse) · [Before the Fork](https://github.com/krsatyam90/before-the-fork) · [ClearTrace](https://github.com/krsatyam90/cleartrace) · [EvalOps](https://github.com/krsatyam90/evalops) · [Fifteen or Fifty](https://github.com/krsatyam90/fifteen-or-fifty) · [Forecast Bench](https://github.com/krsatyam90/forecast-bench) · [FX Atlas](https://github.com/krsatyam90/fx-atlas) · [Mixcheck](https://github.com/krsatyam90/mixcheck) · [Queue Sense](https://github.com/krsatyam90/queue-sense) · [Vehicle Recalls](https://github.com/krsatyam90/recalls)

## Where to start

| Study | My decision | How to check it |
| --- | --- | --- |
| [Mixcheck](projects/mixcheck/) | Would I expand a rollout if activation rose 20 points but fell in both groups? | Import signup counts, hold the mix steady and export a decision brief. |
| [Fifteen or fifty?](projects/fifteen-or-fifty/) | Ask for confirmation when a quantity looks unusually expensive, even if the speech score is high. | Change the threshold from ₹5,000 to ₹3,000 and look at order G. |
| [Before the fork](projects/before-the-fork/) | Save the exit instruction before the rider loses signal. | Let the instruction age, then close the suggested exit. |
| [ClearTrace](projects/cleartrace/) | Show customers what the bank confirmed and keep conflicting payment records visible. | Replay a debit and compare a posting with a reversal. |

These are independent case studies with fictional data. Download the ZIP, extract it and open `index.html` to run the demos in your browser. The case studies below are also readable directly on GitHub.

## Fifteen or fifty?

[![A shopkeeper orders 15 cartons but the draft says 50](projects/fifteen-or-fifty/counter.svg)](projects/fifteen-or-fifty/)

On my 12 sample orders, a confidence check alone caught one of four mistakes. Adding a ₹5,000 check against the usual order caught three. The cost was three extra interruptions. I’d test whether shopkeepers actually correct more errors before asking everyone to confirm more often.

[Read the full study](projects/fifteen-or-fifty/) · [Reproduce the calculation](projects/fifteen-or-fifty/replay.py)

## Before the fork

[![Metro guidance for a fictional Bengaluru journey](projects/before-the-fork/fork.svg)](projects/before-the-fork/)

I’d measure the share of riders who leave through the correct exit on their first try. A tap on a directions card can’t tell me whether they reached the right side of the road.

[Read the navigation study](projects/before-the-fork/) · [Check the sample size](projects/before-the-fork/planning.py)

## Model decisions

| Experiment | What changes the recommendation? | Refresh |
| --- | --- | --- |
| [Queue Sense](projects/queue-sense) | Raising the routing threshold can reduce wrong transfers while increasing manual work. Inspect the 12 labelled examples. | Public GitHub issue titles |
| [Forecast Bench](projects/forecast-bench) | The simple baseline wins on the saved 30-observation evaluation. Change the training window to test stability. | Frankfurter daily USD/INR history |

**Start here** · [Download ZIP](https://github.com/krsatyam90/product-portfolio/archive/refs/heads/main.zip), extract it and open index.html. The two models run in the browser. For public data, run `python serve.py` in the relevant experiment folder and open the printed address. Each data view refreshes on request.

[Run and test guide](RUNBOOK.md) · [Vehicle recall lookup](projects/recalls) · [Odia practice](projects/firsttask) · [Evidence planner](projects/careerbridge)

## ClearTrace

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
| [EvalOps](projects/evalops) | When is an AI release ready? | Paired evaluation tool and release checks |
| [CareerBridge AI](projects/careerbridge) | What work sample would demonstrate a missing skill? | Interactive evidence planner and proposed experiment |
| [First Task](projects/firsttask) | Can a new worker learn a transcription task in Odia? | Odia practice and usability plan |

## Decision labs

[Read the seven visual studies in one PDF](Portfolio-Field-Studies.pdf) · [Download the portfolio](https://github.com/krsatyam90/product-portfolio/archive/refs/heads/main.zip)

Open `review.html` in each folder to import your own JSON records, or run `node analyze.js example.json` to generate a report. Each simulation lets you change two assumptions and inspect the individual records. The results come from fictional examples. Each folder includes a standalone demo, a test and a three-page case study.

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

Choose **Play welcome** for a 17-second narrated introduction or **Read welcome** for the text. Replay repeats the entrance. The guide uses 40 poses rendered in Blender. The guide stays still when reduced motion is enabled. Keep the `studio` folder alongside `index.html` for the artwork, motion and audio.

Download the repository as a ZIP, extract it and open [index.html](index.html) in a browser. Keep the projects folder beside it for the interactive studies and ClearTrace links. The résumé and keyword-based portfolio assistant work offline. External links require internet access. AutoPulse and FX Atlas have separate setup guides.

[More engineering projects](https://github.com/krsatyam90)
