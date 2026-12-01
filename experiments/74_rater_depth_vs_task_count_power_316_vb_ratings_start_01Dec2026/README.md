# Experiment 74: Rater-Depth vs Task-Count Variance Decomposition, Repeated-CV ③/④ Check, and Power Curve (`N=316`)

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/74_rater_depth_vs_task_count_power_316_vb_ratings_start_01Dec2026/README.md>

Date: 12-01-2026

**TLDR:** Pre-registered `$0` CPU study ([PREREG.md](PREREG.md)) decomposing between-task vs within-item rater variance (`one-stage` vs `two-stage` task-then-rater bootstrap), tracing empirical CI widths across `N=100 → 200 → 250 → 316` vs projected `m=32` raters and `K=5..60` tasks (`ax.grid(True)` power figure), and testing `AGENTS.md`'s repeated `5`-fold cross-validation comparison of Formulation ③ vs ④ on `N=250` and `N=316`. Stage 1 pre-registration created `12-01-2026` by `Gemini 4 Carbon (high effort)` in `Antigravity CLI`; Stage 2 execution awaits commit of `PREREG.md`.

- **Pre-registration:** [PREREG.md](PREREG.md) (written before Stage 2 execution; `$0` API spend, zero model calls, `no DT`, no Lean check).
- **Helper prompt (Stage 2):** [../../plan/helpers/h3.md](../../plan/helpers/h3.md).
- **Planned outputs (Stage 2):** `scripts/run_exp74.py`, `tests/test_exp74.py`, `results/` (aggregate JSON/CSV + `fig_variance_and_power_316.png` with `ax.grid(True)`, zero rater names or raw rows), and `results.md`.
