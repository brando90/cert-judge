# Experiment 73: Human-Human Agreement, `LORO` Proper-Score Ceiling, and Item-Noise Decomposition (`N=316`)

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/73_human_agreement_loro_ceiling_316_vb_ratings_start_01Dec2026/README.md>

Date: 12-01-2026

**TLDR:** Pre-registered `$0` CPU study ([PREREG.md](PREREG.md)) measuring pairwise human-human agreement (`T10` `n=53`, `V04` `n=16` alongside `T05`, `T08`, `T12`, `T06`), Leave-One-Rater-Out (`LORO`) `RPS`/`CE`/`TVD` ceilings, per-item `RPS` noise-floor decomposition (`rps_decomp`), score-`5` ceiling persistence, and blank-attestation sensitivity across `N=250` (`11-26-2026`), `N=251` (`11-29-2026`), and live `N=316` (`12-01-2026`). Stage 1 pre-registration by `Gemini 4 Carbon (high effort)` in `Antigravity CLI`; **Stage 2 executed 12-01-2026 by a Claude Code subagent for ub9sc (model `claude-sonnet-5-5`), zero model calls, `$0`.** Result: [results.md](results.md) (verdict on line 1: `SUPPORTS` under the PREREG clauses `C1`-`C3`; `H1`, `H2`, `H4` hold, `H3` does not).

- **Pre-registration:** [PREREG.md](PREREG.md) (unedited; `$0` API spend, zero model calls, `no DT`, no Lean check).
- **Results:** [results.md](results.md) (bottom line first, tables, deviations and caveats last). Machine-readable outputs and the figure are in [results/](results/).
- **Runner:** `scripts/run_exp73.py` (imports `experiments/69_proxy_target_proper_score/69b/scripts/common.py` and `experiments/68_*/scripts/metrics.py` unchanged; SHA-256 pins verified at start; Gate `G0` on `N=250` against Experiment 70 Study 1 must pass). `scripts/render_results_md.py` writes `results.md` from `results/`.
- **Tests:** `tests/test_exp73.py` (unit tests plus privacy tests: no rater names, no per-rater item rows, snapshot not in the repo). Run `python -m pytest experiments/73_*/tests -q`.
- **Data handling:** the live snapshot (`12-01-2026 11:47:42 PST`, `316` ratings, frozen and shared with experiments 72 and 74) is read from outside the repo and is not committed. Only rater ids and aggregates are written, plus de-identified per-item histograms of scores `0..5` (`results/item_score_histograms_*.csv`, no rater column), which reproduce every non-pairwise live number with `--histogram-only`. `--fetch-live` (read-only public CSV export) exists but was not run.
- **Helper prompt:** the run was done from a plain prompt given to a Claude Code subagent; the prompt text is not stored in this repo.
