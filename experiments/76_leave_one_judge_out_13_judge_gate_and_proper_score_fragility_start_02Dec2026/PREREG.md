# Exp 76 PREREG: leave-one-judge-out over the 13-judge gate (primary falsifier) and proper-score fragility

Written 12-02-2026 ~22:35 PST, before running. Owner: Grok Bot (Cert Judge executor); deterministic CPU Python on Brando's Mac. Inputs are committed files only, $0.

## Known fact we pre-register against
Exp 58 (10-30-2026): `C_ms_gold` passes E39's gate (Spearman >= 0.45 and permutation p < 0.05) on 13 open-weight judges at plain Spearman 0.460 (114 units, CI 0.292 to 0.603). Descriptively it falls below the bar without Gemma 3 27B (0.417), Qwen3 32B (0.417), Qwen3 14B (0.437) or Qwen3.6-27B (0.393).

## Part A (primary): E58 gate, all 13 single drops and all 78 pair drops
Input: `experiments/58_*/results/full_13_judges_2026-10-30/ANALYSIS.json` per-unit `indices.C_ms_gold` and `criteria.heldout.spearman`. For each drop: plain Spearman, permutation p (10,000, seed 58), unit bootstrap 95% CI (10,000), model-cluster bootstrap CI (10,000, models resampled), and PASS/FAIL under the frozen gate. We first reproduce the full-panel numbers (0.460, p 0.0001) to 1e-3; if that fails we stop and report.
- FALSIFIER F76-1 (fires if any single drop FAILS the gate): "the 13-judge gate is not robust to removing one judge." Also reported: share of the 78 pair drops that pass, and whether any CI lower bound clears 0.45 (a robust pass would need that).

## Part B: proper-score fragility of the same kind of gate
B1 (E60 proper targets): Exp 70 `results/study3_e60_e58_replication.json` units carry the label-free proxies and proper-score targets (`raw_all5_rps`, `ce_cal_all5_rps`, lower is better). For `C_ms_gold` and `P_e39_fullcov_brier`, gate analog = Spearman(proxy, -target) >= 0.45 and permutation p < 0.05; recompute on the full pool and for every leave-one-model-out drop, seed0 (26 units) and seed1 (36 units).
B2 (VeriBench proper-score panel): on `native_main` (N=316) with every complete judge arm (Exp 72 Panel A/B frozen arms plus Exp 77 arms with 175/175 coverage), drop each judge in turn and recompute (i) the proper-score selection rule (lowest validation RPS on the 69C sealed 10/5/10 split, `raw` or `ce_map`) and its test dRPS vs CONST with task-bootstrap CI, and (ii) the uniform logit-average ensemble's test dRPS. FALSIFIER F76-2: the "beats CONST" verdict of (i) or (ii) flips under one drop.
- E58 per-item harvests (needed for item-level RPS/CE/TVD on the E58 units themselves) are not on SNAP; 8 of 13 judges' raw harvests exist only on FarmShare, which is off-limits tonight. So E58-unit proper scores are recorded as NOT COMPUTABLE, with B1/B2 as the proper-score check.

## Reporting
Gate statistic per drop with intervals; RPS/CE/TVD first for B2; Spearman/Pearson secondary.
