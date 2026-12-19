# AutoPulse portfolio case study

## Narrative
Automotive teams can have vehicle telemetry, QA defect logs and customer complaints in different tools. The portfolio hypothesis is that a decision workspace can reduce reconciliation overhead. AutoPulse connects evidence, RICE prioritization, release reviews and outcome tracking. Its ML layer demonstrates model selection, not model complexity for its own sake. On the original synthetic held-out dataset, Logistic Regression led two more complex classifiers (ROC-AUC 0.7720); this is not field performance. Phase 4 adds a redesigned interface and Phase 5 adds research and validation workflow. Phase 6 provides deployable configuration and local tests, not a live hosted service.

## Demo script (six minutes)
1. Decision centre: filter a cohort and explain how sample size and mean model score change. Distinguish risk score from actual field incidence.
2. Vehicle explorer: show a record and the model benchmark; explain permutation importance and perturbation limits.
3. Roadmap: open an opportunity, inspect synthetic evidence and adjust reach/effort; state planning-period assumptions. Save and inspect audit.
4. Release review: input 982/1000, explain why the illustrative gate holds; change the rollout scenario and show sensitivity. Never claim safety approval.
5. Pilot workspace: show empty real-user metrics and describe how you would test time and evidence quality. If using dummy records, label them as test data.
6. Explain architecture, deployment limitations and next decision based on pilot evidence.

## Resume positioning (after running and understanding the project)
Independent automotive AI product portfolio project, AutoPulse. Designed and implemented a decision-support prototype covering synthetic telemetry risk models, evidence-linked feature prioritization, release review and pilot outcome measurement. Built persistent FastAPI/SQLite workflows, role-based access and an interactive dashboard. Prepared reproducible pilot protocol and container configuration. Describe your actual contributions and AI assistance accurately; add measured commercial outcomes only after genuine validation. Do not claim founder/company employment, real customer traction or live deployment without evidence.

## Interview questions to prepare
- Why was the logistic model stronger on the simulated data? How would you validate on real time-ordered fleet data?
- How did you avoid leakage, and how would you monitor calibration and drift?
- Why use RICE and what does a confidence estimate mean?
- What decision would you make if time improves but evidence quality declines?
- Why SQLite first? When does isolation, concurrency or auditability justify moving to PostgreSQL?
- How would you prioritize customer evidence retrieval versus an LLM copilot?
- How would you separate software-release readiness from safety engineering approval?
