# Original v1 model notes (historical)

For current v2 behavior, gates and limitations, see the root README.md.

# Model, risk and product design notes

## Design choices

- Hourly bars: low API and infrastructure overhead, less noise than tick data, but unsuited to high-frequency trading or scalping.
- Fixed logistic candidate: understandable, regularized baseline; gradient boosting is a comparison only. AUC around 0.5 is weak directional discrimination. Probabilities are uncalibrated on real markets; Brier score measures probability error, not profitability.
- Chronological splits: no random train/test shuffling; remove one training sample whose target would overlap the next fold. Indicators use trailing values only. Test history is still not an external holdout if future changes are tuned to it.
- Separate deterministic risk service: model does not override feed, calendar, pause or risk rules. No leverage, martingale, grid averaging or real broker connector. Policy uses USD price distance for USD-quoted pairs only.
- Initial risk assumptions per virtual book: 0.25% of realized balance as a sizing budget, 50% entry notional cap, 1% daily mark-to-market halt, 5% peak-equity halt, 2 ATR stop, target 2x distance, 12 hourly bars maximum. Stop gap, cost, market liquidity and bar approximation can cause actual simulation loss beyond budget. Limits are not personal financial recommendations. Daily boundary is UTC.
- News: deduplicated links, 24-hour freshness window, three-hour high-impact headline screen, optional calendar ±1 hour. Currency sentiment uses relevance and recency; absence of currency-tagged news is explicitly null. News coverage is incomplete, may be delayed, and is not included in historical results. Do not confuse article sentiment with a tradable pair forecast.

## Product validation plan

Measure scan availability, stale-feed refusals, provider quota use, data gaps, event flag precision, out-of-sample AUC and Brier vs naive baseline, spread sensitivity, maximum drawdown, paper fill discrepancy and reproducibility. Do not market synthetic returns as expected performance. Before any future regulated execution capability, require jurisdiction review, authorised broker integration, order reconciliation, hard risk controls, secured authentication, explicit user approval and independent testing. This version has no such capability.
