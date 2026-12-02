# Experiment 72 results: frozen forecasts re-scored on 250, 251 and 316 VeriBench human ratings

Date: 12-01-2026. Pre-registration: [PREREG.md](PREREG.md) (not edited). Harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5; scoring is deterministic CPU code, no model call produced any score ($0, zero judge calls, zero Lean checks).

## Bottom line

**The live N=316 wave GOES AGAINST the claim that it makes the cert-judge evaluations more trustworthy, under the PREREG "supports" rule. Condition C1 fails: `ref_gpt41_cemap` and `xjudge_cemap_val_rps` no longer beat CONST on RPS once the live ratings are added.** C2 holds, C3 fails, and the dRPS-vs-CONST CIs got wider rather than tighter (the Spearman test-split CI width narrowed, ratio 0.78 to 0.84, for three 69B judges, but the split-jump rule still fails for all 13).

Numbers first (RPS, CE in nats, TVD; lower is better; sealed test split, 10 test tasks, 71A 5-judge pool; dRPS is judge minus CONST, negative is better):

| Method | RPS | CE | TVD | dRPS vs CONST at N=250 [95% CI] | dRPS vs CONST at N=316 [95% CI] | beats CONST at N=316 |
|---|---:|---:|---:|---|---|:---:|
| `const` (train ratings only) | 0.0558 | 0.734 | 0.385 | reference | reference | - |
| `ref_gpt41_cemap` | 0.0529 | 0.736 | 0.362 | -0.0025 [-0.0056, -0.0003] (beats) | -0.0029 [-0.0089, 0.0018] | no |
| `xjudge_cemap_val_rps` | 0.0531 | 0.736 | 0.362 | -0.0025 [-0.0056, -0.0003] (beats) | -0.0027 [-0.0066, 0.0006] | no |
| `ens_uniform_cemap` | 0.0530 | 0.736 | 0.364 | -0.0024 [-0.0059, 0.0008] | -0.0028 [-0.0073, 0.0013] | no |
| `ens_logit_avg_cemap` | 0.0527 | 0.733 | 0.362 | -0.0026 [-0.0062, 0.0007] | -0.0031 [-0.0077, 0.0009] | no |

`xjudge_cemap_val_rps` is a selector: it picked `api_gpt_4_1:ce_map` at N=250 and `api_gpt_5_4_mini:ce_map` at N=316, so its two cells are different methods. `ref_gpt41_cemap` is the fixed-method comparison.

The point estimates moved slightly in the favourable direction (about -0.0003 on dRPS). The intervals widened by more than that (ref_gpt41_cemap width 0.0052 to 0.0107, ratio 2.05), so the upper bounds moved from below zero to above zero.

Bridged frontier judges (25-task leave-one-task-out, raw forecasts, N=316, RPS / CE / TVD): `h4_agy_argon` 0.0379 / 0.580 / 0.232, `h4_codex_astra` 0.0381 / 0.614 / 0.205, `H3_astra_native_probs` 0.0404 / 0.753 / 0.211, `h4_agy_opus` 0.0417 / 0.646 / 0.295, against CONST 0.0740 / 0.904 / 0.361 and the best 69B raw judge (`api_gpt_4_1`) 0.1418 / 5.726 / 0.476. All four beat CONST (dRPS CI hi < 0) and have lower RPS, CE and TVD than every 69B raw judge. Their Spearman is 0.59 to 0.70 (secondary).

CI width (dRPS vs CONST, `width_ratio` = width(N=316) / width(N=250)): median 1.25 over the 21 CIs I selected as the PREREG C3 set (13 LOTO ce_map plus 8 sealed 71A 5-judge; see Deviation 5): 18 wider (ratio > 1.05), 3 unchanged (0.95 to 1.05), 0 modestly or materially tighter. Against N=251 the median is also 1.25. Any alternative set I tried (all 45 ce_map / ensemble CIs: median 1.09) also gives a median above 0.85.

**Gate G0 FAILED at the 1e-12 tolerance** on this machine (numpy 2.5.5, scipy 1.18.1, Linux x86_64): all six committed JSON files miss by 4e-6 to 1.8e-2 on some leaves (details and attribution in the G0 section). Every headline value above was computed in one environment for all three snapshots, so the N=250 / N=251 / N=316 comparison is internally consistent, but the N=250 column does not reproduce the committed `eval_71a.json` bit for bit (largest leaf difference 1.2e-4, a CE bound of a single-judge context row, not an RPS quantity; on the dRPS-vs-CONST leaves that decide C1 and H2 the largest difference is 3.6e-6).

## Verdicts on H1 to H5 and on the "supports" rule

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1 (`ref_gpt41_cemap` and `xjudge_cemap_val_rps` (a selector whose pick changed between N=250 and N=316) beat CONST on N_live, and rps_3 beats Pearson_3 on 5/5 judges) | **NOT SUPPORTED** (first part fails) | Both fail `hi < 0` at N=316 (hi +0.0018 and +0.0006). The second part holds: rps_3 - pearson_3 has hi < 0 on 5/5 judges (Table 3). |
| H2 (`ens_logit_avg_cemap` and `ens_uniform_cemap` cross `hi < 0` or move closer to 0) | **NOT SUPPORTED** | Neither crosses. hi moved away from 0: `ens_logit_avg_cemap` +0.0007 to +0.0009, `ens_uniform_cemap` +0.0008 to +0.0013. |
| H3 (median width_ratio in [0.86, 1.05], not <= 0.85) | **NOT SUPPORTED, falsified from the other side** | Median 1.248 (> 1.05, class "wider"). The "not <= 0.85" part of the prediction is right, but the CIs widened beyond the predicted band. |
| H4 (correlation instability persists; frontier judges have Spearman >= 0.50 and better losses) | **SUPPORTED** (all three clauses) | (i) median Spearman CI width on the 10-task splits is 0.775 (>= 0.35); (ii) Delta_split_Spearman >= 0.20 on 5/5 69B judges at N=316 (0.72 to 1.06); (iii) the four frontier judges have Spearman 0.59 to 0.70 on 25 tasks and lower RPS, CE and TVD than every 69B raw judge. |
| H5 (H3 / h4 judges beat 69B raw on RPS, CE, TVD and beat CONST) | **SUPPORTED** | Table 6 and Table 7 (LOTO and sealed test) and `results/hypotheses_H1_H5.json`. |

"Supports" rule (PREREG section 4): C1 **fails** (the two sealed 71A methods have hi > 0 at N=316; the four bridged judges under LOTO ce_map do beat CONST), C2 **holds** (rps_3 beats Pearson_3 on 5/5 judges, rps_4 versus Pearson_4 is a tie on 4/5 and a win on 1/5, `xjudge_cemap_val_rps` ties its Pearson selector at -0.00007 [-0.0060, 0.0055], zero reversals), C3 **fails** (median width_ratio 1.25 > 0.85). Verdict: **GOES AGAINST / REFUTES**, as the PREREG states for a C1 failure. This is the opposite of the claim that the larger rating wave tightens the evidence.

Secondary PREREG rules: the split-jump rule ("0.6 / 0.8 / 0.8" improves) is met by 0 of 13 judges for Spearman and 0 of 13 for Pearson (Table 10; Delta_split Spearman rose for 11 of the 13 judges, and rho_test is negative for the five 69B judges). The paired skill-change rule (RPS_judge minus RPS_CONST, N=316 versus N=250, LOTO ce_map, mean < 0 and hi < 0) is met only by `H2_astra`, `H3_astra_native_probs` and `h4_codex_astra`; none of the 69B or 71B judges improves (`results/hypotheses_H1_H5.json`, key `skill_change_loto_ce_map_live_minus_250`).

## Data and denominators

- Harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5. Scoring is deterministic CPU code (`scripts/run_exp72.py`), no model call produced any score.
- Ratings fetched read-only from the public `docs.google.com` CSV exports of the 33 `native_main` sheets in `RAW_MANIFEST.json`: **12-01-2026 11:47:42 PST (12-01-2026 19:47:42 UTC)**. `T30` returned HTTP 401 and is logged as unverified. `A1` excluded (0 rows). The raw snapshot is kept outside the repo (sha256 `d36e497a73f4927f7f2335fd2a3793c6c6386994539a6835adc0692a99ff6c9a`) and is not committed. Only per-item histograms and per-rater-ID counts are written to `results/`.
- Files: 100/100 required files covered for every judge in Panel A (7 judges, `snap_qwen3_8b_cot` logged as UNMEASURED_OFFLINE_WEIGHTS_MISSING) and Panel B (`H2_astra`, `H2_opus`, `H3_astra_native_probs`, `h4_codex_astra`, `h4_agy_opus`, `h4_agy_argon`, `edit_similarity` x2, `length_ratio_capped`, `seeded_random_uniform`). Exp 67 `P8_STRICT_B` (gpt, opus, qwen) logged as NOT_RECOMPUTABLE_WITHOUT_NEW_CALLS.
- Tasks: 25/25 for LOTO; 10/5/10 train/validation/test for the sealed split (10 test tasks for 69C and 71A).
- Bootstrap: B=2000, seed 69, task-cluster. Every paired dRPS / CE / TVD CI has 2000/2000 finite draws. Correlation CIs report finite/draws in the tables (correlation CIs have between 1296 and 2000 finite draws out of 2000; the lowest are Panel B rows on the 10-task test split in Table 7 and the validation split in Table 10).
- Environment: Python 3.12.3, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, python-Levenshtein 0.27.5, Linux x86_64 (`results/sha256_pin_verification.json`). All SHA-256 pins in PREREG section 3 match.

Ratings per rater ID (IDs only, no names, no per-rater rows):

| Rater ID | N=250 | N=251 | N=316 live |
|---|---:|---:|---:|
| `T05` | 100 | 100 | 100 |
| `T06` | 16 | 16 | 16 |
| `T08` | 100 | 100 | 100 |
| `T10` | 0 | 1 | 53 |
| `T12` | 30 | 30 | 30 |
| `V02` | 1 | 1 | 1 |
| `V04` | 3 | 3 | 16 |
| total | 250 | 251 | 316 |

Ratings per split (train, validation, test are the sealed 10/5/10 tasks; 4 files per task):

| Split | Tasks | Items | N=250 ratings | N=251 ratings | N=316 ratings |
|---|---:|---:|---:|---:|---:|
| train | 10 | 40 | 101 | 101 | 129 |
| validation | 5 | 20 | 47 | 48 | 63 |
| test | 10 | 40 | 102 | 102 | 124 |
| all | 25 | 100 | 250 | 251 | 316 |

Items by number of ratings:

| | N=250 | N=251 | N=316 |
|---|---:|---:|---:|
| 2 items with | 52 | 52 | 24 |
| 3 items with | 46 | 45 | 42 |
| 4 items with | 2 | 3 | 28 |
| 5 items with | 0 | 0 | 6 |

Changes between snapshots (shared item-by-rater cells): N=250 to N=251 adds 1 rating, 0 edits; N=251 to N=316 adds 65, 0 edits; N=250 to N=316 adds 66, 0 edits. The live wave adds ratings only; no earlier score was changed.

## Gate G0 (reproduce the committed N=250 outputs to 1e-12): FAILED

I evaluated the committed forecast files against the N=250 histograms with the committed `eval_69b.py`, `eval_69c.py`, `eval_71a.py` (unchanged, reused verbatim) and compared every float leaf with the committed JSON. Strings and bools match exactly in all six files (0 non-float mismatches). Reading the committed raw rating CSVs instead of the histograms gives identical differences.

| Committed file | Float leaves | Leaves over 1e-12 | Max abs diff | Spearman leaves over 1e-12 | Max abs diff excluding Spearman | Non-float mismatches | 1e-12 |
|---|---:|---:|---:|---:|---:|---:|:---:|
| `eval_69b_all_measured` | 75 | 1 | 4.748e-04 | 1 | 0.000e+00 | 0 | FAIL |
| `eval_69c_all_measured` | 100 | 54 | 1.289e-05 | 0 | 1.289e-05 | 0 | FAIL |
| `eval_71a` | 695 | 356 | 1.212e-04 | 0 | 1.212e-04 | 0 | FAIL |
| `eval_71b_loto` | 30 | 2 | 1.800e-02 | 2 | 0.000e+00 | 0 | FAIL |
| `eval_71b_sealed` | 40 | 20 | 3.962e-06 | 0 | 3.962e-06 | 0 | FAIL |
| `eval_71a_plus_71b_ensemble` | 851 | 463 | 1.212e-04 | 0 | 1.212e-04 | 0 | FAIL |

The three PREREG gate files are the first three rows; the last three are extra checks.

- **`eval_69b_all_measured` (75 leaves):** exactly one leaf misses, the `api_gpt_5_4` Spearman (0.035083 here, 0.035558 committed, difference 4.7e-4). Every other leaf (RPS, CE, TVD, bootstrap CIs, Pearson) agrees to 9e-16 or better. Cause, verified: three pairs of expected values from that judge differ by about 1e-16, and `metrics._rank_array` ties by exact float equality, so whether such a pair is tied depends on the last bit of `np.dot`. Treating the 2.3208 pair as tied reproduces the committed 0.035557703066609055 exactly (`results/gate_g0_report.json`, key `ev_near_tie_diagnostic_69b`). `eval_71b_loto` fails the same way (Spearman only, up to 1.8e-2 for the reasoning-first judges).
- **`eval_69c_all_measured`, `eval_71a`, `eval_71b_sealed` and the 7-judge file:** 54, 356, 20 and 463 leaves miss, all in fitted-map quantities (ce_map / Pearson-map test RPS, CE, TVD and the bootstrap bounds that depend on them), by at most 1.3e-5, 1.2e-4, 4.0e-6 and 1.2e-4. For example, `api_gpt_5_4` test RPS is 0.051752 here and 0.051758 committed. These look like optimizer-stopping differences in the L-BFGS-B / SLSQP fits.
- **Sensitivity run:** repeating the six evaluations in a separate virtual environment with numpy 2.2.6 and scipy 1.16.3 (the versions recorded in the Experiment 68 write-up) gives **identical** differences (`results/g0_sensitivity_numpy2.2.6_scipy1.16.3.json`). So the miss is not a numpy or scipy version effect. My hypothesis is a CPU / BLAS platform difference (the committed numbers were probably produced on a different machine than this Linux x86_64 host); I could not test that, and I could not run the committed code on the original machine.
- **Effect on conclusions:** the largest miss on any `vs_const_rps` leaf of `eval_71a.json` is 3.6e-6 (1.1e-6 on the `ref_gpt41_cemap` hi); the 1.2e-4 maximum is a CE bound. At N=316 the C1 bounds are +0.0018 (`ref_gpt41_cemap`) and +0.0006 (`xjudge_cemap_val_rps`), hundreds of times the RPS miss, and the N=250 `ref_gpt41_cemap` bound of -0.0003 is about 300 times it, so neither the C1 failure nor the N=250 "beats CONST" status is a G0 artifact. The N=250 baseline here reproduces the PREREG's own statement that the two ensembles missed `hi < 0` by +0.0007 and +0.0008.
- **Spearman is platform-fragile:** because of the tie rule above, Spearman values (the secondary column) can shift by 5e-4 for single-token judges and up to 1.8e-2 for reasoning-first judges across platforms. No decision rule here depends on a Spearman difference that small, except that the H4 / split-jump thresholds (0.20, 0.35, 0.50) are all far from the values reported.

## Tables

Tables below are generated by `scripts/run_exp72.py` (`results/tables.md`) and embedded unchanged. RPS, CE and TVD come first; MAE and signed bias follow; Spearman and Pearson are in the rightmost columns. "CI width" columns are the width of the dRPS-vs-CONST interval at the three snapshots and `width_ratio` is N=316 over N=250 (and over N=251).

## Table 1. Panel A, 25-task LOTO, 100/100 files, 25/25 tasks (N=316 live ratings)

RPS, CE (nats), TVD lower is better. CONST is refit on the other 24 tasks per fold. 2000 bootstrap draws over the 25 tasks, seed 69.

### 1a. raw forecasts

| Method | RPS | CE | TVD | MAE | bias (judge - human) | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |
|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|
| CONST (LOTO, 24-task fit) | 0.0740 | 0.904 | 0.361 | 0.554 | -0.018 | reference | - | - | - | - | - | - | - | - |
| `api_gpt_4_1` raw | 0.1418 | 5.726 | 0.476 | 0.731 | -0.057 | 0.0678 [0.0318, 0.1140] | no | -0.020 [-0.321, 0.315] (2000/2000) | 0.068 [-0.268, 0.411] (2000/2000) | 0.0815 | 0.0815 | 0.0823 | 1.009 | 1.009 |
| `api_gpt_4_1_mini` raw | 0.1706 | 5.897 | 0.659 | 0.904 | -0.436 | 0.0966 [0.0675, 0.1269] | no | -0.016 [-0.342, 0.330] (2000/2000) | 0.084 [-0.307, 0.404] (2000/2000) | 0.0610 | 0.0610 | 0.0594 | 0.974 | 0.974 |
| `api_gpt_5_4` raw | 0.3783 | 24.672 | 0.903 | 1.973 | -1.913 | 0.3042 [0.2277, 0.3783] | no | 0.064 [-0.237, 0.374] (2000/2000) | 0.149 [-0.161, 0.393] (2000/2000) | 0.1472 | 0.1474 | 0.1506 | 1.023 | 1.022 |
| `api_gpt_5_4_mini` raw | 0.3059 | 12.865 | 0.817 | 1.856 | -1.784 | 0.2318 [0.1596, 0.3099] | no | -0.051 [-0.357, 0.262] (2000/2000) | 0.133 [-0.188, 0.377] (2000/2000) | 0.1449 | 0.1450 | 0.1503 | 1.037 | 1.037 |
| `snap_qwen3_8b` raw | 0.2703 | 4.866 | 0.835 | 1.604 | -1.435 | 0.1962 [0.1415, 0.2515] | no | -0.025 [-0.344, 0.289] (2000/2000) | -0.051 [-0.345, 0.179] (2000/2000) | 0.1043 | 0.1044 | 0.1101 | 1.055 | 1.054 |
| `api_gpt_4_1_cot` raw | 0.1180 | 10.000 | 0.420 | 0.591 | +0.020 | 0.0440 [0.0230, 0.0670] | no | 0.180 [-0.070, 0.417] (2000/2000) | 0.303 [-0.058, 0.550] (2000/2000) | 0.0440 | 0.0441 | 0.0439 | 0.999 | 0.998 |
| `api_gpt_5_4_cot` raw | 0.3465 | 24.611 | 0.902 | 1.766 | -1.678 | 0.2725 [0.2038, 0.3326] | no | 0.136 [-0.158, 0.395] (2000/2000) | 0.172 [-0.053, 0.342] (2000/2000) | 0.1257 | 0.1258 | 0.1287 | 1.024 | 1.023 |

### 1b. ce_map (cumulative-logit map fit on the other 24 tasks)

| Method | RPS | CE | TVD | MAE | bias (judge - human) | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |
|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|
| CONST (LOTO, 24-task fit) | 0.0740 | 0.904 | 0.361 | 0.554 | -0.018 | reference | - | - | - | - | - | - | - | - |
| `api_gpt_4_1` ce_map | 0.0790 | 0.958 | 0.371 | 0.578 | +0.005 | 0.0050 [0.0003, 0.0108] | no | -0.644 [-0.803, -0.301] (2000/2000) | -0.407 [-0.641, -0.229] (2000/2000) | 0.0071 | 0.0071 | 0.0105 | 1.476 | 1.479 |
| `api_gpt_4_1_mini` ce_map | 0.0779 | 0.952 | 0.365 | 0.562 | +0.022 | 0.0039 [0.0001, 0.0089] | no | -0.491 [-0.695, -0.201] (2000/2000) | -0.529 [-0.666, -0.271] (2000/2000) | 0.0065 | 0.0063 | 0.0088 | 1.364 | 1.389 |
| `api_gpt_5_4` ce_map | 0.0760 | 0.925 | 0.365 | 0.557 | -0.000 | 0.0019 [-0.0002, 0.0044] | no | -0.417 [-0.623, -0.135] (2000/2000) | -0.340 [-0.525, -0.107] (2000/2000) | 0.0031 | 0.0032 | 0.0047 | 1.485 | 1.468 |
| `api_gpt_5_4_mini` ce_map | 0.0762 | 0.927 | 0.366 | 0.563 | +0.001 | 0.0021 [-0.0000, 0.0046] | no | -0.579 [-0.735, -0.322] (2000/2000) | -0.398 [-0.599, -0.202] (2000/2000) | 0.0039 | 0.0040 | 0.0047 | 1.189 | 1.170 |
| `snap_qwen3_8b` ce_map | 0.0759 | 0.924 | 0.365 | 0.559 | +0.000 | 0.0019 [0.0005, 0.0036] | no | -0.777 [-0.830, -0.605] (2000/2000) | -0.578 [-0.725, -0.475] (2000/2000) | 0.0026 | 0.0026 | 0.0031 | 1.226 | 1.226 |
| `api_gpt_4_1_cot` ce_map | 0.0732 | 0.903 | 0.353 | 0.525 | +0.010 | -0.0009 [-0.0054, 0.0038] | no | -0.341 [-0.555, -0.066] (2000/2000) | 0.084 [-0.162, 0.313] (2000/2000) | 0.0070 | 0.0071 | 0.0092 | 1.315 | 1.308 |
| `api_gpt_5_4_cot` ce_map | 0.0745 | 0.912 | 0.358 | 0.545 | +0.006 | 0.0005 [-0.0023, 0.0035] | no | -0.175 [-0.430, 0.083] (2000/2000) | -0.078 [-0.252, 0.104] (2000/2000) | 0.0041 | 0.0040 | 0.0057 | 1.413 | 1.442 |

### 1c. pearson_map (OLS line plus discretized Gaussian, fit on the other 24 tasks)

| Method | RPS | CE | TVD | MAE | bias (judge - human) | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |
|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|
| CONST (LOTO, 24-task fit) | 0.0740 | 0.904 | 0.361 | 0.554 | -0.018 | reference | - | - | - | - | - | - | - | - |
| `api_gpt_4_1` pearson_map | 0.0872 | 1.083 | 0.439 | 0.656 | -0.158 | 0.0132 [0.0027, 0.0251] | no | -0.616 [-0.776, -0.276] (2000/2000) | -0.395 [-0.601, -0.211] (2000/2000) | 0.0193 | 0.0194 | 0.0224 | 1.159 | 1.158 |
| `api_gpt_4_1_mini` pearson_map | 0.0855 | 1.072 | 0.434 | 0.641 | -0.142 | 0.0115 [0.0029, 0.0200] | no | -0.453 [-0.676, -0.143] (2000/2000) | -0.485 [-0.629, -0.201] (2000/2000) | 0.0173 | 0.0173 | 0.0171 | 0.989 | 0.990 |
| `api_gpt_5_4` pearson_map | 0.0841 | 1.061 | 0.432 | 0.634 | -0.161 | 0.0100 [-0.0002, 0.0204] | no | -0.265 [-0.496, 0.007] (2000/2000) | -0.218 [-0.417, -0.003] (2000/2000) | 0.0188 | 0.0189 | 0.0206 | 1.097 | 1.095 |
| `api_gpt_5_4_mini` pearson_map | 0.0849 | 1.069 | 0.436 | 0.640 | -0.162 | 0.0108 [-0.0002, 0.0221] | no | -0.368 [-0.575, -0.112] (2000/2000) | -0.200 [-0.387, 0.008] (2000/2000) | 0.0208 | 0.0209 | 0.0223 | 1.069 | 1.065 |
| `snap_qwen3_8b` pearson_map | 0.0837 | 1.055 | 0.432 | 0.637 | -0.165 | 0.0097 [-0.0008, 0.0193] | no | -0.762 [-0.827, -0.571] (2000/2000) | -0.649 [-0.766, -0.542] (2000/2000) | 0.0185 | 0.0185 | 0.0201 | 1.089 | 1.090 |
| `api_gpt_4_1_cot` pearson_map | 0.0812 | 1.042 | 0.419 | 0.599 | -0.148 | 0.0072 [-0.0035, 0.0166] | no | -0.348 [-0.543, -0.103] (2000/2000) | 0.079 [-0.158, 0.302] (2000/2000) | 0.0183 | 0.0183 | 0.0200 | 1.098 | 1.096 |
| `api_gpt_5_4_cot` pearson_map | 0.0822 | 1.041 | 0.426 | 0.620 | -0.158 | 0.0082 [-0.0022, 0.0182] | no | -0.206 [-0.434, 0.051] (2000/2000) | -0.073 [-0.236, 0.099] (2000/2000) | 0.0183 | 0.0183 | 0.0204 | 1.116 | 1.116 |

## Table 2. Panel A, sealed 10/5/10 split, 10 test tasks, forecasts mapped on the 10 train tasks only (N=316 live ratings)

| Method | RPS | CE | TVD | MAE | bias | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |
|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|
| CONST (train ratings only) | 0.0558 | 0.734 | 0.385 | 0.577 | -0.331 | reference | - | - | - | - | - | - | - | - |
| `api_gpt_4_1` raw | 0.1410 | 4.923 | 0.427 | 0.736 | -0.282 | 0.0852 [0.0177, 0.1842] | no | -0.250 [-0.449, 0.062] (1990/2000) | -0.186 [-0.353, 0.038] (1990/2000) | 0.1675 | 0.1675 | 0.1665 | 0.994 | 0.994 |
| `api_gpt_4_1` ce_map | 0.0529 | 0.736 | 0.362 | 0.529 | -0.290 | -0.0029 [-0.0091, 0.0017] | no | 0.250 [-0.062, 0.449] (1990/2000) | 0.194 [-0.061, 0.363] (1990/2000) | 0.0053 | 0.0053 | 0.0108 | 2.031 | 2.031 |
| `api_gpt_4_1_mini` raw | 0.1734 | 6.476 | 0.696 | 0.952 | -0.662 | 0.1176 [0.0614, 0.1696] | no | -0.350 [-0.604, -0.053] (1990/2000) | -0.143 [-0.391, 0.025] (1990/2000) | 0.1126 | 0.1126 | 0.1082 | 0.961 | 0.961 |
| `api_gpt_4_1_mini` ce_map | 0.0535 | 0.741 | 0.367 | 0.542 | -0.294 | -0.0023 [-0.0068, 0.0026] | no | 0.350 [0.053, 0.604] (1990/2000) | 0.136 [-0.039, 0.395] (1990/2000) | 0.0070 | 0.0070 | 0.0094 | 1.344 | 1.344 |
| `api_gpt_5_4` raw | 0.4149 | 25.897 | 0.944 | 2.183 | -2.117 | 0.3590 [0.2422, 0.4686] | no | -0.265 [-0.531, 0.031] (1990/2000) | -0.023 [-0.335, 0.209] (1990/2000) | 0.2273 | 0.2273 | 0.2264 | 0.996 | 0.996 |
| `api_gpt_5_4` ce_map | 0.0561 | 0.756 | 0.373 | 0.554 | -0.305 | 0.0002 [-0.0072, 0.0081] | no | 0.265 [-0.031, 0.531] (1990/2000) | 0.010 [-0.216, 0.341] (1990/2000) | 0.0125 | 0.0125 | 0.0153 | 1.220 | 1.220 |
| `api_gpt_5_4_mini` raw | 0.3674 | 15.158 | 0.905 | 2.219 | -2.158 | 0.3116 [0.2103, 0.4189] | no | -0.255 [-0.463, 0.010] (1990/2000) | -0.001 [-0.309, 0.235] (1990/2000) | 0.2121 | 0.2121 | 0.2086 | 0.983 | 0.983 |
| `api_gpt_5_4_mini` ce_map | 0.0531 | 0.736 | 0.362 | 0.530 | -0.275 | -0.0027 [-0.0066, 0.0006] | no | 0.255 [-0.010, 0.463] (1990/2000) | -0.006 [-0.232, 0.310] (1990/2000) | 0.0063 | 0.0063 | 0.0072 | 1.141 | 1.141 |
| `snap_qwen3_8b` raw | 0.3116 | 5.793 | 0.915 | 1.842 | -1.759 | 0.2558 [0.1815, 0.3232] | no | -0.026 [-0.519, 0.451] (1990/2000) | 0.049 [-0.363, 0.260] (1990/2000) | 0.1456 | 0.1456 | 0.1417 | 0.973 | 0.973 |
| `snap_qwen3_8b` ce_map | 0.0532 | 0.728 | 0.357 | 0.516 | -0.254 | -0.0027 [-0.0090, 0.0037] | no | 0.026 [-0.451, 0.519] (1990/2000) | -0.064 [-0.269, 0.363] (1990/2000) | 0.0117 | 0.0117 | 0.0127 | 1.090 | 1.090 |
| `api_gpt_4_1_cot` raw | 0.0885 | 7.678 | 0.308 | 0.444 | -0.065 | 0.0327 [0.0034, 0.0596] | no | 0.007 [-0.162, 0.247] (1990/2000) | -0.002 [-0.131, 0.263] (1990/2000) | 0.0541 | 0.0541 | 0.0563 | 1.041 | 1.041 |
| `api_gpt_4_1_cot` ce_map | 0.0548 | 0.757 | 0.378 | 0.550 | -0.297 | -0.0010 [-0.0019, 0.0001] | no | -0.007 [-0.247, 0.162] (1990/2000) | 0.003 [-0.262, 0.131] (1990/2000) | 0.0043 | 0.0043 | 0.0020 | 0.455 | 0.455 |
| `api_gpt_5_4_cot` raw | 0.3589 | 25.873 | 0.945 | 1.831 | -1.706 | 0.3030 [0.2057, 0.3900] | no | -0.377 [-0.569, -0.153] (1990/2000) | -0.137 [-0.481, 0.041] (1990/2000) | 0.1845 | 0.1845 | 0.1843 | 0.999 | 0.999 |
| `api_gpt_5_4_cot` ce_map | 0.0550 | 0.756 | 0.374 | 0.539 | -0.274 | -0.0009 [-0.0042, 0.0026] | no | -0.377 [-0.569, -0.153] (1990/2000) | -0.142 [-0.476, 0.032] (1990/2000) | 0.0045 | 0.0045 | 0.0068 | 1.503 | 1.503 |

## Table 3. 69C Formulations 3 and 4 on the sealed split, 10 test tasks (RPS difference, selection by proper score versus Pearson)

Each cell is mean [95% CI] of the paired task-level RPS difference on the 10 test tasks (negative favors the first arm). Wins use the PREREG rule (mean < 0 and CI hi < 0).

| Judge | rps_3 picks | rps_4 picks | pearson_3 picks | pearson_4 picks | rps_3 - rps_4 | rps_3 - pearson_3 | win | rps_4 - pearson_4 | win |
|---|---|---|---|---|---|---|:---:|---|:---:|
| `api_gpt_4_1` | const | ce_map | native | ce_map | 0.0029 [-0.0017, 0.0091] | -0.0852 [-0.1826, -0.0183] | yes | 0.0000 [0.0000, 0.0000] | no |
| `api_gpt_4_1_mini` | const | ce_map | native | ce_map | 0.0023 [-0.0026, 0.0068] | -0.1176 [-0.1692, -0.0608] | yes | 0.0000 [0.0000, 0.0000] | no |
| `api_gpt_5_4` | const | ce_map | native | pearson_map | -0.0002 [-0.0081, 0.0072] | -0.3590 [-0.4594, -0.2465] | yes | -0.0141 [-0.0208, -0.0052] | yes |
| `api_gpt_5_4_mini` | const | ce_map | native | ce_map | 0.0027 [-0.0006, 0.0066] | -0.3116 [-0.4147, -0.2116] | yes | 0.0000 [0.0000, 0.0000] | no |
| `snap_qwen3_8b` | const | ce_map | native | ce_map | 0.0027 [-0.0037, 0.0090] | -0.2558 [-0.3205, -0.1820] | yes | 0.0000 [0.0000, 0.0000] | no |

Same table for the two reasoning-first judges (71B scorer; evaluated by the committed 69C code):

| Judge | rps_3 picks | rps_4 picks | pearson_3 picks | pearson_4 picks | rps_3 - rps_4 | rps_3 - pearson_3 | win | rps_4 - pearson_4 | win |
|---|---|---|---|---|---|---|:---:|---|:---:|
| `api_gpt_4_1_cot` | const | ce_map | native | ce_map | 0.0010 [-0.0001, 0.0019] | -0.0327 [-0.0597, -0.0040] | yes | 0.0000 [0.0000, 0.0000] | no |
| `api_gpt_5_4_cot` | ce_map | ce_map | ce_map | native | 0.0000 [0.0000, 0.0000] | 0.0000 [0.0000, 0.0000] | no | -0.3039 [-0.3918, -0.2104] | yes |

## Table 4. 71A cross-judge selectors and ensembles, 5 measured judges (sealed 10 test tasks)

The dRPS CI is the committed evaluator's own paired task bootstrap (eval_71a.py, B=2000, per-method seed). MAE, bias and correlations come from the reconstructed forecast matrix.

| Method | selected / pool | RPS | CE | TVD | MAE | bias | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |
|---|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|
| `const` | train ratings only | 0.0558 | 0.734 | 0.385 | 0.577 | -0.331 | reference | - | - | - | - | - | - | - | - |
| `ref_gpt41_cemap` | api_gpt_4_1:ce_map | 0.0529 | 0.736 | 0.362 | 0.529 | -0.290 | -0.0029 [-0.0089, 0.0018] | no | 0.250 [-0.062, 0.449] (1990/2000) | 0.194 [-0.061, 0.363] (1990/2000) | 0.0052 | 0.0052 | 0.0107 | 2.045 | 2.045 |
| `xjudge_native_val_rps` | api_gpt_4_1:native | 0.1410 | 4.923 | 0.427 | 0.736 | -0.282 | 0.0852 [0.0183, 0.1826] | no | -0.250 [-0.449, 0.062] (1990/2000) | -0.186 [-0.353, 0.038] (1990/2000) | 0.1650 | 0.1650 | 0.1644 | 0.996 | 0.996 |
| `xjudge_native_val_ce` | snap_qwen3_8b:native | 0.3116 | 5.793 | 0.915 | 1.842 | -1.759 | 0.2558 [0.1823, 0.3234] | no | -0.026 [-0.519, 0.451] (1990/2000) | 0.049 [-0.363, 0.260] (1990/2000) | 0.1456 | 0.1456 | 0.1411 | 0.970 | 0.970 |
| `xjudge_native_val_pearson` | api_gpt_5_4_mini:native | 0.3674 | 15.158 | 0.905 | 2.219 | -2.158 | 0.3116 [0.2112, 0.4133] | no | -0.255 [-0.463, 0.010] (1990/2000) | -0.001 [-0.309, 0.235] (1990/2000) | 0.2056 | 0.2056 | 0.2021 | 0.983 | 0.983 |
| `xjudge_cemap_val_rps` | api_gpt_5_4_mini:ce_map | 0.0531 | 0.736 | 0.362 | 0.530 | -0.275 | -0.0027 [-0.0066, 0.0006] | no | 0.255 [-0.010, 0.463] (1990/2000) | -0.006 [-0.232, 0.310] (1990/2000) | 0.0053 | 0.0053 | 0.0072 | 1.362 | 1.362 |
| `xjudge_cemap_val_ce` | api_gpt_5_4_mini:ce_map | 0.0531 | 0.736 | 0.362 | 0.530 | -0.275 | -0.0027 [-0.0066, 0.0006] | no | 0.255 [-0.010, 0.463] (1990/2000) | -0.006 [-0.232, 0.310] (1990/2000) | 0.0056 | 0.0056 | 0.0072 | 1.303 | 1.303 |
| `xjudge_cemap_val_pearson` | snap_qwen3_8b:ce_map | 0.0532 | 0.728 | 0.357 | 0.516 | -0.254 | -0.0027 [-0.0087, 0.0036] | no | 0.026 [-0.451, 0.519] (1990/2000) | -0.064 [-0.269, 0.363] (1990/2000) | 0.0116 | 0.0116 | 0.0123 | 1.068 | 1.068 |
| `ens_uniform_raw` | weights 0.20, 0.20, 0.20, 0.20, 0.20 | 0.2066 | 2.669 | 0.749 | 1.519 | -1.395 | 0.1507 [0.0793, 0.2275] | no | -0.329 [-0.554, 0.005] (1990/2000) | -0.097 [-0.373, 0.158] (1990/2000) | 0.1506 | 0.1506 | 0.1482 | 0.984 | 0.984 |
| `ens_uniform_cemap` | weights 0.20, 0.20, 0.20, 0.20, 0.20 | 0.0530 | 0.736 | 0.364 | 0.532 | -0.284 | -0.0028 [-0.0073, 0.0013] | no | 0.291 [-0.064, 0.548] (1990/2000) | 0.081 [-0.181, 0.394] (1990/2000) | 0.0067 | 0.0067 | 0.0086 | 1.276 | 1.276 |
| `ens_val_rps_simplex_cemap` | weights 0.00, 0.00, 0.00, 0.56, 0.44 | 0.0527 | 0.730 | 0.360 | 0.522 | -0.266 | -0.0031 [-0.0073, 0.0009] | no | 0.117 [-0.358, 0.507] (1990/2000) | -0.051 [-0.309, 0.346] (1990/2000) | 0.0054 | 0.0054 | 0.0082 | 1.537 | 1.537 |
| `ens_logit_avg_cemap` | log-opinion pool of ce_map forecasts | 0.0527 | 0.733 | 0.362 | 0.529 | -0.280 | -0.0031 [-0.0077, 0.0009] | no | 0.285 [-0.066, 0.538] (1990/2000) | 0.085 [-0.174, 0.398] (1990/2000) | 0.0068 | 0.0068 | 0.0085 | 1.248 | 1.248 |

## Table 5. 71A+71B cross-judge selectors and ensembles, 7 measured judges (sealed 10 test tasks)

The dRPS CI is the committed evaluator's own paired task bootstrap (eval_71a.py, B=2000, per-method seed). MAE, bias and correlations come from the reconstructed forecast matrix.

| Method | selected / pool | RPS | CE | TVD | MAE | bias | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |
|---|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|
| `const` | train ratings only | 0.0558 | 0.734 | 0.385 | 0.577 | -0.331 | reference | - | - | - | - | - | - | - | - |
| `ref_gpt41_cemap` | api_gpt_4_1:ce_map | 0.0529 | 0.736 | 0.362 | 0.529 | -0.290 | -0.0029 [-0.0089, 0.0018] | no | 0.250 [-0.062, 0.449] (1990/2000) | 0.194 [-0.061, 0.363] (1990/2000) | 0.0052 | 0.0052 | 0.0107 | 2.045 | 2.045 |
| `xjudge_native_val_rps` | api_gpt_4_1:native | 0.1410 | 4.923 | 0.427 | 0.736 | -0.282 | 0.0852 [0.0183, 0.1826] | no | -0.250 [-0.449, 0.062] (1990/2000) | -0.186 [-0.353, 0.038] (1990/2000) | 0.0529 | 0.0529 | 0.1644 | 3.107 | 3.107 |
| `xjudge_native_val_ce` | snap_qwen3_8b:native | 0.3116 | 5.793 | 0.915 | 1.842 | -1.759 | 0.2558 [0.1823, 0.3234] | no | -0.026 [-0.519, 0.451] (1990/2000) | 0.049 [-0.363, 0.260] (1990/2000) | 0.1456 | 0.1456 | 0.1411 | 0.970 | 0.970 |
| `xjudge_native_val_pearson` | api_gpt_5_4_mini:native | 0.3674 | 15.158 | 0.905 | 2.219 | -2.158 | 0.3116 [0.2112, 0.4133] | no | -0.255 [-0.463, 0.010] (1990/2000) | -0.001 [-0.309, 0.235] (1990/2000) | 0.0542 | 0.0542 | 0.2021 | 3.731 | 3.731 |
| `xjudge_cemap_val_rps` | api_gpt_5_4_cot:ce_map | 0.0550 | 0.756 | 0.374 | 0.539 | -0.274 | -0.0009 [-0.0044, 0.0027] | no | -0.377 [-0.569, -0.153] (1990/2000) | -0.142 [-0.476, 0.032] (1990/2000) | 0.0046 | 0.0046 | 0.0071 | 1.530 | 1.530 |
| `xjudge_cemap_val_ce` | api_gpt_5_4_cot:ce_map | 0.0550 | 0.756 | 0.374 | 0.539 | -0.274 | -0.0009 [-0.0041, 0.0026] | no | -0.377 [-0.569, -0.153] (1990/2000) | -0.142 [-0.476, 0.032] (1990/2000) | 0.0044 | 0.0044 | 0.0067 | 1.512 | 1.512 |
| `xjudge_cemap_val_pearson` | api_gpt_5_4_cot:ce_map | 0.0550 | 0.756 | 0.374 | 0.539 | -0.274 | -0.0009 [-0.0044, 0.0027] | no | -0.377 [-0.569, -0.153] (1990/2000) | -0.142 [-0.476, 0.032] (1990/2000) | 0.0045 | 0.0045 | 0.0071 | 1.556 | 1.556 |
| `ens_uniform_raw` | weights 0.14, 0.14, 0.14, 0.14, 0.14, 0.14, 0.14 | 0.1766 | 1.624 | 0.695 | 1.395 | -1.250 | 0.1208 [0.0655, 0.1752] | no | -0.359 [-0.548, -0.080] (1990/2000) | -0.119 [-0.391, 0.097] (1990/2000) | 0.1114 | 0.1114 | 0.1097 | 0.985 | 0.985 |
| `ens_uniform_cemap` | weights 0.14, 0.14, 0.14, 0.14, 0.14, 0.14, 0.14 | 0.0534 | 0.741 | 0.367 | 0.536 | -0.284 | -0.0025 [-0.0059, 0.0005] | no | 0.212 [-0.141, 0.480] (1990/2000) | 0.059 [-0.198, 0.337] (1990/2000) | 0.0052 | 0.0052 | 0.0064 | 1.233 | 1.233 |
| `ens_val_rps_simplex_cemap` | weights 0.00, 0.00, 0.00, 0.00, 1.00, 0.00, 0.00 | 0.0550 | 0.756 | 0.374 | 0.539 | -0.274 | -0.0009 [-0.0041, 0.0024] | no | -0.377 [-0.569, -0.153] (1990/2000) | -0.142 [-0.476, 0.032] (1990/2000) | 0.0045 | 0.0045 | 0.0066 | 1.461 | 1.461 |
| `ens_logit_avg_cemap` | log-opinion pool of ce_map forecasts | 0.0531 | 0.738 | 0.365 | 0.532 | -0.280 | -0.0028 [-0.0063, 0.0003] | no | 0.222 [-0.133, 0.498] (1990/2000) | 0.067 [-0.188, 0.340] (1990/2000) | 0.0053 | 0.0053 | 0.0066 | 1.247 | 1.247 |

## Table 6. Panel B, bridged frontier forecasts and judge-free baselines, 25-task LOTO, 100/100 files, 25/25 tasks (N=316 live ratings)

### 6a. raw

| Method | RPS | CE | TVD | MAE | bias (judge - human) | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |
|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|
| CONST (LOTO, 24-task fit) | 0.0740 | 0.904 | 0.361 | 0.554 | -0.018 | reference | - | - | - | - | - | - | - | - |
| `H2_astra` raw | 0.0893 | 0.971 | 0.437 | 0.243 | +0.078 | 0.0153 [-0.0125, 0.0396] | no | 0.674 [0.440, 0.815] (2000/2000) | 0.864 [0.711, 0.928] (2000/2000) | 0.0459 | 0.0460 | 0.0521 | 1.135 | 1.133 |
| `H2_opus` raw | 0.0878 | 0.965 | 0.436 | 0.262 | +0.138 | 0.0138 [-0.0165, 0.0418] | no | 0.547 [0.300, 0.728] (2000/2000) | 0.855 [0.620, 0.931] (2000/2000) | 0.0570 | 0.0572 | 0.0583 | 1.023 | 1.020 |
| `H3_astra_native_probs` raw | 0.0404 | 0.753 | 0.211 | 0.258 | +0.038 | -0.0337 [-0.0557, -0.0138] | yes | 0.650 [0.385, 0.814] (2000/2000) | 0.855 [0.694, 0.920] (2000/2000) | 0.0374 | 0.0375 | 0.0419 | 1.119 | 1.116 |
| `h4_codex_astra` raw | 0.0381 | 0.614 | 0.205 | 0.233 | +0.058 | -0.0359 [-0.0572, -0.0172] | yes | 0.701 [0.473, 0.828] (2000/2000) | 0.879 [0.762, 0.929] (2000/2000) | 0.0349 | 0.0350 | 0.0400 | 1.147 | 1.143 |
| `h4_agy_opus` raw | 0.0417 | 0.646 | 0.295 | 0.215 | +0.118 | -0.0323 [-0.0588, -0.0084] | yes | 0.615 [0.358, 0.790] (2000/2000) | 0.903 [0.733, 0.959] (2000/2000) | 0.0483 | 0.0484 | 0.0504 | 1.044 | 1.042 |
| `h4_agy_argon` raw | 0.0379 | 0.580 | 0.232 | 0.238 | +0.118 | -0.0362 [-0.0617, -0.0135] | yes | 0.589 [0.293, 0.784] (2000/2000) | 0.871 [0.641, 0.950] (2000/2000) | 0.0466 | 0.0467 | 0.0482 | 1.033 | 1.032 |
| `edit_similarity_seqmatcher` raw | 0.3676 | 2.077 | 0.818 | 4.392 | -4.392 | 0.2935 [0.2371, 0.3467] | no | 0.279 [-0.036, 0.536] (2000/2000) | 0.199 [0.030, 0.336] (2000/2000) | 0.1033 | 0.1035 | 0.1096 | 1.061 | 1.060 |
| `edit_similarity_levenshtein` raw | 0.3119 | 2.076 | 0.817 | 2.740 | -2.689 | 0.2378 [0.1829, 0.2892] | no | -0.193 [-0.434, 0.061] (2000/2000) | -0.108 [-0.282, 0.080] (2000/2000) | 0.1007 | 0.1008 | 0.1064 | 1.057 | 1.055 |
| `length_ratio_capped` raw | 0.1642 | 1.286 | 0.608 | 0.424 | +0.290 | 0.0902 [0.0578, 0.1207] | no | 0.390 [0.166, 0.566] (2000/2000) | 0.424 [0.297, 0.638] (2000/2000) | 0.0598 | 0.0599 | 0.0630 | 1.053 | 1.051 |
| `seeded_random_uniform` raw | 0.2686 | 1.920 | 0.761 | 2.029 | -1.908 | 0.1945 [0.1398, 0.2440] | no | -0.083 [-0.250, 0.081] (2000/2000) | 0.042 [-0.115, 0.194] (2000/2000) | 0.0994 | 0.0996 | 0.1042 | 1.048 | 1.047 |

### 6b. ce_map

| Method | RPS | CE | TVD | MAE | bias (judge - human) | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |
|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|
| CONST (LOTO, 24-task fit) | 0.0740 | 0.904 | 0.361 | 0.554 | -0.018 | reference | - | - | - | - | - | - | - | - |
| `H2_astra` ce_map | 0.0435 | 0.667 | 0.263 | 0.305 | +0.007 | -0.0305 [-0.0515, -0.0135] | yes | 0.112 [-0.303, 0.471] (2000/2000) | 0.881 [0.713, 0.948] (2000/2000) | 0.0334 | 0.0334 | 0.0380 | 1.140 | 1.138 |
| `H2_opus` ce_map | 0.0484 | 0.718 | 0.300 | 0.370 | -0.000 | -0.0256 [-0.0443, -0.0095] | yes | -0.030 [-0.386, 0.288] (2000/2000) | 0.840 [0.593, 0.916] (2000/2000) | 0.0345 | 0.0345 | 0.0348 | 1.010 | 1.009 |
| `H3_astra_native_probs` ce_map | 0.0439 | 0.669 | 0.265 | 0.311 | +0.008 | -0.0301 [-0.0511, -0.0125] | yes | 0.161 [-0.247, 0.489] (2000/2000) | 0.879 [0.707, 0.944] (2000/2000) | 0.0340 | 0.0340 | 0.0386 | 1.137 | 1.134 |
| `h4_codex_astra` ce_map | 0.0416 | 0.647 | 0.255 | 0.289 | +0.002 | -0.0324 [-0.0533, -0.0145] | yes | 0.164 [-0.259, 0.488] (2000/2000) | 0.897 [0.770, 0.949] (2000/2000) | 0.0339 | 0.0340 | 0.0389 | 1.146 | 1.145 |
| `h4_agy_opus` ce_map | 0.0427 | 0.665 | 0.278 | 0.326 | +0.003 | -0.0313 [-0.0529, -0.0126] | yes | 0.053 [-0.342, 0.411] (2000/2000) | 0.891 [0.726, 0.948] (2000/2000) | 0.0385 | 0.0386 | 0.0403 | 1.045 | 1.043 |
| `h4_agy_argon` ce_map | 0.0455 | 0.688 | 0.285 | 0.337 | +0.003 | -0.0285 [-0.0496, -0.0107] | yes | 0.034 [-0.397, 0.420] (2000/2000) | 0.877 [0.654, 0.948] (2000/2000) | 0.0370 | 0.0370 | 0.0389 | 1.052 | 1.051 |
| `edit_similarity_seqmatcher` ce_map | 0.0739 | 0.903 | 0.358 | 0.545 | +0.001 | -0.0002 [-0.0006, 0.0003] | no | -0.765 [-0.835, -0.589] (2000/2000) | -0.681 [-0.775, -0.578] (2000/2000) | 0.0010 | 0.0010 | 0.0009 | 0.905 | 0.911 |
| `edit_similarity_levenshtein` ce_map | 0.0740 | 0.904 | 0.358 | 0.546 | +0.000 | -0.0001 [-0.0008, 0.0007] | no | -0.531 [-0.709, -0.228] (2000/2000) | -0.478 [-0.572, -0.307] (2000/2000) | 0.0014 | 0.0014 | 0.0014 | 1.060 | 1.070 |
| `length_ratio_capped` ce_map | 0.0694 | 0.873 | 0.346 | 0.523 | +0.000 | -0.0046 [-0.0091, -0.0012] | yes | -0.381 [-0.647, -0.067] (2000/2000) | 0.320 [-0.220, 0.555] (2000/2000) | 0.0079 | 0.0079 | 0.0079 | 1.002 | 1.001 |
| `seeded_random_uniform` ce_map | 0.0744 | 0.908 | 0.360 | 0.549 | +0.002 | 0.0004 [-0.0002, 0.0010] | no | -0.816 [-0.864, -0.687] (2000/2000) | -0.706 [-0.789, -0.617] (2000/2000) | 0.0012 | 0.0012 | 0.0011 | 0.959 | 0.963 |

## Table 7. Panel B, sealed 10/5/10 split, 10 test tasks (N=316 live ratings)

| Method | RPS | CE | TVD | MAE | bias | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |
|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|
| `H2_astra` raw | 0.0862 | 0.822 | 0.448 | 0.158 | +0.083 | 0.0304 [0.0029, 0.0498] | no | 0.453 [-0.053, 0.713] (1928/2000) | 0.848 [-0.053, 0.970] (1928/2000) | 0.0498 | 0.0498 | 0.0469 | 0.942 | 0.942 |
| `H2_astra` ce_map | 0.0374 | 0.635 | 0.294 | 0.369 | -0.164 | -0.0184 [-0.0276, -0.0099] | yes | 0.453 [-0.053, 0.713] (1928/2000) | 0.848 [-0.053, 0.970] (1928/2000) | 0.0183 | 0.0183 | 0.0177 | 0.967 | 0.967 |
| `H2_opus` raw | 0.0806 | 0.733 | 0.429 | 0.108 | +0.083 | 0.0247 [-0.0064, 0.0440] | no | 0.564 [0.388, 0.620] (1785/2000) | 0.909 [0.421, 0.987] (1785/2000) | 0.0539 | 0.0539 | 0.0504 | 0.936 | 0.936 |
| `H2_opus` ce_map | 0.0377 | 0.646 | 0.302 | 0.390 | -0.193 | -0.0181 [-0.0276, -0.0098] | yes | 0.564 [0.388, 0.620] (1785/2000) | 0.907 [0.421, 0.987] (1785/2000) | 0.0181 | 0.0181 | 0.0178 | 0.987 | 0.987 |
| `H3_astra_native_probs` raw | 0.0306 | 0.765 | 0.201 | 0.221 | +0.008 | -0.0252 [-0.0475, -0.0039] | yes | 0.376 [0.127, 0.662] (1978/2000) | 0.755 [0.061, 0.961] (1978/2000) | 0.0445 | 0.0445 | 0.0436 | 0.979 | 0.979 |
| `H3_astra_native_probs` ce_map | 0.0406 | 0.662 | 0.309 | 0.393 | -0.184 | -0.0152 [-0.0272, -0.0029] | yes | 0.376 [0.127, 0.662] (1978/2000) | 0.754 [0.061, 0.961] (1978/2000) | 0.0228 | 0.0228 | 0.0243 | 1.067 | 1.067 |
| `h4_codex_astra` raw | 0.0241 | 0.400 | 0.164 | 0.158 | +0.083 | -0.0318 [-0.0507, -0.0161] | yes | 0.453 [-0.053, 0.713] (1928/2000) | 0.848 [-0.053, 0.970] (1928/2000) | 0.0351 | 0.0351 | 0.0346 | 0.987 | 0.987 |
| `h4_codex_astra` ce_map | 0.0364 | 0.623 | 0.284 | 0.355 | -0.144 | -0.0194 [-0.0286, -0.0103] | yes | 0.453 [-0.053, 0.713] (1928/2000) | 0.849 [-0.053, 0.971] (1928/2000) | 0.0190 | 0.0190 | 0.0183 | 0.967 | 0.967 |
| `h4_agy_opus` raw | 0.0339 | 0.539 | 0.325 | 0.133 | +0.083 | -0.0219 [-0.0505, -0.0058] | yes | 0.353 [-0.053, 0.557] (1933/2000) | 0.880 [-0.053, 0.986] (1933/2000) | 0.0476 | 0.0476 | 0.0448 | 0.941 | 0.941 |
| `h4_agy_opus` ce_map | 0.0375 | 0.639 | 0.297 | 0.366 | -0.164 | -0.0183 [-0.0277, -0.0096] | yes | 0.353 [-0.053, 0.557] (1933/2000) | 0.861 [-0.053, 0.986] (1933/2000) | 0.0190 | 0.0190 | 0.0181 | 0.953 | 0.953 |
| `h4_agy_argon` raw | 0.0220 | 0.382 | 0.202 | 0.133 | +0.133 | -0.0338 [-0.0551, -0.0205] | yes | 0.484 [0.368, 0.579] (1785/2000) | 0.909 [0.438, 0.987] (1785/2000) | 0.0358 | 0.0358 | 0.0346 | 0.968 | 0.968 |
| `h4_agy_argon` ce_map | 0.0357 | 0.620 | 0.284 | 0.355 | -0.135 | -0.0201 [-0.0292, -0.0110] | yes | 0.484 [0.368, 0.579] (1785/2000) | 0.910 [0.438, 0.987] (1785/2000) | 0.0184 | 0.0184 | 0.0182 | 0.989 | 0.989 |
| `edit_similarity_seqmatcher` raw | 0.3944 | 2.079 | 0.850 | 4.602 | -4.602 | 0.3386 [0.2739, 0.3857] | no | -0.029 [-0.441, 0.392] (1990/2000) | 0.037 [-0.248, 0.245] (1990/2000) | 0.1156 | 0.1156 | 0.1117 | 0.967 | 0.967 |
| `edit_similarity_seqmatcher` ce_map | 0.0547 | 0.756 | 0.377 | 0.549 | -0.298 | -0.0011 [-0.0021, -0.0000] | yes | -0.029 [-0.441, 0.392] (1990/2000) | 0.035 [-0.250, 0.246] (1990/2000) | 0.0025 | 0.0025 | 0.0020 | 0.817 | 0.817 |
| `edit_similarity_levenshtein` raw | 0.3434 | 2.079 | 0.850 | 3.078 | -3.028 | 0.2876 [0.2222, 0.3350] | no | -0.153 [-0.525, 0.257] (1990/2000) | -0.105 [-0.264, 0.297] (1990/2000) | 0.1168 | 0.1168 | 0.1128 | 0.966 | 0.966 |
| `edit_similarity_levenshtein` ce_map | 0.0528 | 0.738 | 0.364 | 0.529 | -0.271 | -0.0030 [-0.0059, -0.0001] | yes | 0.153 [-0.257, 0.525] (1990/2000) | 0.103 [-0.295, 0.266] (1990/2000) | 0.0062 | 0.0062 | 0.0058 | 0.929 | 0.929 |
| `length_ratio_capped` raw | 0.1688 | 1.150 | 0.621 | 0.212 | +0.185 | 0.1129 [0.0794, 0.1375] | no | 0.427 [0.275, 0.687] (1296/2000) | 0.713 [0.602, 0.804] (1296/2000) | 0.0619 | 0.0619 | 0.0582 | 0.940 | 0.940 |
| `length_ratio_capped` ce_map | 0.0517 | 0.742 | 0.369 | 0.529 | -0.283 | -0.0041 [-0.0060, -0.0020] | yes | 0.427 [0.275, 0.687] (1296/2000) | 0.718 [0.606, 0.809] (1296/2000) | 0.0038 | 0.0038 | 0.0040 | 1.052 | 1.052 |
| `seeded_random_uniform` raw | 0.2916 | 1.926 | 0.804 | 2.182 | -2.067 | 0.2357 [0.1718, 0.2872] | no | -0.104 [-0.417, 0.246] (1990/2000) | -0.085 [-0.390, 0.200] (1990/2000) | 0.1203 | 0.1203 | 0.1155 | 0.960 | 0.960 |
| `seeded_random_uniform` ce_map | 0.0548 | 0.756 | 0.378 | 0.551 | -0.303 | -0.0010 [-0.0023, 0.0003] | no | 0.104 [-0.246, 0.417] (1990/2000) | 0.082 [-0.195, 0.391] (1990/2000) | 0.0022 | 0.0022 | 0.0026 | 1.210 | 1.210 |

## Table 8. Same methods, RPS / CE / TVD at the three rating snapshots (LOTO ce_map, 25 tasks)

| Method | RPS N=250 | RPS N=251 | RPS N=316 | CE N=250 | CE N=251 | CE N=316 | TVD N=250 | TVD N=251 | TVD N=316 | CONST RPS N=250 | CONST RPS N=316 | dRPS vs CONST N=250 [CI] | N=316 [CI] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `api_gpt_4_1` ce_map | 0.0730 | 0.0730 | 0.0790 | 0.911 | 0.911 | 0.958 | 0.371 | 0.370 | 0.371 | 0.0698 | 0.0740 | 0.0031 [0.0001, 0.0072] | 0.0050 [0.0003, 0.0108] |
| `api_gpt_4_1_mini` ce_map | 0.0724 | 0.0724 | 0.0779 | 0.908 | 0.908 | 0.952 | 0.366 | 0.366 | 0.365 | 0.0698 | 0.0740 | 0.0026 [0.0001, 0.0065] | 0.0039 [0.0001, 0.0089] |
| `api_gpt_5_4` ce_map | 0.0713 | 0.0713 | 0.0760 | 0.890 | 0.890 | 0.925 | 0.366 | 0.366 | 0.365 | 0.0698 | 0.0740 | 0.0015 [0.0000, 0.0032] | 0.0019 [-0.0002, 0.0044] |
| `api_gpt_5_4_mini` ce_map | 0.0715 | 0.0715 | 0.0762 | 0.891 | 0.891 | 0.927 | 0.367 | 0.366 | 0.366 | 0.0698 | 0.0740 | 0.0017 [-0.0001, 0.0039] | 0.0021 [-0.0000, 0.0046] |
| `snap_qwen3_8b` ce_map | 0.0715 | 0.0715 | 0.0759 | 0.891 | 0.891 | 0.924 | 0.368 | 0.367 | 0.365 | 0.0698 | 0.0740 | 0.0017 [0.0005, 0.0031] | 0.0019 [0.0005, 0.0036] |
| `api_gpt_4_1_cot` ce_map | 0.0695 | 0.0695 | 0.0732 | 0.874 | 0.874 | 0.903 | 0.357 | 0.357 | 0.353 | 0.0698 | 0.0740 | -0.0003 [-0.0037, 0.0033] | -0.0009 [-0.0054, 0.0038] |
| `api_gpt_5_4_cot` ce_map | 0.0703 | 0.0703 | 0.0745 | 0.880 | 0.880 | 0.912 | 0.361 | 0.361 | 0.358 | 0.0698 | 0.0740 | 0.0005 [-0.0014, 0.0027] | 0.0005 [-0.0023, 0.0035] |
| `H2_astra` ce_map | 0.0433 | 0.0433 | 0.0435 | 0.656 | 0.656 | 0.667 | 0.277 | 0.277 | 0.263 | 0.0698 | 0.0740 | -0.0266 [-0.0447, -0.0113] | -0.0305 [-0.0515, -0.0135] |
| `H2_opus` ce_map | 0.0440 | 0.0441 | 0.0484 | 0.671 | 0.671 | 0.718 | 0.296 | 0.296 | 0.300 | 0.0698 | 0.0740 | -0.0258 [-0.0442, -0.0097] | -0.0256 [-0.0443, -0.0095] |
| `H3_astra_native_probs` ce_map | 0.0433 | 0.0433 | 0.0439 | 0.654 | 0.654 | 0.669 | 0.277 | 0.277 | 0.265 | 0.0698 | 0.0740 | -0.0265 [-0.0447, -0.0107] | -0.0301 [-0.0511, -0.0125] |
| `h4_codex_astra` ce_map | 0.0413 | 0.0413 | 0.0416 | 0.635 | 0.635 | 0.647 | 0.268 | 0.268 | 0.255 | 0.0698 | 0.0740 | -0.0285 [-0.0464, -0.0125] | -0.0324 [-0.0533, -0.0145] |
| `h4_agy_opus` ce_map | 0.0396 | 0.0396 | 0.0427 | 0.627 | 0.627 | 0.665 | 0.277 | 0.276 | 0.278 | 0.0698 | 0.0740 | -0.0302 [-0.0507, -0.0121] | -0.0313 [-0.0529, -0.0126] |
| `h4_agy_argon` ce_map | 0.0423 | 0.0423 | 0.0455 | 0.649 | 0.649 | 0.688 | 0.284 | 0.284 | 0.285 | 0.0698 | 0.0740 | -0.0276 [-0.0473, -0.0104] | -0.0285 [-0.0496, -0.0107] |
| `edit_similarity_seqmatcher` ce_map | 0.0697 | 0.0697 | 0.0739 | 0.871 | 0.871 | 0.903 | 0.360 | 0.359 | 0.358 | 0.0698 | 0.0740 | -0.0001 [-0.0006, 0.0004] | -0.0002 [-0.0006, 0.0003] |
| `edit_similarity_levenshtein` ce_map | 0.0697 | 0.0697 | 0.0740 | 0.871 | 0.871 | 0.904 | 0.360 | 0.359 | 0.358 | 0.0698 | 0.0740 | -0.0001 [-0.0007, 0.0006] | -0.0001 [-0.0008, 0.0007] |
| `length_ratio_capped` ce_map | 0.0652 | 0.0652 | 0.0694 | 0.838 | 0.838 | 0.873 | 0.345 | 0.344 | 0.346 | 0.0698 | 0.0740 | -0.0046 [-0.0091, -0.0012] | -0.0046 [-0.0091, -0.0012] |
| `seeded_random_uniform` ce_map | 0.0702 | 0.0702 | 0.0744 | 0.876 | 0.876 | 0.908 | 0.362 | 0.361 | 0.360 | 0.0698 | 0.0740 | 0.0004 [-0.0002, 0.0010] | 0.0004 [-0.0002, 0.0010] |

## Table 9. CI width of the dRPS-vs-CONST interval, N=250 versus N=251 versus N=316 live (PREREG rule: ratio <= 0.85 is materially tighter)

| Family | Method | tasks | width N=250 | width N=251 | width N=316 | ratio live/250 | class | ratio live/251 | class | in C3 set |
|---|---|---:|---:|---:|---:|---:|---|---:|---|:---:|
| loto25_ce_map | `api_gpt_4_1` | 25 | 0.0071 | 0.0071 | 0.0105 | 1.476 | wider | 1.479 | wider | yes |
| loto25_ce_map | `api_gpt_4_1_mini` | 25 | 0.0065 | 0.0063 | 0.0088 | 1.364 | wider | 1.389 | wider | yes |
| loto25_ce_map | `api_gpt_5_4` | 25 | 0.0031 | 0.0032 | 0.0047 | 1.485 | wider | 1.468 | wider | yes |
| loto25_ce_map | `api_gpt_5_4_mini` | 25 | 0.0039 | 0.0040 | 0.0047 | 1.189 | wider | 1.170 | wider | yes |
| loto25_ce_map | `snap_qwen3_8b` | 25 | 0.0026 | 0.0026 | 0.0031 | 1.226 | wider | 1.226 | wider | yes |
| loto25_ce_map | `api_gpt_4_1_cot` | 25 | 0.0070 | 0.0071 | 0.0092 | 1.315 | wider | 1.308 | wider | yes |
| loto25_ce_map | `api_gpt_5_4_cot` | 25 | 0.0041 | 0.0040 | 0.0057 | 1.413 | wider | 1.442 | wider | yes |
| loto25_ce_map | `H2_astra` | 25 | 0.0334 | 0.0334 | 0.0380 | 1.140 | wider | 1.138 | wider | yes |
| loto25_ce_map | `H2_opus` | 25 | 0.0345 | 0.0345 | 0.0348 | 1.010 | unchanged (task-limited) | 1.009 | unchanged (task-limited) | yes |
| loto25_ce_map | `H3_astra_native_probs` | 25 | 0.0340 | 0.0340 | 0.0386 | 1.137 | wider | 1.134 | wider | yes |
| loto25_ce_map | `h4_codex_astra` | 25 | 0.0339 | 0.0340 | 0.0389 | 1.146 | wider | 1.145 | wider | yes |
| loto25_ce_map | `h4_agy_opus` | 25 | 0.0385 | 0.0386 | 0.0403 | 1.045 | unchanged (task-limited) | 1.043 | unchanged (task-limited) | yes |
| loto25_ce_map | `h4_agy_argon` | 25 | 0.0370 | 0.0370 | 0.0389 | 1.052 | wider | 1.051 | wider | yes |
| loto25_ce_map | `edit_similarity_seqmatcher` | 25 | 0.0010 | 0.0010 | 0.0009 | 0.905 | modestly tighter | 0.911 | modestly tighter | no |
| loto25_ce_map | `edit_similarity_levenshtein` | 25 | 0.0014 | 0.0014 | 0.0014 | 1.060 | wider | 1.070 | wider | no |
| loto25_ce_map | `length_ratio_capped` | 25 | 0.0079 | 0.0079 | 0.0079 | 1.002 | unchanged (task-limited) | 1.001 | unchanged (task-limited) | no |
| loto25_ce_map | `seeded_random_uniform` | 25 | 0.0012 | 0.0012 | 0.0011 | 0.959 | unchanged (task-limited) | 0.963 | unchanged (task-limited) | no |
| sealed10_single_ce_map | `api_gpt_4_1` | 10 | 0.0053 | 0.0053 | 0.0108 | 2.031 | wider | 2.031 | wider | no |
| sealed10_single_ce_map | `api_gpt_4_1_mini` | 10 | 0.0070 | 0.0070 | 0.0094 | 1.344 | wider | 1.344 | wider | no |
| sealed10_single_ce_map | `api_gpt_5_4` | 10 | 0.0125 | 0.0125 | 0.0153 | 1.220 | wider | 1.220 | wider | no |
| sealed10_single_ce_map | `api_gpt_5_4_mini` | 10 | 0.0063 | 0.0063 | 0.0072 | 1.141 | wider | 1.141 | wider | no |
| sealed10_single_ce_map | `snap_qwen3_8b` | 10 | 0.0117 | 0.0117 | 0.0127 | 1.090 | wider | 1.090 | wider | no |
| sealed10_single_ce_map | `api_gpt_4_1_cot` | 10 | 0.0043 | 0.0043 | 0.0020 | 0.455 | materially tighter | 0.455 | materially tighter | no |
| sealed10_single_ce_map | `api_gpt_5_4_cot` | 10 | 0.0045 | 0.0045 | 0.0068 | 1.503 | wider | 1.503 | wider | no |
| sealed10_single_ce_map | `H2_astra` | 10 | 0.0183 | 0.0183 | 0.0177 | 0.967 | unchanged (task-limited) | 0.967 | unchanged (task-limited) | no |
| sealed10_single_ce_map | `H2_opus` | 10 | 0.0181 | 0.0181 | 0.0178 | 0.987 | unchanged (task-limited) | 0.987 | unchanged (task-limited) | no |
| sealed10_single_ce_map | `H3_astra_native_probs` | 10 | 0.0228 | 0.0228 | 0.0243 | 1.067 | wider | 1.067 | wider | no |
| sealed10_single_ce_map | `h4_codex_astra` | 10 | 0.0190 | 0.0190 | 0.0183 | 0.967 | unchanged (task-limited) | 0.967 | unchanged (task-limited) | no |
| sealed10_single_ce_map | `h4_agy_opus` | 10 | 0.0190 | 0.0190 | 0.0181 | 0.953 | unchanged (task-limited) | 0.953 | unchanged (task-limited) | no |
| sealed10_single_ce_map | `h4_agy_argon` | 10 | 0.0184 | 0.0184 | 0.0182 | 0.989 | unchanged (task-limited) | 0.989 | unchanged (task-limited) | no |
| sealed10_single_ce_map | `edit_similarity_seqmatcher` | 10 | 0.0025 | 0.0025 | 0.0020 | 0.817 | materially tighter | 0.817 | materially tighter | no |
| sealed10_single_ce_map | `edit_similarity_levenshtein` | 10 | 0.0062 | 0.0062 | 0.0058 | 0.929 | modestly tighter | 0.929 | modestly tighter | no |
| sealed10_single_ce_map | `length_ratio_capped` | 10 | 0.0038 | 0.0038 | 0.0040 | 1.052 | wider | 1.052 | wider | no |
| sealed10_single_ce_map | `seeded_random_uniform` | 10 | 0.0022 | 0.0022 | 0.0026 | 1.210 | wider | 1.210 | wider | no |
| sealed10_71a_5judge | `ref_gpt41_cemap` | 10 | 0.0052 | 0.0052 | 0.0107 | 2.045 | wider | 2.045 | wider | yes |
| sealed10_71a_5judge | `xjudge_native_val_rps` | 10 | 0.1650 | 0.1650 | 0.1644 | 0.996 | unchanged (task-limited) | 0.996 | unchanged (task-limited) | no |
| sealed10_71a_5judge | `xjudge_native_val_ce` | 10 | 0.1456 | 0.1456 | 0.1411 | 0.970 | unchanged (task-limited) | 0.970 | unchanged (task-limited) | no |
| sealed10_71a_5judge | `xjudge_native_val_pearson` | 10 | 0.2056 | 0.2056 | 0.2021 | 0.983 | unchanged (task-limited) | 0.983 | unchanged (task-limited) | no |
| sealed10_71a_5judge | `xjudge_cemap_val_rps` | 10 | 0.0053 | 0.0053 | 0.0072 | 1.362 | wider | 1.362 | wider | yes |
| sealed10_71a_5judge | `xjudge_cemap_val_ce` | 10 | 0.0056 | 0.0056 | 0.0072 | 1.303 | wider | 1.303 | wider | yes |
| sealed10_71a_5judge | `xjudge_cemap_val_pearson` | 10 | 0.0116 | 0.0116 | 0.0123 | 1.068 | wider | 1.068 | wider | yes |
| sealed10_71a_5judge | `ens_uniform_raw` | 10 | 0.1506 | 0.1506 | 0.1482 | 0.984 | unchanged (task-limited) | 0.984 | unchanged (task-limited) | yes |
| sealed10_71a_5judge | `ens_uniform_cemap` | 10 | 0.0067 | 0.0067 | 0.0086 | 1.276 | wider | 1.276 | wider | yes |
| sealed10_71a_5judge | `ens_val_rps_simplex_cemap` | 10 | 0.0054 | 0.0054 | 0.0082 | 1.537 | wider | 1.537 | wider | yes |
| sealed10_71a_5judge | `ens_logit_avg_cemap` | 10 | 0.0068 | 0.0068 | 0.0085 | 1.248 | wider | 1.248 | wider | yes |
| sealed10_71a_7judge | `ref_gpt41_cemap` | 10 | 0.0052 | 0.0052 | 0.0107 | 2.045 | wider | 2.045 | wider | no |
| sealed10_71a_7judge | `xjudge_native_val_rps` | 10 | 0.0529 | 0.0529 | 0.1644 | 3.107 | wider | 3.107 | wider | no |
| sealed10_71a_7judge | `xjudge_native_val_ce` | 10 | 0.1456 | 0.1456 | 0.1411 | 0.970 | unchanged (task-limited) | 0.970 | unchanged (task-limited) | no |
| sealed10_71a_7judge | `xjudge_native_val_pearson` | 10 | 0.0542 | 0.0542 | 0.2021 | 3.731 | wider | 3.731 | wider | no |
| sealed10_71a_7judge | `xjudge_cemap_val_rps` | 10 | 0.0046 | 0.0046 | 0.0071 | 1.530 | wider | 1.530 | wider | no |
| sealed10_71a_7judge | `xjudge_cemap_val_ce` | 10 | 0.0044 | 0.0044 | 0.0067 | 1.512 | wider | 1.512 | wider | no |
| sealed10_71a_7judge | `xjudge_cemap_val_pearson` | 10 | 0.0045 | 0.0045 | 0.0071 | 1.556 | wider | 1.556 | wider | no |
| sealed10_71a_7judge | `ens_uniform_raw` | 10 | 0.1114 | 0.1114 | 0.1097 | 0.985 | unchanged (task-limited) | 0.985 | unchanged (task-limited) | no |
| sealed10_71a_7judge | `ens_uniform_cemap` | 10 | 0.0052 | 0.0052 | 0.0064 | 1.233 | wider | 1.233 | wider | no |
| sealed10_71a_7judge | `ens_val_rps_simplex_cemap` | 10 | 0.0045 | 0.0045 | 0.0066 | 1.461 | wider | 1.461 | wider | no |
| sealed10_71a_7judge | `ens_logit_avg_cemap` | 10 | 0.0053 | 0.0053 | 0.0066 | 1.247 | wider | 1.247 | wider | no |

Median width ratios (live/250 and live/251): all_C3_set: n=21, 1.248, 1.248; loto25_ce_map_only: n=13, 1.189, 1.170; sealed10_71a5_only: n=8, 1.290, 1.290

## Table 10. train / validation / test split correlations (the 0.6 / 0.8 / 0.8 check); raw judge score versus mean human rating, task bootstrap CIs

Each cell is rho [95% CI] (finite draws of 2000). Delta = max - min of the three split rho. Tasks: train 10, validation 5, test 10; pooled 25.

### Spearman

| Judge | N | train (10 tasks) | validation (5 tasks) | test (10 tasks) | Delta split | pooled 25 tasks | test CI width | test width_ratio live/250 |
|---|---|---|---|---|---:|---|---:|---:|
| `api_gpt_4_1` | 250 | -0.151 [-0.573, 0.386] (2000/2000) | 0.590 [-0.050, 0.929] (2000/2000) | -0.177 [-0.425, 0.229] (1947/2000) | 0.767 | 0.013 [-0.280, 0.339] (2000/2000) | 0.654 | - |
| `api_gpt_4_1` | 251 | -0.151 [-0.573, 0.386] (2000/2000) | 0.590 [-0.050, 0.929] (2000/2000) | -0.177 [-0.425, 0.229] (1947/2000) | 0.767 | 0.013 [-0.280, 0.339] (2000/2000) | 0.654 | - |
| `api_gpt_4_1` | 316 | -0.232 [-0.671, 0.336] (2000/2000) | 0.643 [0.055, 0.958] (2000/2000) | -0.250 [-0.449, 0.062] (1990/2000) | 0.893 | -0.020 [-0.321, 0.315] (2000/2000) | 0.511 | 0.781 |
| `api_gpt_4_1_mini` | 250 | -0.161 [-0.598, 0.357] (2000/2000) | 0.429 [-0.263, 0.802] (2000/2000) | -0.276 [-0.599, 0.100] (1947/2000) | 0.704 | -0.030 [-0.341, 0.309] (2000/2000) | 0.699 | - |
| `api_gpt_4_1_mini` | 251 | -0.161 [-0.598, 0.357] (2000/2000) | 0.429 [-0.263, 0.802] (2000/2000) | -0.276 [-0.599, 0.100] (1947/2000) | 0.704 | -0.030 [-0.341, 0.309] (2000/2000) | 0.699 | - |
| `api_gpt_4_1_mini` | 316 | -0.126 [-0.604, 0.410] (2000/2000) | 0.553 [-0.108, 0.895] (2000/2000) | -0.350 [-0.604, -0.053] (1990/2000) | 0.903 | -0.016 [-0.342, 0.330] (2000/2000) | 0.550 | 0.787 |
| `api_gpt_5_4` | 250 | -0.225 [-0.609, 0.185] (2000/2000) | 0.727 [0.165, 0.942] (2000/2000) | -0.208 [-0.498, 0.105] (1947/2000) | 0.952 | 0.035 [-0.286, 0.359] (2000/2000) | 0.603 | - |
| `api_gpt_5_4` | 251 | -0.225 [-0.609, 0.185] (2000/2000) | 0.727 [0.165, 0.942] (2000/2000) | -0.208 [-0.498, 0.105] (1947/2000) | 0.952 | 0.035 [-0.286, 0.359] (2000/2000) | 0.603 | - |
| `api_gpt_5_4` | 316 | -0.169 [-0.556, 0.201] (2000/2000) | 0.791 [0.300, 0.975] (2000/2000) | -0.265 [-0.531, 0.031] (1990/2000) | 1.055 | 0.064 [-0.237, 0.374] (2000/2000) | 0.563 | 0.933 |
| `api_gpt_5_4_mini` | 250 | -0.205 [-0.596, 0.250] (2000/2000) | 0.631 [0.095, 0.830] (2000/2000) | -0.217 [-0.432, 0.035] (1947/2000) | 0.848 | -0.033 [-0.331, 0.275] (2000/2000) | 0.467 | - |
| `api_gpt_5_4_mini` | 251 | -0.205 [-0.596, 0.250] (2000/2000) | 0.631 [0.095, 0.830] (2000/2000) | -0.217 [-0.432, 0.035] (1947/2000) | 0.848 | -0.033 [-0.331, 0.275] (2000/2000) | 0.467 | - |
| `api_gpt_5_4_mini` | 316 | -0.215 [-0.600, 0.192] (2000/2000) | 0.629 [-0.053, 0.846] (2000/2000) | -0.255 [-0.463, 0.010] (1990/2000) | 0.884 | -0.051 [-0.357, 0.262] (2000/2000) | 0.472 | 1.011 |
| `snap_qwen3_8b` | 250 | -0.108 [-0.587, 0.391] (2000/2000) | 0.525 [0.025, 0.849] (2000/2000) | -0.019 [-0.516, 0.462] (1947/2000) | 0.633 | 0.000 [-0.309, 0.298] (2000/2000) | 0.978 | - |
| `snap_qwen3_8b` | 251 | -0.108 [-0.587, 0.391] (2000/2000) | 0.525 [0.025, 0.849] (2000/2000) | -0.019 [-0.516, 0.462] (1947/2000) | 0.633 | 0.000 [-0.309, 0.298] (2000/2000) | 0.978 | - |
| `snap_qwen3_8b` | 316 | -0.163 [-0.628, 0.353] (2000/2000) | 0.560 [0.000, 0.842] (2000/2000) | -0.026 [-0.519, 0.451] (1990/2000) | 0.722 | -0.025 [-0.344, 0.289] (2000/2000) | 0.970 | 0.992 |
| `api_gpt_4_1_cot` | 250 | -0.059 [-0.479, 0.384] (2000/2000) | 0.593 [0.169, 0.841] (2000/2000) | 0.046 [-0.106, 0.311] (1947/2000) | 0.652 | 0.154 [-0.114, 0.419] (2000/2000) | 0.417 | - |
| `api_gpt_4_1_cot` | 251 | -0.059 [-0.479, 0.384] (2000/2000) | 0.593 [0.169, 0.841] (2000/2000) | 0.046 [-0.106, 0.311] (1947/2000) | 0.652 | 0.154 [-0.114, 0.419] (2000/2000) | 0.417 | - |
| `api_gpt_4_1_cot` | 316 | 0.057 [-0.391, 0.473] (2000/2000) | 0.547 [0.077, 0.768] (2000/2000) | 0.007 [-0.162, 0.247] (1990/2000) | 0.540 | 0.180 [-0.070, 0.417] (2000/2000) | 0.409 | 0.980 |
| `api_gpt_5_4_cot` | 250 | 0.024 [-0.201, 0.264] (2000/2000) | 0.585 [-0.097, 0.851] (2000/2000) | -0.320 [-0.534, -0.036] (1947/2000) | 0.905 | 0.098 [-0.156, 0.357] (2000/2000) | 0.498 | - |
| `api_gpt_5_4_cot` | 251 | 0.024 [-0.201, 0.264] (2000/2000) | 0.585 [-0.097, 0.851] (2000/2000) | -0.320 [-0.534, -0.036] (1947/2000) | 0.905 | 0.098 [-0.156, 0.357] (2000/2000) | 0.498 | - |
| `api_gpt_5_4_cot` | 316 | 0.161 [-0.110, 0.453] (2000/2000) | 0.607 [-0.076, 0.859] (2000/2000) | -0.377 [-0.569, -0.153] (1990/2000) | 0.985 | 0.136 [-0.158, 0.395] (2000/2000) | 0.416 | 0.835 |
| `H2_astra` | 250 | 0.615 [0.209, 0.841] (1983/2000) | 0.750 [0.452, 0.978] (1863/2000) | 0.476 [-0.037, 0.732] (1897/2000) | 0.273 | 0.632 [0.387, 0.798] (2000/2000) | 0.768 | - |
| `H2_astra` | 251 | 0.615 [0.209, 0.841] (1983/2000) | 0.750 [0.452, 0.978] (1863/2000) | 0.476 [-0.037, 0.732] (1897/2000) | 0.273 | 0.632 [0.387, 0.798] (2000/2000) | 0.768 | - |
| `H2_astra` | 316 | 0.717 [0.392, 0.873] (1983/2000) | 0.818 [0.484, 0.989] (1863/2000) | 0.453 [-0.053, 0.713] (1928/2000) | 0.365 | 0.674 [0.440, 0.815] (2000/2000) | 0.766 | 0.997 |
| `H2_opus` | 250 | 0.576 [0.169, 0.812] (1999/2000) | 0.534 [0.397, 0.678] (1863/2000) | 0.586 [0.436, 0.668] (1785/2000) | 0.053 | 0.577 [0.338, 0.746] (2000/2000) | 0.232 | - |
| `H2_opus` | 251 | 0.576 [0.169, 0.812] (1999/2000) | 0.534 [0.397, 0.678] (1863/2000) | 0.586 [0.436, 0.668] (1785/2000) | 0.053 | 0.577 [0.338, 0.746] (2000/2000) | 0.232 | - |
| `H2_opus` | 316 | 0.488 [0.005, 0.794] (1999/2000) | 0.600 [0.401, 0.728] (1863/2000) | 0.564 [0.388, 0.620] (1785/2000) | 0.111 | 0.547 [0.300, 0.728] (2000/2000) | 0.233 | 1.002 |
| `H3_astra_native_probs` | 250 | 0.671 [0.316, 0.852] (1983/2000) | 0.750 [0.452, 0.978] (1863/2000) | 0.413 [0.187, 0.726] (1947/2000) | 0.336 | 0.620 [0.348, 0.798] (2000/2000) | 0.539 | - |
| `H3_astra_native_probs` | 251 | 0.671 [0.316, 0.852] (1983/2000) | 0.750 [0.452, 0.978] (1863/2000) | 0.413 [0.187, 0.726] (1947/2000) | 0.336 | 0.620 [0.348, 0.798] (2000/2000) | 0.539 | - |
| `H3_astra_native_probs` | 316 | 0.757 [0.489, 0.879] (1983/2000) | 0.818 [0.484, 0.989] (1863/2000) | 0.376 [0.127, 0.662] (1978/2000) | 0.443 | 0.650 [0.385, 0.814] (2000/2000) | 0.536 | 0.994 |
| `h4_codex_astra` | 250 | 0.676 [0.324, 0.852] (1983/2000) | 0.750 [0.452, 0.978] (1863/2000) | 0.476 [-0.037, 0.732] (1897/2000) | 0.273 | 0.662 [0.406, 0.813] (2000/2000) | 0.768 | - |
| `h4_codex_astra` | 251 | 0.676 [0.324, 0.852] (1983/2000) | 0.750 [0.452, 0.978] (1863/2000) | 0.476 [-0.037, 0.732] (1897/2000) | 0.273 | 0.662 [0.406, 0.813] (2000/2000) | 0.768 | - |
| `h4_codex_astra` | 316 | 0.764 [0.491, 0.879] (1983/2000) | 0.818 [0.484, 0.989] (1863/2000) | 0.453 [-0.053, 0.713] (1928/2000) | 0.365 | 0.701 [0.473, 0.828] (2000/2000) | 0.766 | 0.997 |
| `h4_agy_opus` | 250 | 0.689 [0.257, 0.907] (1995/2000) | 0.665 [0.288, 0.888] (1863/2000) | 0.373 [-0.037, 0.562] (1898/2000) | 0.316 | 0.634 [0.387, 0.798] (2000/2000) | 0.599 | - |
| `h4_agy_opus` | 251 | 0.689 [0.257, 0.907] (1995/2000) | 0.665 [0.288, 0.888] (1863/2000) | 0.373 [-0.037, 0.562] (1898/2000) | 0.316 | 0.634 [0.387, 0.798] (2000/2000) | 0.599 | - |
| `h4_agy_opus` | 316 | 0.631 [0.182, 0.878] (1995/2000) | 0.732 [0.329, 0.928] (1863/2000) | 0.353 [-0.053, 0.557] (1933/2000) | 0.379 | 0.615 [0.358, 0.790] (2000/2000) | 0.610 | 1.019 |
| `h4_agy_argon` | 250 | 0.660 [0.249, 0.869] (1998/2000) | 0.578 [-0.250, 0.904] (1980/2000) | 0.504 [0.409, 0.582] (1785/2000) | 0.156 | 0.615 [0.331, 0.794] (2000/2000) | 0.173 | - |
| `h4_agy_argon` | 251 | 0.660 [0.249, 0.869] (1998/2000) | 0.578 [-0.250, 0.904] (1980/2000) | 0.504 [0.409, 0.582] (1785/2000) | 0.156 | 0.615 [0.331, 0.794] (2000/2000) | 0.173 | - |
| `h4_agy_argon` | 316 | 0.584 [0.073, 0.855] (1998/2000) | 0.637 [-0.250, 0.948] (1980/2000) | 0.484 [0.368, 0.579] (1785/2000) | 0.153 | 0.589 [0.293, 0.784] (2000/2000) | 0.211 | 1.223 |

### Pearson

| Judge | N | train (10 tasks) | validation (5 tasks) | test (10 tasks) | Delta split | pooled 25 tasks | test CI width | test width_ratio live/250 |
|---|---|---|---|---|---:|---|---:|---:|
| `api_gpt_4_1` | 250 | -0.137 [-0.414, 0.237] (2000/2000) | 0.420 [-0.117, 0.675] (2000/2000) | -0.179 [-0.348, 0.132] (1947/2000) | 0.599 | 0.054 [-0.242, 0.361] (2000/2000) | 0.480 | - |
| `api_gpt_4_1` | 251 | -0.137 [-0.414, 0.237] (2000/2000) | 0.420 [-0.117, 0.675] (2000/2000) | -0.179 [-0.348, 0.132] (1947/2000) | 0.599 | 0.054 [-0.242, 0.361] (2000/2000) | 0.480 | - |
| `api_gpt_4_1` | 316 | -0.223 [-0.499, 0.112] (2000/2000) | 0.510 [-0.103, 0.749] (2000/2000) | -0.186 [-0.353, 0.038] (1990/2000) | 0.733 | 0.068 [-0.268, 0.411] (2000/2000) | 0.391 | 0.815 |
| `api_gpt_4_1_mini` | 250 | -0.221 [-0.471, 0.358] (2000/2000) | 0.349 [-0.189, 0.596] (2000/2000) | -0.130 [-0.386, 0.066] (1947/2000) | 0.570 | 0.041 [-0.305, 0.336] (2000/2000) | 0.452 | - |
| `api_gpt_4_1_mini` | 251 | -0.221 [-0.471, 0.358] (2000/2000) | 0.349 [-0.189, 0.596] (2000/2000) | -0.130 [-0.386, 0.066] (1947/2000) | 0.570 | 0.041 [-0.305, 0.336] (2000/2000) | 0.452 | - |
| `api_gpt_4_1_mini` | 316 | -0.219 [-0.515, 0.354] (2000/2000) | 0.453 [-0.165, 0.710] (2000/2000) | -0.143 [-0.391, 0.025] (1990/2000) | 0.672 | 0.084 [-0.307, 0.404] (2000/2000) | 0.416 | 0.920 |
| `api_gpt_5_4` | 250 | -0.215 [-0.615, 0.134] (2000/2000) | 0.529 [0.210, 0.718] (2000/2000) | -0.010 [-0.307, 0.216] (1947/2000) | 0.744 | 0.125 [-0.176, 0.355] (2000/2000) | 0.523 | - |
| `api_gpt_5_4` | 251 | -0.215 [-0.615, 0.134] (2000/2000) | 0.529 [0.210, 0.718] (2000/2000) | -0.010 [-0.307, 0.216] (1947/2000) | 0.744 | 0.125 [-0.176, 0.355] (2000/2000) | 0.523 | - |
| `api_gpt_5_4` | 316 | -0.192 [-0.600, 0.154] (2000/2000) | 0.578 [0.254, 0.789] (2000/2000) | -0.023 [-0.335, 0.209] (1990/2000) | 0.770 | 0.149 [-0.161, 0.393] (2000/2000) | 0.544 | 1.040 |
| `api_gpt_5_4_mini` | 250 | -0.175 [-0.441, 0.183] (2000/2000) | 0.628 [0.219, 0.837] (2000/2000) | 0.005 [-0.253, 0.235] (1947/2000) | 0.803 | 0.124 [-0.172, 0.359] (2000/2000) | 0.489 | - |
| `api_gpt_5_4_mini` | 251 | -0.175 [-0.441, 0.183] (2000/2000) | 0.628 [0.219, 0.837] (2000/2000) | 0.005 [-0.253, 0.235] (1947/2000) | 0.803 | 0.124 [-0.172, 0.359] (2000/2000) | 0.489 | - |
| `api_gpt_5_4_mini` | 316 | -0.186 [-0.467, 0.161] (2000/2000) | 0.666 [0.092, 0.834] (2000/2000) | -0.001 [-0.309, 0.235] (1990/2000) | 0.852 | 0.133 [-0.188, 0.377] (2000/2000) | 0.544 | 1.113 |
| `snap_qwen3_8b` | 250 | -0.301 [-0.661, 0.228] (2000/2000) | 0.241 [-0.268, 0.611] (2000/2000) | 0.050 [-0.354, 0.261] (1947/2000) | 0.542 | -0.055 [-0.336, 0.184] (2000/2000) | 0.615 | - |
| `snap_qwen3_8b` | 251 | -0.301 [-0.661, 0.228] (2000/2000) | 0.241 [-0.268, 0.611] (2000/2000) | 0.050 [-0.354, 0.261] (1947/2000) | 0.542 | -0.055 [-0.336, 0.184] (2000/2000) | 0.615 | - |
| `snap_qwen3_8b` | 316 | -0.321 [-0.686, 0.180] (2000/2000) | 0.289 [-0.184, 0.603] (2000/2000) | 0.049 [-0.363, 0.260] (1990/2000) | 0.610 | -0.051 [-0.345, 0.179] (2000/2000) | 0.623 | 1.014 |
| `api_gpt_4_1_cot` | 250 | -0.115 [-0.429, 0.246] (2000/2000) | 0.639 [0.457, 0.755] (2000/2000) | 0.006 [-0.119, 0.313] (1947/2000) | 0.754 | 0.261 [-0.097, 0.516] (2000/2000) | 0.432 | - |
| `api_gpt_4_1_cot` | 251 | -0.115 [-0.429, 0.246] (2000/2000) | 0.639 [0.457, 0.755] (2000/2000) | 0.006 [-0.119, 0.313] (1947/2000) | 0.754 | 0.261 [-0.097, 0.516] (2000/2000) | 0.432 | - |
| `api_gpt_4_1_cot` | 316 | -0.010 [-0.362, 0.362] (2000/2000) | 0.652 [0.438, 0.770] (2000/2000) | -0.002 [-0.131, 0.263] (1990/2000) | 0.662 | 0.303 [-0.058, 0.550] (2000/2000) | 0.394 | 0.913 |
| `api_gpt_5_4_cot` | 250 | -0.015 [-0.213, 0.205] (2000/2000) | 0.379 [0.168, 0.469] (2000/2000) | -0.124 [-0.459, 0.058] (1947/2000) | 0.503 | 0.136 [-0.077, 0.303] (2000/2000) | 0.517 | - |
| `api_gpt_5_4_cot` | 251 | -0.015 [-0.213, 0.205] (2000/2000) | 0.379 [0.168, 0.469] (2000/2000) | -0.124 [-0.459, 0.058] (1947/2000) | 0.503 | 0.136 [-0.077, 0.303] (2000/2000) | 0.517 | - |
| `api_gpt_5_4_cot` | 316 | 0.065 [-0.157, 0.353] (2000/2000) | 0.410 [0.159, 0.514] (2000/2000) | -0.137 [-0.481, 0.041] (1990/2000) | 0.547 | 0.172 [-0.053, 0.342] (2000/2000) | 0.522 | 1.010 |
| `H2_astra` | 250 | 0.781 [0.424, 0.945] (1983/2000) | 0.851 [0.818, 0.923] (1863/2000) | 0.848 [-0.037, 0.970] (1897/2000) | 0.071 | 0.825 [0.673, 0.906] (2000/2000) | 1.007 | - |
| `H2_astra` | 251 | 0.781 [0.424, 0.945] (1983/2000) | 0.851 [0.818, 0.923] (1863/2000) | 0.848 [-0.037, 0.970] (1897/2000) | 0.071 | 0.825 [0.673, 0.906] (2000/2000) | 1.007 | - |
| `H2_astra` | 316 | 0.835 [0.470, 0.968] (1983/2000) | 0.899 [0.849, 0.943] (1863/2000) | 0.848 [-0.053, 0.970] (1928/2000) | 0.064 | 0.864 [0.711, 0.928] (2000/2000) | 1.023 | 1.016 |
| `H2_opus` | 250 | 0.659 [0.219, 0.851] (1999/2000) | 0.947 [0.896, 0.985] (1863/2000) | 0.908 [0.425, 0.987] (1785/2000) | 0.288 | 0.865 [0.666, 0.934] (2000/2000) | 0.561 | - |
| `H2_opus` | 251 | 0.659 [0.219, 0.851] (1999/2000) | 0.947 [0.896, 0.985] (1863/2000) | 0.908 [0.425, 0.987] (1785/2000) | 0.288 | 0.865 [0.666, 0.934] (2000/2000) | 0.561 | - |
| `H2_opus` | 316 | 0.614 [0.025, 0.852] (1999/2000) | 0.943 [0.901, 0.985] (1863/2000) | 0.909 [0.421, 0.987] (1785/2000) | 0.328 | 0.855 [0.620, 0.931] (2000/2000) | 0.565 | 1.007 |
| `H3_astra_native_probs` | 250 | 0.831 [0.554, 0.945] (1983/2000) | 0.851 [0.818, 0.923] (1863/2000) | 0.761 [0.129, 0.969] (1947/2000) | 0.090 | 0.822 [0.660, 0.894] (2000/2000) | 0.841 | - |
| `H3_astra_native_probs` | 251 | 0.831 [0.554, 0.945] (1983/2000) | 0.851 [0.818, 0.923] (1863/2000) | 0.761 [0.129, 0.969] (1947/2000) | 0.090 | 0.822 [0.660, 0.894] (2000/2000) | 0.841 | - |
| `H3_astra_native_probs` | 316 | 0.874 [0.645, 0.968] (1983/2000) | 0.899 [0.849, 0.943] (1863/2000) | 0.755 [0.061, 0.961] (1978/2000) | 0.145 | 0.855 [0.694, 0.920] (2000/2000) | 0.900 | 1.070 |
| `h4_codex_astra` | 250 | 0.843 [0.604, 0.945] (1983/2000) | 0.851 [0.818, 0.923] (1863/2000) | 0.848 [-0.037, 0.970] (1897/2000) | 0.008 | 0.843 [0.722, 0.908] (2000/2000) | 1.007 | - |
| `h4_codex_astra` | 251 | 0.843 [0.604, 0.945] (1983/2000) | 0.851 [0.818, 0.923] (1863/2000) | 0.848 [-0.037, 0.970] (1897/2000) | 0.008 | 0.843 [0.722, 0.908] (2000/2000) | 1.007 | - |
| `h4_codex_astra` | 316 | 0.891 [0.731, 0.968] (1983/2000) | 0.899 [0.849, 0.943] (1863/2000) | 0.848 [-0.053, 0.970] (1928/2000) | 0.052 | 0.879 [0.762, 0.929] (2000/2000) | 1.023 | 1.016 |
| `h4_agy_opus` | 250 | 0.836 [0.467, 0.963] (1995/2000) | 0.949 [0.893, 0.977] (1863/2000) | 0.880 [-0.037, 0.986] (1898/2000) | 0.113 | 0.902 [0.738, 0.956] (2000/2000) | 1.023 | - |
| `h4_agy_opus` | 251 | 0.836 [0.467, 0.963] (1995/2000) | 0.949 [0.893, 0.977] (1863/2000) | 0.880 [-0.037, 0.986] (1898/2000) | 0.113 | 0.902 [0.738, 0.956] (2000/2000) | 1.023 | - |
| `h4_agy_opus` | 316 | 0.818 [0.423, 0.946] (1995/2000) | 0.959 [0.899, 0.993] (1863/2000) | 0.880 [-0.053, 0.986] (1933/2000) | 0.142 | 0.903 [0.733, 0.959] (2000/2000) | 1.039 | 1.016 |
| `h4_agy_argon` | 250 | 0.767 [0.268, 0.910] (1998/2000) | 0.922 [-0.238, 0.985] (1980/2000) | 0.908 [0.440, 0.987] (1785/2000) | 0.155 | 0.866 [0.666, 0.937] (2000/2000) | 0.547 | - |
| `h4_agy_argon` | 251 | 0.767 [0.268, 0.910] (1998/2000) | 0.922 [-0.238, 0.985] (1980/2000) | 0.908 [0.440, 0.987] (1785/2000) | 0.155 | 0.866 [0.666, 0.937] (2000/2000) | 0.547 | - |
| `h4_agy_argon` | 316 | 0.744 [0.104, 0.924] (1998/2000) | 0.942 [-0.228, 0.993] (1980/2000) | 0.909 [0.438, 0.987] (1785/2000) | 0.198 | 0.871 [0.641, 0.950] (2000/2000) | 0.549 | 1.004 |

Figure: [results/comparison_exp72_N250_N251_N316.png](results/comparison_exp72_N250_N251_N316.png) (top left: sealed 71A dRPS CIs at the three snapshots; top right: LOTO ce_map dRPS CIs; bottom left: CI width ratios for the 21-CI set; bottom right: Delta_split Spearman). Every panel has `ax.grid(True)`.

## Deviations from the PREREG and operational notes

1. **G0 did not pass at 1e-12** (see the G0 section). The PREREG makes G0 a gate; I continued past it because the launching instruction was to quantify any difference, and I report the verdicts as conditional on that.
2. **Fetch time.** The PREREG text says 316 ratings at 11:51:44 PST. My fetch was 12-01-2026 11:47:42 PST, using the snapshot shared with Experiments 73 and 74, and it also holds 316 ratings. The PREREG file is unchanged.
3. **Checkout commit.** The PREREG pins `cert-judge` `c44586a8`. The checkout was at `c267c027` (the PREREG commit, a descendant of the pin) when pins were verified, and later commits by other experiments exist on main. All pinned file SHA-256 values match. `trustworthy-theorem-judges` is at the pinned `0eacee05`.
4. **71A methods are reconstructed** from the committed evaluator's own per-method outputs to get per-task vectors, MAE, bias and correlations; the reconstruction reproduces the evaluator's point estimates to 9e-16 (`results/consistency_checks.json`). Selector rows in Tables 4 and 5 show the method selected at N=316; the selected judge can differ at N=250 so some selector width ratios compare different selected methods (the N=250 widths in Table 5 imply a different selection for the native and Pearson selectors). The C3 median does not depend on this: it is 1.19 for the 13 LOTO CIs alone, where the method is fixed.
5. **Operationalisations the PREREG leaves open** (all in `scripts/run_exp72.py`, function `hypotheses`): H2 "moves closer to 0" means CI hi decreases; H3 uses the median over the 21 CIs (13 LOTO ce_map plus 8 sealed 71A 5-judge, listed in `results/ci_width_comparison.csv`, column `in_C3_set`); H4 clause (iii) and H5 compare each frontier judge with all five 69B raw judges on RPS, CE and TVD at once; C1 includes the four bridged judges under LOTO ce_map as the PREREG specifies. The verdict does not change if C1 uses only the two sealed 71A methods (`C1_core_ref_and_xjudge_only` is also false).
6. **Panel B parity with Experiment 70 Study 4:** my N=250 values match `study4_native_main_bridge.csv` to at most 3.4e-5 (not a gate; the CSV is rounded).
7. **Execution.** The analysis stage was run once to completion in 3 parallel processes (one per snapshot). Earlier launches (at least two) were stopped before producing any output file (one hit my own 50-minute timeout, one was killed with its shell). G0 was run as its own stage (`--stage g0`) after I added the per-leaf attribution to the script, in parallel with the analysis; the scoring code is identical for both.
8. **Not checked:** the original machine's environment (so the G0 platform hypothesis is untested); `T30`'s sheet (HTTP 401, unverified); Exp 67 `P8_STRICT_B` and `snap_qwen3_8b_cot` (cannot be recomputed or measured without new calls or weights); why the CIs widen when ratings are added (not investigated; I did not examine task-level contributions).

## Caveats

- Everything here is a re-score of frozen forecasts on 25 tasks (10 test tasks for the sealed split). More ratings on the same tasks do not add tasks, and the PREREG already treats the 25-task resampling unit as the bottleneck. The widening of the CIs is a measured fact, not a tested mechanism.
- The 71A ce_map methods gain about 0.003 RPS over CONST on 10 test tasks. On the sealed split the ce_map Spearman has the opposite sign of the raw Spearman for several judges and is small (0.25 for `api_gpt_4_1` with a CI spanning 0), so I would not read the ce_map RPS gain as evidence of discrimination; it may mostly reflect recalibration of the base rate. I did not test that.
- G0 failed; see above. Spearman values are tie-rule sensitive.
- Ratings come from 7 rater IDs (counts above); `T05` and `T08` rated all 100 files, while `T10` contributes 53 of the 66 added ratings and `V04` 13. The added ratings are therefore from few raters; no rater-effect analysis is done here (that is Experiment 73 / 74 territory).
- Panel B frontier forecasts (`H2`, `H3`, `h4_*`) were produced earlier by other harnesses and models (sources in PREREG section 3); they were not re-run.
- The `A1` rater is excluded as pre-registered. `T30` could not be read.
