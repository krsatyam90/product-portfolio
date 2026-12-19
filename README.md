# Kumar Satyam Tanti — interactive AI & product portfolio (v2)

## Run
Open `index.html` in Chrome or Edge. Everything including the resume, screenshots, knowledge base and downloadable product artifacts is embedded. No API keys, dependencies or internet needed for the interactive demos. External source/profile links need internet.

## Publish
Create a public GitHub repo `product-portfolio`, upload `index.html` and `.nojekyll` at its root, then Settings → Pages → Deploy from a branch → main / root. Verify the public URL on desktop and mobile before placing it in the resume. The package does not deploy anything automatically. Only the two public files are necessary; do not publish private resumes, provider keys or confidential data. Optional: publish the accompanying JS, JSON, and artifacts if you want the code reviewed.

## Update
The latest AI & Technical PM resume (15 Dec 2026) is the primary evidence source. The public PDF removes the phone number and email while keeping LinkedIn, GitHub and Kaggle links. Other resume versions in the library describe different employment histories; review and reconcile dates/titles before making them public. Update `knowledge.json`, the relevant visible sections in `index.html`, and the public PDF. Then run `python rebuild.py`. Update the assistant tests when changing facts. `interactive.js` contains the chat UI, job-description map and EvalOps fixtures. `retrieval.js` contains the lexical search implementation. Do not enter secrets in either file. Chat feedback is session-only; it is not transmitted or aggregated. The assistant is retrieval-based, not an LLM. It cannot answer arbitrary external questions. A production generative version would need a secured server-side gateway, consent/privacy policy, independent eval dataset and cost/abuse controls; never expose a model API key in a static site.

## Test
`node tests/retrieval.test.js` — 20 curated in-sample queries (20 top-1 / 20 top-3), 5 abstention checks and 1 follow-up check. Not a held-out recruiter evaluation.
`python tests/browser_smoke.py` — requires Playwright and Chromium (change executable path to match your machine). Tests the app with `page.set_content`, not a deployed URL. The script writes preview screenshots to its configured output directory.

## Evidence boundaries
Professional achievements are resume-reported and not independently audited. AutoPulse and FX Atlas are AI-assisted local prototypes with synthetic experiments; they are not launched products with customer traction. CareerBridge, EvalOps and First Task are concepts with working browser exercises. No real user studies, market adoption, trading performance or revenue is claimed. EvalOps fixture metrics are simulated, not the original resume's AI outcomes. Verify your contribution and all claims before sending to recruiters.

## Product question
Can a recruiter find evidence for a role faster and more accurately than from a PDF resume alone? Test with consenting recruiters in a counterbalanced task study. Primary metric: correctly located evidence within two minutes / all assigned lookup tasks. Guardrails: unsupported answers, user confusion, accessibility, privacy and latency. Record no personal data by default. This experiment has not been conducted.
