# Phase 2 — Reliability intelligence

Open phase2.html directly. Phase 1 workspaces remain intact; three additional workspaces provide benchmark, anomaly review and complaint intelligence. Global filters apply to Phase 1 only.

## Reproduce
Python 3.10+; create a virtual environment, then `pip install -r requirements.txt`, `python advanced.py`, `python complaints.py`, `python build.py`.
To import public US complaints: `python complaints.py --make TESLA --model MODEL\ Y --year 2023` (quote the model name on Windows: `"MODEL Y"`). Then run `python build.py`. Network access required. Review complaint text for personal information before publishing. No public data is bundled; the default is synthetic. API availability was not tested here.

## Design decisions
The benchmark uses a fixed stratified 75/25 split, 6,000 simulated observations and three classifiers. Logistic regression wins on this synthetic data-generating process. Random forest is retained for continuity with Phase 1, not selected as the best model. Permutation importance measures held-out discrimination change. Local median substitution is a sensitivity test, not SHAP. Isolation Forest is trained on training features only. The complaint pipeline uses unsupervised TF-IDF/K-means and keyword evidence retrieval, not an LLM or RAG. No real safety decisions should rely on this application.

## Next steps
Acquire longitudinal vehicle data, group/time split, validation-only threshold tuning, calibration, drift monitoring, SHAP, XGBoost, semantic retrieval and grounded LLM responses. Conduct customer interviews and measure investigation time against baseline. Do not claim achieved business impact or real-world model performance.
