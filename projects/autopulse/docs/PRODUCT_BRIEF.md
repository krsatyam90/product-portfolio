# AutoPulse — product brief and PRD
Version 6.0 | Independent portfolio project | 15 December 2026

## Decision and scope
Build an evidence-to-decision workspace for connected vehicle product teams, initially infotainment and connectivity. The wedge is not a replacement for fleet telemetry, Jira or vehicle diagnostics. It is the missing cross-functional decision record between those systems. This is a hypothesis, not a demonstrated market gap. Users: PM, QA lead, support lead. Buyer: head of product or engineering. Non-goals: vehicle control, safety certification, autonomous release approvals, predictive maintenance guarantees, multi-tenant production operation.

## Jobs to be done
- When a regression is reported, I need to understand which evidence supports it before prioritizing a fix.
- When planning a release, I need an auditable record of observed success and blockers, not an automatic safety approval.
- When delivery finishes, I need to record the baseline, target and outcome without confusing correlation with causality.

## MVP requirements and acceptance criteria
| Requirement | Acceptance | Status |
|---|---|---|
| Decision centre | Filter synthetic telemetry by segment/version; metrics reflect selected records; opportunity queue remains explicitly unfiltered | Implemented |
| Vehicle explorer | Inspect record values, model comparisons and local sensitivity; label model/data limits | Implemented |
| Roadmap | Editor creates/updates evidence-backed opportunity; viewer cannot edit; RICE computed by server | Implemented |
| Outcome | Closing requires baseline, target and observed outcome; audit recorded | Implemented |
| Release review | Invalid counts rejected; illustrative gate blocks review if known/unknown blockers or success below 99.5% | Implemented |
| Discovery | Consent-aware pseudonymous interview log; no fabricated interview data | Implemented |
| Pilot | Paired timing, quality and feedback records; empty metrics remain missing | Implemented |
| Deploy | Container definition, persistent volume, health endpoint, CI config | Configured; container/cloud unverified |

## Prioritization rationale (illustrative RICE)
Use reach = estimated number of decisions in one quarter, impact 0.5–3, confidence 0–1, effort person-weeks. These estimates are hypotheses; not customer evidence.
| Candidate | Reach | Impact | Confidence | Effort | RICE | Decision |
|---|---:|---:|---:|---:|---:|---|
| Opportunity workflow | 30 | 3 | 0.6 | 3 | 18 | MVP |
| Release decision worksheet | 20 | 2 | 0.6 | 2 | 12 | MVP |
| Pilot measurement | 15 | 2 | 0.6 | 2 | 9 | MVP |
| 3D vehicle geometry | 10 | 1 | 0.3 | 5 | 0.6 | Defer |
| LLM copilot | 20 | 1 | 0.3 | 5 | 1.2 | Defer until evidence workflow is validated |

## Metrics and guardrails
North-star candidate: weekly count of distinct opportunities with evidence, owner and recorded decision. It is not implemented as a weekly event metric yet. Pilot targets: 10 discovery interviews, >=5 paired-test participants, median participant-trial time saving >=30%, all trials maintain or improve evidence quality. Monitor paired quality and false-alert burden as guardrails. Never substitute ML model scores for safety verification. Current synthetic models are for engineering demonstrations only.

## Design decisions
Use a quiet green/ink palette and editorial typography rather than a sci-fi control room. Keep high-risk decisions visibly advisory. Make the product workflow primary; retain model detail in the vehicle intelligence and Phase 2 lab. The schematic is a record viewer, not a digital twin physics simulation. Use FastAPI/SQLite/vanilla JS to minimize installation burden; evaluate React/Postgres after demand is demonstrated. No external analytics tracking or paid API keys required.
