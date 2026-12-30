# Cell Watch

Group measurements by pack and compare the median of its three most recent days with a capacity threshold. Use integer day numbers in chronological order. This is a data review exercise, not a battery safety assessment.

Open [review.html](review.html) from the extracted repository to edit records and export results. Use [example.json](example.json) for the input format. The sample is fictional.

For batch processing, use Node.js 20 or later.

```sh
node analyze.js example.json > report.json
node test.cjs
```

The optional second argument sets capacity floor (%) (0 to 100, default 80).


## Does one low reading justify a workshop visit?

A fleet manager sees one unusually low capacity estimate after a cold week. Reserving a service bay for every dip can displace vehicles with persistent changes.

[Visual case study](case-study.pdf) · [Interactive source](index.html) · [Scenario tests](test.cjs)

Download the folder and open index.html locally. Move the two sliders, inspect the records, then export a snapshot. No dependencies or account required. Run `node test.cjs` to check the default outputs and every slider combination.

## Packs flagged for review

Capacity screen (%) = 85 · Readings in window = 3. Simulated data.

| Policy or slice | Result |
| --- | ---: |
| Latest reading | 3 |
| Window median | 2 |

The median catches EV-4 despite its latest rebound. It also drops two isolated low readings from the flag list. Those need a repeat check.

Compare the most recent percentage with the median of the last N readings. Even windows use the mean of the two middle values. Only values strictly below the screen are flagged.

## Decision

Send persistent declines for a technician review. Route a sudden isolated dip to a repeat measurement. Existing safety alarms always take priority.

Compare each flag against blinded workshop findings. Track unnecessary visits and missed issues separately across vehicle age and temperature bands.

Capacity estimates cannot determine driving safety. This exercise has no vehicle connection and provides no service recommendation.

## Context

[US Department of Energy · Battery technology](https://www.energy.gov/sites/default/files/2022-10/Chapter_4-Technology.pdf#page=23) — Battery capacity can change with age, use and operating conditions. The workshop example uses invented measurements under assumed comparable conditions.
