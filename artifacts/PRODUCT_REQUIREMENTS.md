# Product requirements & decision log

Status: proposed product requirements for independent portfolio work. No pilot acceptance is claimed.

## AutoPulse AI | Evidence-linked issue review
Job to be done: When a PM must decide what reliability issue to fix first, consolidate the evidence, owners and outcomes without manually reconciling multiple tools.

| ID | User story / requirement | Acceptance criteria | Priority |
|---|---|---|---|
| AP-01 | As a PM, link an issue to source evidence | Source ID, date, cohort and owner required; synthetic evidence visibly marked | P0 |
| AP-02 | Prioritize opportunities using transparent inputs | Reach period and units explicit; confidence 0–100%; effort positive; recompute score after edits | P0 |
| AP-03 | Review a release hypothesis | Missing evidence blocks expansion recommendation; human safety/engineering approval remains separate | P0 |
| AP-04 | Track whether a fix helped | Closing requires baseline, target and observed value, metric period and owner | P0 |
| AP-05 | Ingest real vehicle data | Access rights, privacy review, schema and data quality checks before integration | P1 |

Decision: focus on evidence-to-outcome workflow before adding predictive maintenance or LLM automation. Review 10 interviews before committing to real integrations.

## FX Atlas | Evidence-first quantitative research
Job to be done: When reviewing a strategy, reconstruct why it was evaluated, compare it fairly and identify if a policy should prevent action.

| ID | Requirement | Acceptance criteria | Priority |
|---|---|---|---|
| FX-01 | Separate simulated and connected feeds | Label provider, timestamp and mode; unavailable feed never presented as live | P0 |
| FX-02 | Preserve a decision passport | Record code/model version, data window, risk checks, outcome and integrity hash | P0 |
| FX-03 | Enforce deterministic veto | Missing or stale required data blocks new paper entries; no real order routing | P0 |
| FX-04 | Compare strategy alternatives | Same test window, costs and baseline; preserve losing results | P0 |
| FX-05 | Validate before promoting new models | Holdout, costs, leakage review and manual approval; no autonomous promotion | P1 |

Decision: keep paper-only research and defer financial execution; no claim of profitability. Validate with genuine licensed data and an independent risk review.

## CareerBridge AI | Role evidence map
Job to be done: When an engineer wants a first PM role, translate transferable skills into reviewable proof and decide the next useful artifact.

| ID | Requirement | Acceptance criteria | Priority |
|---|---|---|---|
| CB-01 | Select target role and paste requirements | User can edit requirements, reject extracted skills and remove data | P0 |
| CB-02 | Map requirements to existing evidence | Each skill has a link or is explicitly missing; no inferred experience without confirmation | P0 |
| CB-03 | Plan a 14-day project | One gap maps to an artifact, deadline, quality rubric and next action | P0 |
| CB-04 | Export portfolio evidence | User approves every claim; no sensitive resume information shared by default | P0 |
| CB-05 | Recommend relevant jobs | Validate relevance and geo eligibility; no automated application | P1 |

Decision: first validate the evidence-to-action journey. Avoid building a job aggregator or proprietary match score until demand is established.

## First Task | Inclusive digital work onboarding
Independent concept inspired by Karya; no affiliation.

| ID | Requirement | Acceptance criteria | Priority |
|---|---|---|---|
| FT-01 | Understand purpose and payment | Local-language audio/text explains consent, practice vs paid work and support; native-language review required | P0 |
| FT-02 | Try without penalty | Replay, retry and help available; practice does not reduce pay or eligibility | P0 |
| FT-03 | Check transcription accessibility | Worker can use a suitable keyboard or choose supported/alternative task | P0 |
| FT-04 | Recover offline | Preserve draft locally with consent; explicit sync status; no duplicate submission | P0 |
| FT-05 | Measure learning transfer | Review first three independent tasks against quality rubric; record assistance separately | P0 |

Decision: measure independent success rather than speed or completion; prioritize native-language accessibility and pay fairness over a gamified tutorial.
