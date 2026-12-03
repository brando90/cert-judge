# Experiment 83 (12-02-2026): Does More Rater Data Help, and How Many More Tasks Are Needed?

**Date:** 12-02-2026 (America/Los_Angeles)
**Agents & lanes:**
- Stage 1 pre-registration (`PREREG.md`, commit `6b9e088`) & initial library draft: experiment agent E83 for `ub9sc` (`Claude Code`, `claude-opus-5-5`, Stanford plan lane) on `skampere1`.
- Stage 2 pre-run G0 provenance amendment (`d38195b`), full deterministic execution, figures, verification, and report: experiment agent E83 continuation for `ub9sc` (`Antigravity CLI`, `Gemini 4 Carbon (high effort)`, `agy-gemini` lane) on `skampere1`.
- **Compute & spend:** Deterministic CPU Python (`$0.00` API spend, zero model calls, no Lean compilation, `no DT applicable`, `no internet`).

## Summary

- **Pre-registered `H1` verdict:** **`INCONCLUSIVE (NOT SUPPORTED)`** (`Gate G0 = PASS`, `C1 = PASS` at `97.6%` / `97.3%` non-rater `dRPS` variance share, `C2 = FAIL` because `ref_gpt41_cemap` has K-curve exponent `b = -0.2322 [-0.4100, -0.1518]` with `b_hi >= -0.20` while `best_frontier` passes at `-0.3606 [-0.4214, -0.2634]`, `C3 = PASS` at `Ratio(3 -> all) = 1.0034` / `1.0205`, `F1 = FALSE`).
- **65-rating increment (`N=251` -> `N=316`):** **`no measurable help`** (`0 / 12` named arm-metric comparisons achieve both favourable `Delta` 95% CI `< 0` and `dRPS` CI width ratio `<= 0.95`).
- **Tasks needed & cert-judge status:** `ref_gpt41_cemap` loses to `CONST` on `25`-task `LOTO25` (`+0.0050 [+0.0004, +0.0109]`) and ties `CONST` on `10`-task `TEST10` (`-0.0029 [-0.0090, +0.0014]`), where judge-free `lev_cemap` (`-0.0030`) and `length_ratio_capped:ce_map` (`-0.0041`) beat `CONST`. Detecting `|dRPS| = 0.0029` at 80% power requires **`181` tasks** under `LOTO25` variance components (up to **`366` tasks—hundreds of tasks**—at the upper 95% CI of `sigma2_T`, or `1,207–3,594` tasks at frontier variance), whereas frontier raw judges (`best_frontier = h4_agy_argon:raw`, `h4_codex_astra:raw`, `H3_astra_native_probs:raw`) beat `CONST` by `-0.025` to `-0.036` `dRPS` and reach 80% power in **`17 to 24` tasks** (`LOTO25`).

## Files

- [PREREG.md](PREREG.md) — Pre-registered hypothesis, falsifier, numeric decision rule, and pre-run G0 seed-offset amendment.
- [results.md](results.md) — Full results report (verdict first, `RPS` / `CE` / `TVD` primary tables, 3-level variance decomposition, MDE/power tables, next-wave rater-hour budgets, Lean-outcome assessment, and comparison with Grok Bot's Experiment 79).
- [HANDOFF.md](HANDOFF.md) — Execution ledger, counts, costs, unfinished items, and post-Dec-7 independent Mega QA attack checklist.
- `scripts/` — `exp83_lib.py`, `run_exp83.py`, `render_results.py`.
- `tests/` — `test_exp83.py` (`4 / 4` synthetic unit tests).
- `results/` — Machine-readable JSON/CSV outputs (`g0.json`, `a_paired_251_vs_316.{json,csv}`, `b_k_curve.{json,csv}`, `c_rater_curve.{json,csv}`, `d_variance_components_mde.json`, `d_mde_table.csv`, `e_rater_minutes.json`, `verdict_summary.json`, `rendered_tables.md`) and grid-enabled figures (`fig_exp83_learning_curves_and_power.png`, `fig_exp83_paired_251_vs_316.png`).
- `logs/` — Full run and from-scratch reproduction transcripts.
