# EvalOps — release decision workspace

Status: independently proposed product, working synthetic exercise. No employer affiliation, customers, or market traction claimed.

## Problem / segment
AI product owners at mid-market support and knowledge-search teams need to choose a release candidate that improves grounded useful answers while controlling harmful acceptance, latency and cost. Existing tools such as Microsoft Foundry already measure RAG quality. The hypothesis is a missing or fragmented decision workflow, not an absence of evaluation tools.

## Discovery and business model
Interview six product managers and four evaluation engineers. Ask for their last anonymized review artifacts and measure time spent collecting evidence, who owns exceptions and how blockers are handled. Test willingness to pay only after workflow utility is established. Initial buyer: Head of AI or support operations; pricing hypothesis: workspace subscription with evaluation-volume tiers. No TAM, revenue or interviews are fabricated.

## MVP
| Requirement | Acceptance criteria |
|---|---|
| Import versioned labeled examples | Preserve stable ID, segment, expected answerability, human labels, cost, latency and evidence score; reject missing or invalid fields. |
| Compare candidates | Same examples and policy; recompute useful answer rate, false acceptance, p95 latency, cost per useful answer. |
| Gate policy | A failed gate blocks automatic release eligibility; no automatic promotion; reviewer records decision and reason. |
| Inspect examples | Show accepted/refused, correctness and cost for each candidate; avoid hiding failed requests from denominators. |
| Privacy | No live documents or PII in public demo; permission-scoped production import, retention policy and deletion workflow are required before pilot. |

## Release and instrumentation
Events: evaluation_imported, comparison_started, policy_changed, example_inspected, decision_recorded, decision_reopened. Measure useful grounded answers divided by all eligible requests; false acceptance divided by all eligible requests; p95 latency, cost per useful answer, segment-level failure rates, escalations. A confidence score is not necessarily a calibrated probability.

## Validation
Paired counterbalanced usability exercise: compare current review workflow against EvalOps using equal anonymized cases, blind the outcome adjudicator. Target (hypothesis): median decision preparation time 30% lower without an increase in missed critical defects. Instrument errors and user trust. Start with ten consenting participants, report intervals and qualitative limitations rather than claiming significance. If the decision gap is not validated, stop or narrow scope. Next: a larger holdout of human-labeled actual RAG outputs, stratify by answerability and segment, lock thresholds before comparing.

## Market references
- Microsoft RAG evaluators: https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rag-evaluators
- NIST GenAI risk profile: https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence
