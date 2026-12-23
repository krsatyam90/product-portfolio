# Would I expand this rollout?

Imagine a team has pushed a vehicle software update to 1,000 cars. It succeeded on 982. The dashboard shows 98.2%, but the first thing I’d ask is what happened to the other 18.

## My decision

I’d hold the rollout and check whether the failures cluster around one software version or vehicle group. I’d also want to know whether those cars recovered without a workshop visit. An aggregate percentage can hide a serious problem affecting a small group.

I made the review rule explicit in [the API](../server.py). It lets a team recommend a review when at least 99.5% of updates succeed and there are no known blockers. That threshold is an assumption for the exercise. A person still has to decide whether to proceed.

| Simulated updates | Known blocker | Can the team recommend review? |
| --- | --- | --- |
| 982 of 1,000 | No | No. Investigate the 18 failures. |
| 995 of 1,000 | Yes | No. Resolve the blocker first. |
| 995 of 1,000 | No | Yes. Review the five failures before deciding. |

## Where the model helps

I’d use the model to pick which vehicle records to inspect first. Logistic regression had the highest ROC-AUC of the three classifiers on the simulated holdout set (0.772). I kept that score out of the release rule. It tells me how well the model ranked examples in this dataset. It can’t tell me how many vehicles will fail in a real fleet.

## How I’d test the workflow

I’d ask product and QA leads to review comparable cases with their usual tools and with AutoPulse, alternating which they use first. I’d record time to decision, missing evidence and missed blockers. If reviews got faster but people missed more blockers, I’d change the review screen before expanding the pilot.

The telemetry and examples are simulated. The [pilot plan](VALIDATION_AND_GTM.md) describes research that still needs to happen.
