# Return Lens

Rank products by expected fit returns at the planned sales volume. Weight controls how many additional units at a ten percent prior return rate are included. Set it to zero for the raw rate.

Open [review.html](review.html) from the extracted repository to edit records and export results. Use [example.json](example.json) for the input format. The sample is fictional.

For batch processing, use Node.js 20 or later.

```sh
node analyze.js example.json > report.json
node test.cjs
```

The optional second argument sets prior units (0 to 100000, default 100).


## Where would better sizing information help most?

One jacket sells thousands of units. A smaller collection has a much higher return rate. The merchandising team can rewrite only a few product pages this week.

[Visual case study](case-study.pdf) · [Interactive source](index.html) · [Scenario tests](test.cjs)

Download the folder and open index.html locally. Move the two sliders, inspect the records, then export a snapshot. No dependencies or account required. Run `node test.cjs` to check the default outputs and every slider combination.

## Fit returns in next sample on selected pages

Pages to improve = 2 · Prior weight in orders = 100. Simulated data.

| Policy or slice | Result |
| --- | ---: |
| Raw return rate | 32 |
| Adjusted volume | 270 |

Boots and belts have the highest raw rates. Jackets and jeans account for 270 fit returns in the next sample. Reach matters when the team can edit only two pages.

Rank by historical fit rate or by expected units times a smoothed rate. Add prior orders at a 10% return rate. Score both selections on separate fictional next-period counts.

## Decision

Prioritize the pages with the largest addressable volume. Test size guidance and keep the return process equally accessible in both arms.

Randomize eligible shoppers by account. Measure fit returns per delivered item after the full return window. Guard conversion, accessibility and return complaints.

The forecast assumes similar demand. Selected returns are potential reach. The test cannot estimate how many a rewrite would prevent.

## Context

[National Retail Federation · Reverse logistics](https://nrf.com/blog/beyond-retail-the-hidden-reach-of-reverse-logistics) — Returns create work beyond the checkout funnel. This exercise looks specifically at fit-related returns and the reach of a content intervention.
