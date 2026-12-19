# Forecast Bench

Would a more complex model improve the reference rate shown in a cross-border invoice preview? Compare a rolling ridge regression against carrying the last published rate forward.

Open index.html directly in a browser. No installation or account required.

## How to interpret the result

Source: https://frankfurter.dev/ · Daily reference rates, unsuitable for order execution. The target is the next published change. Each training window uses only earlier observations and a fixed slope penalty of 1. The last 30 predictions form a walk-forward comparison. Changing the window after looking at results makes this exploratory. Check a fresh time period, missing fixes and tail errors before using the model.

## Refresh public data

Run `python serve.py` here and open http://127.0.0.1:8012 to use a local connection to the public provider. No account required. Refreshes are manual. Public services can be rate limited.
