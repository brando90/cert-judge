# Experiment 82 handoff — 12-02-2026

As of 12-02-2026 22:31 PST. Full fresh reproduction PASS with maximum numerical difference 0.0; five unit tests pass. Registered verdict SUPPORTED; certified-index H2 fails and F2 holds.

## What ran

- Host skampere1, user brando9; CPU only, lane personal-codex. Continued the existing PREREG 43198d7 and inherited Claude Code / claude-opus-5-5 implementation. Statistical scoring is deterministic Python, no model call. Current Codex runtime model identifier is not exposed by this session; no claim of an independently rewritten pipeline.
- One completed prior Lean v4.22.0 / Mathlib 79e94a09 extraction over 100 files, reused. Three test fractions corrected from retained early-error diagnostics before scoring.
- Full 20-repeat, 5-outer-fold search with 5 training-only inner folds over 139 candidate/calibration procedures (131 primary), plus the 15/10 historical sealed split, 10,000 task-bootstrap draws, max-|t| correction, Holm values, 20 shuffled-input controls and registered sensitivities.
- A second full fresh run uses `--results-dir results/reproduction`. Neither run reuses fitted-prediction caches. `verify_reproduction.py` compares all scientific JSON leaves and every candidate's forecasts/inner criteria. The definitive receipt is `results/reproduction_check.json`.
- New judge calls: 0; new input/output tokens: 0/0; new API spend: $0 of $60 cap. Cached judge model/harness details are in `results/model_ledger.json` and results.md. No GPU, email, external post, new human rating, or branch.

## Reproduction

From work_E82, with its existing venv and the pinned sibling ttj clone:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 venv/bin/python cert-judge/experiments/82_proxy_metric_search_nested_task_cv_start_02Dec2026/scripts/build_candidates.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 venv/bin/python -m unittest discover -s cert-judge/experiments/82_proxy_metric_search_nested_task_cv_start_02Dec2026/tests
```

Then use `setsid nohup` and a bounded timeout for `scripts/run_e82.py --workers 12`, retaining a transcript. The frozen features, original/corrected Lean diagnostics, fold forecasts, criteria, results JSON and hashes are committed. Re-running Lean is unnecessary for the scoring reproduction; its absolute environment path is documented in the script and amendments. Do not change PREREG.md, candidate pools or decision thresholds based on these results.

## Independent review after 12-07-2026

Suggested reviewers: Gemini Carbon high via Antigravity, Claude via Claude Code, Codex xhigh, and Grok via its existing included-plan lane. They have not reviewed this result in this run. Their review should attack:

1. Whether all calibration and ensemble-weight fitting excludes outer/sealed test labels; whether the nested selector's score is computed from the selected fold forecast rather than an averaged or hindsight forecast.
2. Whether task bootstrap intervals understate uncertainty from overlapping fitted folds; whether 25 tasks support the registered max-|t| procedure over 131 candidates. The 20 repeats do not add independent tasks.
3. Whether historical H2 demonstrations and H4 conventions compromise the intended meaning of a cheap, no-human-at-prediction-time proxy; whether prior published uses of the sealed split preclude a fresh-confirmation claim.
4. Whether the visible-example extraction credits sorry, vacuity, or an incorrect line range; whether the label STRONG_TESTS overstates the comparator's actual strength.
5. Whether the Exp 70 judge-family bridge justifies transferring a certified-property score to current model versions; whether the deterministic control defeats the index under the literal F2 rule.
6. Whether the frozen verdict, every table entry, candidate count, correction and paper recommendation follow the registered rule without replacing it with a favorable secondary result.
7. Whether the inherited implementation and canonical metric reuse limit the independence of comparison with Grok Bot's work.

## Unfinished scope

Independent review and fresh-task validation remain future work. No new judge forecasts are needed to reproduce this experiment. No Google Doc is created because this job explicitly prohibits posts outside repositories. Preserve the requested experiment path for ub9sc and the later review.
