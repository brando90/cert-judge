# Experiment 75 (12-02-2026)

Agent: Grok Bot (Cert Judge executor), for Brando Miranda, overnight 12-02-2026 America/Los_Angeles. One writer: this folder.

Falsification suite for the cert judge's probability forecasts: sealed fresh-task test (75 files on 25 task-disjoint `old` tasks), global and within-task shuffled-label controls, within-task rating-pool redeal, task-clustered bootstrap CIs, oracle task-marginal ceiling.

- `PREREG.md`: hypotheses, falsifiers and decision rules, committed before any run. `AMENDMENTS.md`: post-registration changes and the QA-driven fixes, with reasons.
- `results.md`: bottom line first, caveats last. Every table is rendered from `results/*.json` by `scripts/render.py`; `scripts/check_numbers.py` checks that every number in the hand-written prose appears in the JSON or the rendered tables.
- `scripts/`: analysis code (shared `cj_lib.py`, `panel.py`). Run from `scripts/` with `python3 <script> ../results`; `cj_lib.py` finds this repo from its own path, the trustworthy-theorem-judges checkout via `TTJ_ROOT` (default: sibling `ttj/`), and Exp 77 forecasts in `experiments/77_*/forecasts/` (override with `E77_OUT`).
- Data: VeriBench (VBV1) `native_main` = 100 files, 25 tasks, 316 live VB-team ratings (Exp 72 histogram `ratings_item_hist_N_live.csv`); `old` = 75 files on 25 other tasks with 195 expert ratings (TTJ Exp 28 `human_ratings_old_11-26-2026.csv`).
- Internet: judge models had no browsing or search tools (OpenAI chat completions without tools; Codex CLI `--sandbox read-only` as in the TTJ Exp 28 harness; Grok CLI with tools disabled; vLLM offline). Host-level egress blocking: not recorded.
- QA: Codex CLI (gpt-6-astra, xhigh) and Antigravity CLI (gemini-4-carbon-high), read-only reviews in `qa/`. Grok CLI was out of quota; Claude lanes were not used, per Brando's instructions for this run.
