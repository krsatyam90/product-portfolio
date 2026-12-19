# ClearTrace

[Visual case study](case-study.pdf) · [Demo source](index.html)

![Payment timeline, operations flow and synthetic model comparison](preview.png)

Independent fintech portfolio project by Kumar Satyam Tanti. All records and results are synthetic. No affiliation with a bank or bill-payment company.

## Run locally
Extract the archive and open index.html in a modern browser. No server, API key, network or installation required.  No real transactions or customer information should be entered. The customer receipt is a preview inside the operations console.

## Two-minute walkthrough
1. CT-1042 starts with a reported debit of INR 12,480 and a bill due today. Read the customer receipt. Replay the last event. The action log changes while the payment history stays the same.
2. Select Issuer posts. Only the payment amount is confirmed. Select Bank reverses. Both reports remain and the case enters review. Assign it to operations and export JSON. Reload clears the session.
3. Reset. Inject a mismatch, then post. The exception persists. Resolution requires evidence outside this prototype. Filters affect the left list only and the selected case remains open. The four counts cover all 36 cases.
4. Change review capacity from 50 to 100. Explain the extra detections and additional workload. This lab never processes real data.

## Product scope and acceptance criteria
The receipt separates a reported bank debit from an issuer-confirmed posting. A customer must see the reference and a route to help, especially when due today. Posting and reversal together or any mismatch require review regardless of arrival order. An analyst can assign a case but cannot change the financial record. The event buttons simulate external evidence. Support, payment actions, identity matching and issuer calls are outside this demo.

Priority order is conflicts, pending due today, other pending by score, then completed cases. Oldest first is an alternate inspection view. The model lab isolates ranking on a separate dataset without overrides. A production test must compare both policies after the same mandatory checks.

## Reproduce the exercise
Run node test.cjs from this directory for dependency-free checks of event handling and model output. Run python verify.py for the SQLite metric exercise. The six test bills intentionally include a replay, planned split, missing outcome, repeated attempt ID and late posting. Expected rows are control (3,1,0,333.3) and variant (3,0,2,0.0). Missing labels make the variant result inconclusive. This fixture is separate from the retry prediction task.

## Model card
The seeded JavaScript generator creates 2,400 training and 600 evaluation snapshots. Logistic regression uses 450 full-batch gradient updates at step size 0.7. Input vector is [1, waiting minutes / 90, due today, checks / 3, bank debit]. Outcome probability is sigmoid of its dot product with [-4,0.55,1.45,1.12,0.48]. This creates a deliberately favorable test. At k=50, 34 versus 19 of 145 simulated positives are detected. A score is an ordering device only. Do not use for automated repayment, withholding access, fee decisions or customer claims.

## From prototype to pilot
Obtain permission for historical data. Match a tokenized bill, attempt, provider reference, amount in minor units and currency. Keep one event per provider and event ID using durable uniqueness checks. If the same ID carries changed content, quarantine it. Preserve event and receipt timestamps. Compare status with a provider inquiry and settlement files, assign unresolved conflicts to an owner, and require documented human approval for corrections. Define issuer-specific escalation thresholds with operations and compliance. Restrict exports, minimize retention and audit access.

Before a pilot, interview customers who waited, retried and deliberately split bills. Ask them to reconstruct the last payment without suggesting why they retried. Test status comprehension on low-bandwidth devices. Randomize the receipt by customer, retaining ordinary help and identical queue policy. Track confirmed unintended duplicate bills per 1,000 eligible bills, missing outcomes, on-time payment and support minutes. Review receipt changes separately from queue ranking. Stop expansion on credible harm. Validate predictions on later time periods and compare against rules within issuer and language cohorts.

## Evidence
- Google Pay Flex help, product-specific posting delay https://support.google.com/pay/india/answer/16589869?hl=en-IN
- RBI BBPS Directions 2024, reference and disputes https://www.rbi.org.in/scripts/FS_Notification.aspx?Id=12616
- Razorpay webhook handling, an implementation example https://razorpay.com/blog/payment-gateway-webhooks-india/
The demo references are fictional. A BBPS reference is specific to that system. The three sources describe different contexts and do not imply a shared implementation.
