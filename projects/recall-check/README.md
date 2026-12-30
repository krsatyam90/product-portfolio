# Recall Check

Compare two ways to allocate practice seats. Pick the lowest quiz or completion scores first. Only use the later exercise to check how many selected learners scored below 70%. Use anonymous IDs.

Open [review.html](review.html) from the extracted repository to edit records and export results. Use [example.json](example.json) for the input format. The sample is fictional.

For batch processing, use Node.js 20 or later.

```sh
node analyze.js example.json > report.json
node test.cjs
```

The optional second argument sets seats (1 to 5000, default 1).


## Who still needs practice after finishing a lesson?

A learner finishes a module and struggles a week later. A tutor has enough time for three check-ins. What should decide who gets one?

[Visual case study](case-study.pdf) · [Interactive source](index.html) · [Scenario tests](test.cjs)

Download the folder and open index.html locally. Move the two sliders, inspect the records, then export a snapshot. No dependencies or account required. Run `node test.cjs` to check the default outputs and every slider combination.

## Learners below the later mark reached

Tutor slots = 3 · Later pass mark (%) = 70. Simulated data.

| Policy or slice | Result |
| --- | ---: |
| Least complete | 0 |
| Weakest early quiz | 3 |

The three least complete learners all passed the later test. Three others finished at least 94% of the lesson and still fell short.

Select learners by completion or early quiz score. Reveal the later independent exercise only for evaluation. Input order breaks ties.

## Decision

Offer an optional practice session to learners with weak recall and keep help open to everyone. Avoid using the ranking to restrict progression.

Randomize the offer of a reminder. Compare independent performance after a week, include nonresponders in follow-up reporting and monitor opt-outs.

Small invented cohorts omit language and device barriers. Finding a struggling learner does not prove the additional practice helped.

## Context

[IES · Organizing Instruction and Study](https://ies.ed.gov/ncee/wwc/Docs/PracticeGuide/20072004.pdf#page=15) — The learning guide discusses spaced study and quizzes. Here a later independent exercise tests whether an early signal was useful.
