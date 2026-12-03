# 12-02-2026 — Experiment 78: proxy-metric search with proper selection and a single sealed test

**Bottom line: NO GOOD PROXY FOUND under the preregistered rule.** The selection rule passes the two `native_main` clauses and fails the fresh-task clause.

Search and selection:
- 53 candidates:
  - 21 judge arms, each raw and with an ordinal ce_map fitted on the 10 train tasks;
  - 10 cheap proxies (both registered edit similarities, structural features, length ratio, seeded random);
  - CONST.
- The lowest normalized validation RPS picks `h4_agy_opus:raw`, at val norm RPS 0.432. That is claude-opus-5-5-high with the verbalized H4 prompt, run 165/175 through Antigravity CLI and 10/175 through Claude CLI (frozen TTJ Exp 28 forecasts).

Single sealed test evaluation (10 tasks) of the selected proxy:
- **(i) passes:** RPS 0.0339 vs CONST 0.0558, dRPS -0.0219 [-0.0501, -0.0055].
- **(ii) passes:** normalized RPS 0.608 <= 0.90.
- Secondary scores: dCE -0.195 nats [-0.453, -0.040], dTVD -0.060 [-0.090, -0.029].
- **(iii) fails:** on the 25 task-disjoint `old` tasks, dRPS vs CONST_LOTO_old is -0.0517 [-0.1031, +0.0045], so hi >= 0.

Other findings:
- **Correlation cannot choose the calibration.** The best validation Spearman (0.826) is a tie between `H2_astra:raw` and `H2_astra:ce_map` (gpt-6-astra, Codex CLI, H2 prompt, 3 binned repeats; frozen Exp 72 Panel B). The map is monotone, so the two have the same ranks. On the sealed test the raw version loses to CONST (dRPS +0.0304 [+0.0032, +0.0499]) and the mapped version beats it (-0.0201 [-0.0293, -0.0107]). Spearman picks the judge but is blind to the calibration; RPS decides between the two.
- Raw verbalized frontier forecasts beat their own ce_map versions on validation (the top 6 are all raw). The 4-demo H3 prompt (`H3_astra_native_probs:raw`) ranks 3rd, with test dRPS -0.0252 [-0.0477, -0.0055].
- No cheap proxy is close. The best is capped length ratio + ce_map at rank 25 (val norm RPS 0.963); CONST is at rank 32.

**Comparison with ub9sc's E82** (nested 20x5 task cross-validation, 139 candidates, personal-codex lane):
- E82 reports its good-proxy rule SUPPORTED on `native_main`: nested-selected minus CONST -0.03710 [-0.06099, -0.01641], sealed -0.03224 [-0.05708, -0.01660], with sealed pick `h4_agy_opus|temp_map`.
- Exp 78 agrees on everything E82 tests: the same judge family is selected, and it beats CONST on the sealed split with RPS, CE and TVD agreeing.
- The verdicts differ because Exp 78 preregistered a third clause, a check on 25 task-disjoint tasks, which E82 does not have. That clause fails.
- Together they say that, with the ratings we have, a good proxy exists *within* the `native_main` packet and has not been shown to transfer to new tasks and raters.

Status: real full run, CPU, $0. The sealed test split was evaluated once per listed candidate: the top 5 by validation plus the Spearman-tied pair, for transparency. The decision uses the top-1 only. Tables are rendered from `results/exp78_proxy_search.json`.

## Full tables (rendered from the JSON)

### Validation ranking (top 15 of 53; CONST val RPS 0.1140)
| rank | proxy | kind | val RPS | val norm RPS | val CE | val Spearman |
|---|---|---|---|---|---|---|
| 1 | h4_agy_opus:raw | judge | 0.0492 | 0.432 | 0.737 | 0.747 |
| 2 | h4_agy_argon:raw | judge | 0.0545 | 0.478 | 0.780 | 0.532 |
| 3 | H3_astra_native_probs:raw | judge | 0.0617 | 0.541 | 0.958 | 0.759 |
| 4 | h4_codex_astra:raw | judge | 0.0641 | 0.563 | 0.998 | 0.772 |
| 5 | h4_codex_astra_rerun_1202:raw | judge | 0.0661 | 0.580 | 1.030 | 0.779 |
| 6 | api_verbal_gpt_5_4:raw | judge | 0.0781 | 0.685 | 1.029 | 0.760 |
| 7 | h4_agy_opus:ce_map | judge | 0.0822 | 0.721 | 1.310 | 0.746 |
| 8 | api_verbal_gpt_5_4:ce_map | judge | 0.0860 | 0.755 | 1.348 | 0.760 |
| 9 | H2_opus:ce_map | judge | 0.0877 | 0.770 | 1.369 | 0.681 |
| 10 | h4_codex_astra:ce_map | judge | 0.0884 | 0.776 | 1.398 | 0.772 |
| 11 | H2_astra:ce_map | judge | 0.0891 | 0.782 | 1.387 | 0.826 |
| 12 | H3_astra_native_probs:ce_map | judge | 0.0892 | 0.782 | 1.404 | 0.759 |
| 13 | api_native_gpt_5_4:ce_map | judge | 0.0894 | 0.784 | 1.360 | 0.574 |
| 14 | h4_codex_astra_rerun_1202:ce_map | judge | 0.0894 | 0.785 | 1.407 | 0.779 |
| 15 | H2_opus:raw | judge | 0.0896 | 0.786 | 1.062 | 0.681 |

### Single sealed test evaluation (10 tasks); decision uses top-1 `h4_agy_opus:raw` only
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_agy_opus:raw (SELECTED) | 0.0339 | 0.0558 | 0.608 | -0.0219 [-0.0501, -0.0055] | -0.195 [-0.453, -0.040] | -0.060 [-0.090, -0.029] | 0.259 [-0.125, 0.520] | 0.893 [-0.087, 0.971] | 4.43 / 4.77 / -0.33 / 0.42 / 0.75 |
| h4_agy_argon:raw | 0.0220 | 0.0558 | 0.394 | -0.0338 [-0.0547, -0.0201] | -0.352 [-0.525, -0.237] | -0.182 [-0.237, -0.127] | 0.439 [0.017, 0.740] | 0.926 [-0.021, 0.979] | 4.68 / 4.77 / -0.08 / 0.22 / 0.88 |
| H3_astra_native_probs:raw | 0.0306 | 0.0558 | 0.549 | -0.0252 [-0.0477, -0.0055] | 0.031 [-0.438, 0.801] | -0.183 [-0.278, -0.073] | 0.359 [-0.001, 0.610] | 0.837 [0.087, 0.974] | 4.75 / 4.77 / -0.01 / 0.22 / 0.80 |
| h4_codex_astra:raw | 0.0241 | 0.0558 | 0.431 | -0.0318 [-0.0515, -0.0163] | -0.334 [-0.438, -0.209] | -0.220 [-0.286, -0.142] | 0.540 [-0.088, 0.770] | 0.898 [0.000, 0.986] | 4.77 / 4.77 / +0.01 / 0.18 / 0.85 |
| h4_codex_astra_rerun_1202:raw | 0.0240 | 0.0558 | 0.430 | -0.0318 [-0.0526, -0.0151] | -0.343 [-0.494, -0.206] | -0.215 [-0.278, -0.142] | 0.511 [-0.007, 0.745] | 0.894 [-0.074, 0.982] | 4.77 / 4.77 / -0.00 / 0.19 / 0.85 |
| H2_astra:ce_map (Spearman-selected, contrast) | 0.0358 | 0.0558 | 0.641 | -0.0201 [-0.0293, -0.0107] | -0.122 [-0.211, -0.019] | -0.114 [-0.151, -0.073] | 0.506 [0.165, 0.768] | 0.814 [0.069, 0.954] | 4.64 / 4.77 / -0.12 / 0.33 / 0.61 |
| H2_astra:raw | 0.0862 | 0.0558 | 1.545 | 0.0304 [0.0032, 0.0499] | 0.088 [-0.063, 0.225] | 0.063 [0.041, 0.089] | 0.506 [0.144, 0.768] | 0.848 [0.102, 0.971] | 3.67 / 4.77 / -1.10 / 1.17 / 0.18 |

### Fresh old-set check of `h4_agy_opus:raw` (vs CONST_LOTO_old)
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_agy_opus:raw | 0.1307 | 0.1825 | 0.716 | -0.0517 [-0.1031, 0.0045] | -0.329 [-0.709, 0.036] | -0.179 [-0.278, -0.081] | 0.654 [0.371, 0.830] | 0.726 [0.549, 0.842] | 2.93 / 2.63 / +0.30 / 0.84 / 0.71 |

### Decision
```
{
 "i_beats_const_test": true,
 "ii_norm_test_rps_le_0.90": true,
 "iii_beats_const_loto_old": false,
 "fresh_computable": true,
 "GOOD_PROXY_FOUND": false
}
```

## Caveats and deviations
- The 10 sealed test tasks are the same 69C split earlier repo experiments used (69C, 72, E80, E82). "Sealed" means sealed for this selection, not never inspected.
- The fresh check uses the `old` set, which has a different rater pool (11.3% of ratings are 5, against 73.1% on `native_main`). Task and rater shift are confounded.
- QA fixes, consensus of Codex CLI (gpt-6-astra xhigh) and Antigravity (gemini-4-carbon-high); reviews in `qa/`:
  - Completed the preregistered roster: the Exp 72 Panel B arms `H2_astra`, `H2_opus`, `H3_astra_native_probs`, and both registered edit similarities. `difflib.SequenceMatcher` and normalized Levenshtein were computed on gold-reference vs candidate text in `data/edit_sim_features_175.csv` by `scripts/edit_feats.py`.
  - Added a deterministic tie-break for the Spearman contrast.
  - Removed the earlier "correlation selection is a disaster (7.4x CONST)" claim. It only held without the Panel B arms.
- The top-1 selection did not change after the fixes.
- Seeds 7800+ and 7810 are used, not the PREREG's 78. B = 2000 as preregistered.
- Reproduce: from `scripts/`, `python3 exp78.py ../results`.
- Number check: `scripts/check_numbers.py` passes except for the six E82 numbers quoted from `experiments/82_*/results.md`.
