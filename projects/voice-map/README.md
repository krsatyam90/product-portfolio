# Voice Map

Each row is one message. Pick the next theme that reaches the most additional accounts, ignoring repeat messages. Ties are alphabetical. This is a greedy selection, so it can miss the best combination. Use anonymous account IDs.

Open [review.html](review.html) from the extracted repository to edit records and export results. Use [example.json](example.json) for the input format. The sample is fictional.

For batch processing, use Node.js 20 or later.

```sh
node analyze.js example.json > report.json
node test.cjs
```

The optional second argument sets theme slots (1 to 100, default 2).


## Is the loudest issue the most widespread?

A repeated complaint travels from chat to email and then to a ticket. It appears three times in the export. The operations lead wants to hear from more customers.

[Visual case study](case-study.pdf) · [Interactive source](index.html) · [Scenario tests](test.cjs)

Download the folder and open index.html locally. Move the two sliders, inspect the records, then export a snapshot. No dependencies or account required. Run `node test.cjs` to check the default outputs and every slider combination.

## Distinct accounts represented

Themes to investigate = 2 · Extra contacts from one account = 10. Simulated data.

| Policy or slice | Result |
| --- | ---: |
| Most messages | 8 |
| Most unique accounts | 10 |

Login generates 13 messages from two accounts. Choosing export and search reaches ten distinct accounts, with one account shared by both themes.

Count messages and unique account IDs within each theme. Select the top themes, then deduplicate accounts across the selected set. Ties follow input order.

## Decision

Show reach and repeated effort side by side. Route urgent complaints separately so a rare high-severity issue remains visible.

Blind reviewers to the ranking method, compare themes against interview notes and sample customers who never contacted support. Track repeat contacts after a fix.

Shared accounts and silent users distort reach. Counts describe the observed inbox only. Overlapping themes can make simple ranking suboptimal.

## Context

[GOV.UK · Analyse a research session](https://www.gov.uk/service-manual/user-research/analyse-a-research-session) — The service manual describes grouping research observations. This exercise tests how repeated contacts can change the apparent order of themes.
