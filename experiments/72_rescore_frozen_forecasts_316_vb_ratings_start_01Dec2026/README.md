# Experiment 72: `$0` CPU Re-Score of Frozen Judge Forecasts and Ensembles on Refreshed VeriBench Ratings (`N=316`)

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/README.md>

Date: 12-01-2026

**TLDR:** Pre-registered `$0` CPU re-evaluation ([PREREG.md](PREREG.md)) of all committed `100`-file forecasts (`69B` five native 6-class judges, `69C` Formulations ③/④, `71A`/`71B` selectors, ensembles, and reasoning-first judges, deterministic baselines, and bridged `trustworthy-theorem-judges` `H2`/`H3`/`H4` frontier judges) against the live VeriBench human rating wave (`316` non-`A1` ratings vs `250` on `11-26-2026` and `251` on `11-29-2026`), reporting `RPS`, `CE`, and `TVD` first with `Spearman` and `Pearson` secondary (`B=2,000` task-bootstrap CIs, `seed=69`). Stage 1 pre-registration created `12-01-2026` by `Gemini 4 Carbon (high effort)` in `Antigravity CLI`; Stage 2 execution awaits commit of `PREREG.md`.

- **Pre-registration:** [PREREG.md](PREREG.md) (written before Stage 2 execution; `$0` API spend, zero model calls, `no DT`, no Lean check).
- **Helper prompt (Stage 2):** [../../plan/helpers/h1.md](../../plan/helpers/h1.md).
- **Planned outputs (Stage 2):** `scripts/run_exp72.py`, `tests/test_exp72.py`, `results/` (aggregate JSON/CSV + `ax.grid(True)` CI-width comparison plot, zero raw ratings or rater names), and `results.md`.
