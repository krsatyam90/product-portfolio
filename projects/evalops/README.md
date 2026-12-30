# EvalOps

A release can pass more tests while breaking account access. In the sample, the pass count rises from two to three out of four, but the candidate fails a critical access check. The review stays on hold.

Open **index.html** to paste your own paired cases, set thresholds and download the decision as JSON. Everything runs locally. The sample is synthetic.

## Use in a build

Run with Node.js 20 or later. No packages or model credentials are needed.

```sh
node test.cjs
node evaluate.js cases.json 75 1000 > report.json
```

The last two numbers are the minimum pass percentage and maximum candidate p95 latency in milliseconds. An exit code of 0 means ready for review, 1 means hold (expected for the sample), and 2 means invalid input. Change the final candidate result to true to exercise the passing path.

Use [cases.json](cases.json) as the input schema. Each unique case has a task, two boolean outcomes, a criticality flag and candidate latency. Reviewers supply the labels. The tool checks up to 50,000 rows, compares pass counts by task and uses nearest-rank p95. A critical failure, lower task pass count, low overall score or excessive latency blocks approval. The exported report includes the thresholds and IDs of regressions.

Small samples can cause noisy holds. Investigate each failure and rerun on representative cases before deciding whether to ship.
