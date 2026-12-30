# Dispute Desk

Assign cases in deadline order to the first available reviewer. Times are minutes from now. All reviewers start free. The output estimates late work without modifying a queue.

Open [review.html](review.html) from the extracted repository to edit records and export results. Use [example.json](example.json) for the input format. The sample is fictional.

For batch processing, use Node.js 20 or later.

```sh
node analyze.js example.json > report.json
node test.cjs
```

The optional second argument sets reviewers (1 to 100, default 2).


## Which dispute should get the next review slot?

A customer has supplied a bank reference twice. The oldest ticket is easy to find. The ticket that will miss its review window is harder to spot.

[Visual case study](case-study.pdf) · [Interactive source](index.html) · [Scenario tests](test.cjs)

Download the folder and open index.html locally. Move the two sliders, inspect the records, then export a snapshot. No dependencies or account required. Run `node test.cjs` to check the default outputs and every slider combination.

## Cases that miss the review window

Available reviewers = 2 · Minutes per review = 30. Simulated data.

| Policy or slice | Result |
| --- | ---: |
| Oldest first | 4 |
| Earliest deadline | 0 |

With two reviewers and half-hour reviews, sorting by deadline takes late cases from four to zero. The trade-off is how long an older case may wait.

Eight cases enter one queue. Each reviewer handles one case at a time. A case is late when its completion time exceeds the remaining minutes. Ties keep arrival order.

## Decision

Start with a deadline sort and show the payment reference on every handoff. Keep a separate escalation path for disputed records.

Compare matched shifts with identical staffing. Track late reviews, reopened cases and the oldest unresolved complaint. Reject a rollout if older cases start to starve.

The simulation assumes equal service times and no new arrivals. Its deadlines have no regulatory meaning.

## Context

[Reserve Bank of India · BBPS Directions](https://www.rbi.org.in/SCRIPTS/BS_ViewMasDirections.aspx?id=12616) — The BBPS directions describe the use of a transaction reference in dispute handling. The time budgets below are internal examples.
