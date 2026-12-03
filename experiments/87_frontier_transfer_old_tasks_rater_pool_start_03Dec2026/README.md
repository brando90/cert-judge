# 12-03-2026 — Experiment 87: frontier transfer with explicit rater-pool handling

As of 2026-12-03T09:11:01.797040-08:00. Owner: Codex, personal-codex lane, experiment agent for ub9sc.

**Complete. H1: NOT SUPPORTED; H2: REFUTED.** [Results](results.md), [handoff](HANDOFF.md), [figure PDF](figures/12-03-2026_frontier_transfer.pdf), [preregistration](PREREG.md), [prospective amendments](AMENDMENTS.md).

Astra with moment calibration was selected on native training tasks. Its old-task RPS improvement over the target-pool constant baseline is uncertain, and CE has the wrong sign. The native-versus-old gap shrinks but does not halve. Several unselected calibrated frontier arms improve; the native-training choice was nearly tied. No causal rater-pool attribution is identified by these uncrossed data. See the full report for all metrics, intervals and controls.

Preregistration was pushed at `14eb4eeb`; frozen forecasts and analysis source at `91ad3e8a`, before judge-outcome scoring. Exact deterministic reproduction passed; [verification](results/verification.json) independently checks 1,152 score/interval entries plus selection and gap decisions. No separate Lean or differential-testing validation was performed.

Three complete fresh frontier sets: Astra, Opus and Sol, 175 files each. Carbon: 43 valid, 6 attempted failures, 126 unattempted after the prospectively recorded stopping rule. Conservative API budget charge: $14.007660 of $25; included-plan marginal charge $0. Token receipt limitations are explicit in [usage](results/usage.json). No active model collection remains.

## Reproduce without new model calls

Use this cert-judge checkout with a sibling `ttj` checkout of `https://github.com/brando90/trustworthy-theorem-judges.git`, pinned to `00a001f3503dbeb66496c51f64c5336b48dc7bb0`. The temporary source checkout may be removed after publication; clone the pinned source again when reproducing. Source and response hashes are in [forecast_freeze.json](results/forecast_freeze.json); machine versions are in [usage.json](results/usage.json).

From the cert-judge root, with Python dependencies installed (`numpy`, `scipy`, `scikit-learn`, `matplotlib`):

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 experiments/87_frontier_transfer_old_tasks_rater_pool_start_03Dec2026/scripts/test87.py
python3 experiments/87_frontier_transfer_old_tasks_rater_pool_start_03Dec2026/scripts/analyze87.py --audit
python3 experiments/87_frontier_transfer_old_tasks_rater_pool_start_03Dec2026/scripts/analyze87.py
python3 experiments/87_frontier_transfer_old_tasks_rater_pool_start_03Dec2026/scripts/verify87.py
python3 experiments/87_frontier_transfer_old_tasks_rater_pool_start_03Dec2026/scripts/plot87.py
python3 experiments/87_frontier_transfer_old_tasks_rater_pool_start_03Dec2026/scripts/report87.py
```

During this run, Python was `../.venv/bin/python`. Frozen requests and responses suffice for analysis; do not rerun inference scripts to reproduce the scores. The full pool audit and anonymous inventory are retained; 65 native rating identities and a cross-pool rater crosswalk remain unavailable. Independent mega review is deferred until after 12-07-2026, with specific attack targets in HANDOFF.md.
