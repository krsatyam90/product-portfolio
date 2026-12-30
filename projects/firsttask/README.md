# First Task

Compare Odia transcripts with references. Punctuation and whitespace are normalized before counting word insertions, deletions and substitutions. Word error rate can exceed one if many words are inserted.

Open [review.html](review.html) from the extracted repository to edit records and export results. Use [example.json](example.json) for the input format. The sample is fictional.

For batch processing, use Node.js 20 or later.

```sh
node analyze.js example.json > report.json
node test.cjs
```

## Walkthrough

Download [index.html](index.html) and open it locally. Practice three Odia phrases. Select Listen if the device has an Odia voice. Otherwise use the visible phrase and check your typing. Text practice is a separate exercise from listening.