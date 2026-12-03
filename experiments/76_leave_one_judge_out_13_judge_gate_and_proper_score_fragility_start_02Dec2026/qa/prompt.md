You are an adversarial, independent reviewer (mega-QA) for five overnight experiments in the cert-judge repo: experiments/75_* through experiments/79_* (each has PREREG.md, results.md, scripts/, results/*.json). Read-only review; do NOT edit files and do NOT run anything that calls a model API.

Check, citing file and line:
1. Every number in each results.md bottom-line section matches results/*.json (results.md tables are auto-rendered by scripts/render.py; the prose above them is hand-written).
2. Each preregistered decision rule / hypothesis / falsifier in PREREG.md is applied exactly as written, and verdicts (NEGATIVE, FALSIFIED, SUPPORTED, F76-1 fired, F76-2 not fired, GOOD PROXY FOUND = false) follow from the numbers.
3. Code bugs in scripts/cj_lib.py, exp75.py, exp76_gate.py, exp76_b2.py, exp77_eval.py, exp78.py, exp79.py, panel.py that would change any conclusion (leakage between train/val/test or between native_main and old, wrong CONST baseline, wrong bootstrap clustering, wrong permutation p-value, wrong RPS/CE/TVD).
4. Overclaims or missing caveats; anything a hostile PhD-defense committee would attack.
5. Model and harness named for every result; RPS/CE/TVD reported before Spearman/Pearson.

Output: a numbered list of findings, each tagged BLOCKER / MAJOR / MINOR with a concrete fix, then a one-line overall verdict (SOUND / SOUND-WITH-CAVEATS / UNSOUND) per experiment. Be concise.
