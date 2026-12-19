# Queue Sense

Which service requests should go straight to a specialist? Raise the confidence threshold and compare errors with the work left for human review.

Open index.html directly in a browser. No installation or account required.

## How to interpret the result

A multinomial Naive Bayes classifier learns from 18 fictional tickets with equal class priors and add-one smoothing. Each input term votes once. The score is uncalibrated. Fewer than two known words trigger review. The 12 hand-labelled checks are a small diagnostic set. Public examples never enter training. Before launch, shadow-test on recent tickets and measure incorrect transfers and reviewer time.

## Refresh public data

Run `python serve.py` here and open http://127.0.0.1:8011 to use a local connection to the public provider. No account required. Refreshes are manual. Public services can be rate limited.
