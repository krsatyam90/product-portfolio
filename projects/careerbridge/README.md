# CareerBridge

Plan work samples within an hours budget. Each uncovered skill has a priority and an estimated effort. The planner maximizes the sum of priorities. A filled evidence field means you already have a sample. It does not verify its quality.

Open [review.html](review.html) from the extracted repository to edit records and export results. Use [example.json](example.json) for the input format. The sample is fictional.

For batch processing, use Node.js 20 or later.

```sh
node analyze.js example.json > report.json
node test.cjs
```

The optional second argument sets hours (1 to 168, default 8).

## Walkthrough

Download [index.html](index.html) and open it locally. Edit the role description and work sample. The planner compares supported terms and suggests an evidence task. It cannot verify qualifications.