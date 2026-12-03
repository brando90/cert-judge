# HANDOFF (12-02-2026): Cert-Judge Experiment 83 — Rater Depth vs Task Count & Statistical Power

**Date:** 12-02-2026 (America/Los_Angeles)
**Experiment folder:** `experiments/83_more_data_help_tasks_vs_raters_power_start_02Dec2026`
**Repository:** `https://github.com/brando90/cert-judge` (branch `main` only)

---

## 1. What Ran Where (Host, Lane, Harness, Model, Counts, Cost)

| Step | Time (PST, 12-02-2026) | Host | Lane | Harness & Model | Calls / Tokens / Spend | Output / Commit |
|---|---|---|---|---|---|---|
| Stage 1: Pre-registration & initial script draft | 21:28–21:35 | `skampere1` | Stanford Claude plan lane | `Claude Code`, `claude-opus-5-5` | Included plan usage only; `$0.00` API spend | `PREREG.md` pushed at `6b9e088`; draft `exp83_lib.py`, `run_exp83.py` |
| Stage 2a: Pre-run code audit & Amendment 1 | 22:09–22:17 | `skampere1` | `agy-gemini` | `Antigravity CLI`, `Gemini 4 Carbon (high effort)` | Included plan usage only; `$0.00` API spend | Amendment 1 pushed at `d38195b` before any scoring ran |
| Stage 2b: Unit tests, full CPU pipeline (`g0,a,b,c,d,e,verdict,fig`), & from-scratch reproduction | 22:17–23:20 | `skampere1` (CPU only, 16 fork workers, `OPENBLAS_NUM_THREADS=1`) | Deterministic Python 3.12.3 (`numpy 2.2.6`, `scipy 1.17.1`, `matplotlib 3.10.8`) | Deterministic CPU code, **no model call**, `no internet`, **no Lean run**, `no DT` | `0` LLM calls, `0` API tokens, **`$0.00` USD** (of `$60.00` cap) | `results/*.json`, `results/*.csv`, `results/fig_exp83_*.png`, `logs/*.log`, `results.md` |

- **Human ratings analyzed (de-identified per-item histograms from Exp 72 only; zero rater names or IDs read in `exp83_lib.py`):** `N=251` (`100` files, `25` tasks, `251` non-`A1` ratings) and `N=316` (`100` files, `25` tasks, `316` non-`A1` ratings). Rater minutes aggregated from `TTJ Exp 09` committed CSVs (`103` non-blank `minutes_spent` cells out of `251` non-`A1` scored main rows; zero names or IDs written).
- **Frozen judge series analyzed:** `17` complete series × `3` variants (`raw`, `ce_map`, `pearson_map`) = `51` configurations per frame (`LOTO25` and `TEST10`), reused verbatim from Experiment 72 loaders (`69B`, `71B`, `TTJ Exp 27 H2/H3`, `TTJ Exp 28 H4`, and `4` deterministic judge-free baselines).

---

## 2. What Is Unfinished or Deferred

1. **Cross-check with Grok Bot's Experiment 79 once its `results.md` lands:** At commit `30fe0b6` on `main`, `experiments/79_rater_budget_learning_curve_tasks_vs_raters_start_02Dec2026/` contains only `PREREG.md` (awaiting Experiment 77's newly scored forecasts). Section 10 of `results.md` compares our completed numbers against Experiment 79's pre-registered rules; a side-by-side table of final numbers should be appended once Experiment 79 finishes.
   - *Suggested hand-off (suggestion):* **Task:** Cross-check Experiment 83 vs Experiment 79 final `results.md` numbers and reconcile any differences. **Suggested model + effort + harness:** `gpt-6-astra` (`xhigh` / `ultra` effort) in `Codex CLI` (or `claude-opus-5-5` `max` effort in `Claude Code`).
2. **Optional live Google Sheets count receipt (`PREREG.md` line 94):** Skipped intentionally to keep execution strictly offline (`no internet` per `AGENTS.md` default) and deterministic on frozen snapshots.
3. **Mega Tech Report fragment (`latex/results/83_more_data_help_tasks_vs_raters_power.tex`):** Written and compiled into `latex/mega_tech_report.pdf`; once Grok Bot's Experiment 79 finishes, rebuild `mega_tech_report.pdf` if Experiment 79 adds a companion fragment.
   - *Suggested hand-off (suggestion):* **Task:** Rebuild `latex/mega_tech_report.pdf` after all overnight experiments (`Exps 75–84`) finish landing on `main`. **Suggested model + effort + harness:** `claude-sonnet-5-5` (`high` effort) in `Claude Code`.
4. **Next human-rating wave packet (`+35` non-ceiling tasks at `r = 2` raters/file, `~19–28` rater hours):** Awaits Brando's go-ahead after his Dec 10 defense (`trustworthy-theorem-judges` Experiment 09 owns packet creation).
   - *Suggested hand-off (suggestion):* **Task:** Select `35` non-ceiling `VBV1`/`VBV2.1`/`VBV3` tasks (including `DT`-refuted candidates) for wave 2 human rating packets. **Suggested model + effort + harness:** `Gemini 4 Carbon` (`high` effort) in `Antigravity CLI`.

---

## 3. Claims Independent Post-Dec-7 Mega QA Should Attack

Independent reviewers (`Gemini 4 Carbon high`, `Claude Opus / Fable`, `Codex GPT-6 Astra xhigh`, `Grok`) auditing this folder after Dec 7 should try to break the following claims:

1. **Pre-registration integrity and Amendment 1 timing:** Verify via `git log -p -- experiments/83_more_data_help_tasks_vs_raters_power_start_02Dec2026/PREREG.md` that `6b9e088` landed before any scripts ran, that Amendment 1 (`d38195b`) only clarified the `eval_71a.py` (`seed=70`) vs `sealed_eval` (`seed=69`) RNG seed offset in Gate G0 before any scoring ran, and that zero lines of `PREREG.md` were edited after `d38195b`.
2. **Why `C2` failed (`b = -0.2322 [-0.4100, -0.1518]` on `ref_gpt41_cemap`):** Attack whether `OLS` of `log(mean_width)` on `log(K)` over `K in {5, 10, 15, 20, 25}` is downward-biased in magnitude by small-sample percentile bootstrap bias at `K = 5` (`5`-task bootstrap misses rare non-`5` outlier tasks under a `73.1%` score-`5` ceiling), and check whether studentized-`t` or variance-based scaling (`log Var(d_bar) ~ -1.0 log K`) gives `-0.50` while percentile bootstrap width gives `-0.23`. Confirm that under the literal `PREREG.md` rule, `C2` must still be scored `FAIL` (`INCONCLUSIVE (NOT SUPPORTED)`).
3. **Three-level method-of-moments variance decomposition (`exp83_lib.py:var_components`):** Verify algebraically and numerically that with unequal `m_i` across files (`2..5` ratings/file) and balanced `f = 4` files/task:
   - `E[vF.mean() - sR * mean(1/m)] = sigma2_F`, and
   - `E[var(tmeans, ddof=1) - vF.mean() / f] = sigma2_T`,
   because both `var(tmeans, ddof=1)` and `vF.mean() / f` carry the exact same rater-noise term `(sigma2_R / f) * mean(1/m)`. Also attack the effect of `max(..., 0.0)` truncation when `sigma2_T_raw < 0` (`h4_codex_astra:raw` on `LOTO25` has `sigma2_T_raw = -1.42e-4`, truncated to `0`), which could slightly understate `K80` if true `sigma2_T > 0`.
4. **Kendall `tau-b` pooling across `raw`, `ce_map`, and `pearson_map` (`51` configurations):** Attack whether pooling all `51` configurations inflates `tau-b` (`0.951–0.981`) because poorly calibrated `raw` forecasts stay separated from `ce_map` forecasts. Check our diagnostic within-variant `tau-b` values (`ce_map`-17 `tau-b = 0.9412` on `LOTO25` and `0.9265` on `TEST10`, still above the `316` task-bootstrap reference medians) in `results/a_paired_251_vs_316.json`.
5. **Selection bias in `minutes_spent` (`103 / 251` non-blank rows):** Check whether the `148` blank `minutes_spent` rows come from raters who took systematically longer or shorter than the `4.0`-minute median (`p25 = 4.0, p75 = 4.0`, mean `4.24` min), which would scale the next-wave rater-hour table proportionally.
6. **Zero-leakage and number-token audit:** Confirm every decimal in `results.md` matches `results/*.json` / `results/rendered_tables.md`, and confirm zero API keys, tokens, rater names, or per-rater rows appear anywhere in tracked files or logs.
