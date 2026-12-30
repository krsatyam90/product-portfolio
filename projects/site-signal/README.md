# Site Signal

Pool labelled counts by site and flag sites below the review threshold. Always review the denominator. This descriptive comparison is unsuitable for clinical decisions.

Open [review.html](review.html) from the extracted repository to edit records and export results. Use [example.json](example.json) for the input format. The sample is fictional.

For batch processing, use Node.js 20 or later.

```sh
node analyze.js example.json > report.json
node test.cjs
```

The optional second argument sets accuracy floor (%) (0 to 100, default 85).


## Can an average hide a struggling site?

A quality lead is reviewing a model update across three sites. The largest site supplies most of the labels and dominates the headline result.

[Visual case study](case-study.pdf) · [Interactive source](index.html) · [Scenario tests](test.cjs)

Download the folder and open index.html locally. Move the two sliders, inspect the records, then export a snapshot. No dependencies or account required. Run `node test.cjs` to check the default outputs and every slider combination.

## Correct labels (%)

Correct cases at site C = 12 · Review threshold (%) = 85. Simulated data.

| Policy or slice | Result |
| --- | ---: |
| Pooled accuracy | 93.9 |
| Lowest site accuracy | 60 |

Site C contributes just 20 of 1,000 examples. Twelve correct results there barely move the overall score, even though eight cases disagree with the labels.

Pool correct classifications over all 1,000 labeled examples, then compare with the lowest individual site rate. Apply the review threshold to each site.

## Decision

Inspect site-level results and label quality before considering expansion. With just 20 cases, site C needs additional evidence.

Request more adjudicated examples and stratify by device and workflow. Inspect false negatives separately and report uncertainty and missing labels.

These invented counts say nothing about clinical performance. This is an offline monitoring exercise with no diagnostic or care function.

## Context

[FDA · Real-world performance discussion](https://www.fda.gov/medical-devices/digital-health-center-excellence/request-public-comment-measuring-and-evaluating-artificial-intelligence-enabled-medical-device) — The FDA discussion asks how to evaluate real-world performance. The thresholds here are invented for a quality review exercise.
