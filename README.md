# Product portfolio · Kumar Satyam Tanti

I build small tools to test product decisions. Each project below includes a working example, its assumptions and a way to check the result.

[LinkedIn](https://www.linkedin.com/in/satyam-gangwal/) · [GitHub profile](https://github.com/krsatyam90/krsatyam90) · [Download the portfolio](https://github.com/krsatyam90/product-portfolio/archive/refs/heads/main.zip)

## Start here

**[Mixcheck](https://github.com/krsatyam90/mixcheck) · Growth analytics**  
Activation rises from 40% to 60%, even though both signup groups lose five percentage points. Change the sample counts or import a CSV to see how much of the change comes from the mix.

**[Fifteen or Fifty](https://github.com/krsatyam90/fifteen-or-fifty) · Voice ordering**  
A quantity error can be expensive even when the model is confident. Compare four confirmation rules on twelve simulated orders and inspect the mistakes each rule misses.

**[AutoPulse](https://github.com/krsatyam90/autopulse) · Automotive software**  
Review failed updates, unresolved issues and release decisions in a local FastAPI and SQLite workspace. [Read the rollout case](projects/autopulse/docs/PORTFOLIO_CASE_STUDY.md).

## More standalone repositories

| Project | What it does |
| --- | --- |
| [EvalOps](https://github.com/krsatyam90/evalops) | Checks paired model results for critical failures, task regressions and slow responses. |
| [ClearTrace](https://github.com/krsatyam90/cleartrace) | Replays conflicting payment events and sends exceptions to a review queue. |
| [Before the Fork](https://github.com/krsatyam90/before-the-fork) | Saves an exit reminder that expires when the directions may be stale. |
| [Queue Sense](https://github.com/krsatyam90/queue-sense) | Compares ticket routing errors with manual review volume. |
| [Forecast Bench](https://github.com/krsatyam90/forecast-bench) | Tests an invoice forecast against the last published exchange rate. |
| [Vehicle Recalls](https://github.com/krsatyam90/recalls) | Searches public US recall campaigns by vehicle model and year. |
| [FX Atlas](https://github.com/krsatyam90/fx-atlas) | Compares historical currency models and simulates paper trades locally. |

## Tools in this repository

Open `review.html` inside any of these folders to use your own JSON records. Each folder contains an example file and a command-line version.

- **Customer operations** · [Voice Map](projects/voice-map) · [Dispute Desk](projects/dispute-desk) · [Return Lens](projects/return-lens)
- **Quality review** · [Claim Check](projects/claim-check) · [Site Signal](projects/site-signal) · [Cell Watch](projects/cell-watch)
- **Learning and careers** · [CareerBridge](projects/careerbridge) · [First Task](projects/firsttask) · [Recall Check](projects/recall-check)

## Run locally

[Open the portfolio](https://krsatyam90.github.io/product-portfolio/) or save [index.html](index.html) and open it by itself in a browser. The tour, images and four recordings are embedded. If the browser starts silently, choose Unmute. Project demos open online from the downloaded page. The introduction, résumé and portfolio search work offline. Public data lookups need internet access. AutoPulse and FX Atlas have separate server setup instructions in their repositories.

To try a command-line example with Node.js 20 or later, run the following from the portfolio root.

```sh
cd projects/voice-map
node analyze.js example.json
node test.cjs
```

[Automated checks](.github/workflows/examples.yml) cover the portfolio and its browser demos. Sample results illustrate product trade-offs and do not represent customer outcomes.
