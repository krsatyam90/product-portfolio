# Claim Check

## Can a cited answer still be wrong?

A support answer links to a refund policy but quotes the wrong number of days. A citation-only check accepts it. A reviewer needs to see the discrepancy.

[Visual case study](case-study.pdf) · [Interactive source](index.html) · [Scenario tests](test.cjs)

Download the folder and open index.html locally. Move the two sliders, inspect the records, then export a snapshot. No dependencies or account required. Run `node test.cjs` to check the default outputs and every slider combination.

## Incorrect claims allowed through

Minimum retrieval score (%) = 75 · Maximum source age (days) = 60. Simulated data.

| Policy or slice | Result |
| --- | ---: |
| Citation present | 3 |
| Checked evidence | 1 |

The storage claim passes every check. Its cited source says 5 GB, while the current answer key says 8 GB. Even a matching value needs version control.

Require a linked source, minimum relevance, acceptable age and equality of a normalized field. The final column uses an independent synthetic answer key. A matching stale policy can still be wrong.

## Decision

Route a mismatched number to review with the original passage. Show coverage alongside errors because blocking every answer would look deceptively good.

Use a held-out policy set with contradictory revisions, ambiguous clauses and missing passages. Measure unsupported answers per accepted answer and abstentions separately.

This checks structured values only. It cannot interpret arbitrary text, distinguish every obsolete policy or establish factual accuracy.

## Context

[NIST · Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf#page=10) — NIST discusses confabulation in generative systems. This exercise narrows the problem to policy claims checked against structured evidence.
