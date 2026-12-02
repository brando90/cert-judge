# Experiment 72: `$0` CPU Re-Score of Frozen Judge Forecasts and Ensembles on Refreshed VeriBench Ratings (`N=316`)

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/README.md>

Date: 12-01-2026

**TLDR:** Pre-registered `$0` CPU re-evaluation ([PREREG.md](PREREG.md)) of all committed `100`-file forecasts (`69B` five native 6-class judges, `69C` Formulations ③/④, `71A`/`71B` selectors, ensembles, and reasoning-first judges, deterministic baselines, and bridged `trustworthy-theorem-judges` `H2`/`H3`/`H4` frontier judges) against the live VeriBench human rating wave (`316` non-`A1` ratings vs `250` on `11-26-2026` and `251` on `11-29-2026`), reporting `RPS`, `CE`, and `TVD` first with `Spearman` and `Pearson` secondary (`B=2,000` task-bootstrap CIs, `seed=69`). Stage 1 pre-registration created `12-01-2026` by `Gemini 4 Carbon (high effort)` in `Antigravity CLI`; Stage 2 execution was run `12-01-2026` by a Claude Code subagent for `ub9sc` (model `claude-sonnet-5-5`); scoring is deterministic CPU code and no model call produced any score. Results: [results.md](results.md).

- **Pre-registration:** [PREREG.md](PREREG.md) (written before Stage 2 execution; `$0` API spend, zero model calls, `no DT`, no Lean check).
- **Helper prompt:** the run was done from a plain prompt given to a Claude Code subagent; the prompt text is not stored in this repo.
- **Stage 2 outputs:**
  - [results.md](results.md): bottom line, verdicts on `H1`-`H5` and on the `supports` rule, tables with denominators, deviations, caveats.
  - `scripts/run_exp72.py`: `--stage ratings` (read-only live fetch or frozen snapshot, de-identified per-item histograms) then `--stage analysis` (all scoring) and `--stage g0` (gate G0).
  - `tests/test_exp72.py`: unit tests (decision rules, de-identification, G0, table layout, figure grid).
  - `results/`: per-item rating histograms for `N250` / `N251` / `N_live`, per-rater-ID counts only, fetch receipt (`America/Los_Angeles` and UTC), pin verification, G0 report, evaluation JSON, `ci_width_comparison.csv`, `tables.md`, and the `ax.grid(True)` comparison figure. No raw rating rows and no rater names are written.
- **Run (Python `3.12`-class venv with `numpy 2.5.5`, `scipy 1.18.1`):** `python -I scripts/run_exp72.py --stage analysis` after the ratings stage; `python -m pytest tests/test_exp72.py`.

**QA:** one QA pass by a Claude Code subagent (claude-sonnet-5-5) on 12-01-2026, because no job slot was free for the agy medium-effort pass; its four text fixes (G0 comparison, finite-draw range, selector footnote, CI wording scope) are applied. Experiments 73 and 74 had the agy CLI medium-effort pass (Gemini 4 Carbon).
