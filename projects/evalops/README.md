# EvalOps

**AI evaluation · Independent concept study**

Should a release go ahead if the average score improves but a critical failure appears?

```mermaid
flowchart LR
 A["Candidate release"] --> B["Check critical failures"] --> C["Hold for review"]
 style A fill:#ffe59e,color:#261f15,stroke:#885724
 style B fill:#ffceb9,color:#261f15,stroke:#9b3e1b
 style C fill:#29231c,color:#ffffff,stroke:#29231c
```

## Proposed validation

Compare the candidate and baseline on the same reviewed examples. Separate unsupported claims from refusals and track latency and cost by task.

## Decision rule and guardrails

Pause the release on a critical failure. Reproduce it, add a regression test and review again.

## Walkthrough

Download the [portfolio HTML](../../index.html), open it locally and select **EvalOps**. Use the release controls to explore why a high average alone cannot establish readiness.

This is a proposed experiment. No user outcomes are claimed.
