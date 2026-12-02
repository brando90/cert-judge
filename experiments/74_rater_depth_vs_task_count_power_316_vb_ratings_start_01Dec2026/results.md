# Experiment 74 results: rater depth versus task count, 316 live VeriBench ratings

Date: 12-01-2026 (America/Los_Angeles). Pre-registration: `PREREG.md` (not edited). harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5; all statistics are deterministic CPU code, no model call produced any score. Cost: $0, no API, no model call.

## Bottom line

**Verdict on the task-count bottleneck claim (the SUPPORTS rule in PREREG section 4): NOT SUPPORTED as pre-registered (the SUPPORTS rule is not met, and the REFUTES rule is not met either).** C1 between-task share of the variance of dRPS vs CONST, median over the 7 representative arms: 93.7% (25-task LOTO) and 95.5% (10 test tasks), threshold at least 70%: pass. C2 predicted CI-width ratio when ratings per item go from 3.16 to 32 on the same tasks (RPS): median 0.9706 (LOTO) and 0.979 (test), threshold above 0.85: pass. C3 width ~ K^beta over K = 5, 10, 15, 20, 25, median beta for dRPS: -0.3296 (per arm -0.3685 to -0.21), required range -0.65 to -0.35: FAIL (the width falls more slowly than K^-0.35). The REFUTES rule (within-item share above 30% and ratio at most 0.85) did not fire. In words: more raters on the same 100 files are not what would narrow the dRPS CIs (C1 and C2 agree with the task-count claim), but the measured task-count curve is shallower than the 1/sqrt(K) the claim relies on, so it does not fully pass either.

What the numbers say, RPS first, then CE, then TVD (Spearman and Pearson are secondary columns in the tables below):

- Adding 66 ratings on the same 100 files (N=250 to N=316) changed the one-stage task-bootstrap 95% CI width, median over the 7 representative arms, to 1.318 x (dRPS, LOTO), 1.147 x (dCE, LOTO), 1.240 x (dTVD, LOTO); on the 10 test tasks 1.064 x, 0.9672 x, 0.9921 x. A ratio above 0.95 is labelled task-limited, 0.85 to 0.95 modestly tighter, at most 0.85 materially tighter.
- The within-item rater share of the dRPS variance at N=316 (analytic law of total variance) is 6.3% (LOTO) and 4.5% (test), medians over the 7 arms. The projection to 10 and 32 raters per item gives a dRPS width ratio of 0.9768 and 0.9706 (LOTO medians); even infinitely many raters would leave 0.9678 of the width.
- Observed effect on the 25 tasks (LOTO, N=316): api_gpt_4_1 (ce_map) dRPS 0.004972 (CI [0.000294, 0.0108]), dCE 0.05405, dTVD 0.009904; api_gpt_5_4 (ce_map) dRPS 0.001937 (CI [-0.000239, 0.004414]), dCE 0.0215, dTVD 0.003767; snap_qwen3_8b (ce_map) dRPS 0.001857 (CI [0.000498, 0.00364]), dCE 0.02066, dTVD 0.00412; api_gpt_4_1_cot (ce_map) dRPS -0.000887 (CI [-0.005379, 0.003849]), dCE -0.000597, dTVD -0.008858; ens_logit_avg_cemap dRPS 0.002846 (CI [0.000247, 0.006026]), dCE 0.03134, dTVD 0.004988; H3_astra_native_probs (native) dRPS -0.03366 (CI [-0.05571, -0.01381]), dCE -0.1506, dTVD -0.1502; h4_codex_astra (native) dRPS -0.03593 (CI [-0.05719, -0.01719]), dCE -0.2897, dTVD -0.156.
- Also against reading task count as the fix: 4 of the 7 arms (api_gpt_4_1 (ce_map), api_gpt_5_4 (ce_map), snap_qwen3_8b (ce_map), ens_logit_avg_cemap) have a positive dRPS vs CONST (the judge is worse than the marginal-fit baseline) on the 25-task LOTO frame, so more tasks cannot give them a CI with hi < 0 at the observed effect; the K* needed for 80% power is infinite for them (table in section 6). Task count only helps to resolve the sign of the effect, it does not make a worse-than-CONST judge win.
- Against the task-count claim as stated: H3 is PARTIAL. beta for dRPS is inside -0.65 to -0.35 for 2 of 7 arms and for Spearman for 4 of 7 arms; the K needed to halve the 10-task width from the fitted beta is inside 30 to 50 for 0 of 7 arms (fitted values 65.591 to 271.122 tasks, versus 40 under 1/sqrt(K)). At the observed effect the 80%-power K is 19.313 for H3_astra_native_probs and 14.311 for h4_codex_astra (the H3 claim was 15 or fewer for both: false); at the assumed |dRPS| = 0.025 the planning numbers are in section 6.
- Width did not shrink with the extra ratings: the one-stage dRPS CI width at N=316 is 1.119 to 1.485 x the N=250 width across the 7 arms on LOTO (median 1.318). The 66 new ratings change the item histograms and, because ce_map and CONST are refit, the effect estimates themselves, so this is not a clean rater-depth effect; it does show the width is driven by the tasks and the effect size, not by the rater count.
- Formulation 3 versus 4 (N=316, pooled 7 arms): RPS selection beats Pearson selection under formulation 3 (dRPS -0.04614, CI [-0.05889, -0.0354], dCE and dTVD agree); rps_3 minus rps_4 is -0.000132 [-0.002925, 0.002352] in dRPS, a tie, so 4 is kept. On CE, matched-budget 4_20 beats 3 (rps_3 minus rps_4_20 in CE 0.01957 [0.002171, 0.03597], second_beats); under formulation 3 the selection picks CONST in many folds for the ce_map judges (section 7), formulation 4 almost never, without a measurable RPS cost.
- H1 HOLDS, H2 HOLDS, H3 PARTIAL, H4 on N=316: HOLDS (on N=250: HOLDS).

## 1. What was pre-registered (plain statement)

Decision rules (PREREG section 4):

- Gain / beats: mean paired task difference below 0 and 95% CI upper end below 0. In formulation 3 versus 4, ties go to 4 (AGENTS.md line 73).
- Tighter CI: width ratio at most 0.85 is materially tighter; between 0.85 and 0.95 modestly tighter; above 0.95 task-limited / unchanged.
- SUPPORTS the task-count bottleneck claim if C1 (between-task variance at least 70% of the variance of dRPS vs CONST for the representative ce_map and frontier arms at N=316), C2 (predicted width ratio above 0.85 when m goes from 3.16 to 32) and C3 (width ~ K^beta with beta in [-0.65, -0.35] over K = 5..25) all hold. If the within-item rater variance is above 30% and m = 32 gives a ratio at most 0.85, the result REFUTES the task-only bottleneck and favours more raters on the existing 100 files.

Hypotheses:

- H1: between-task variance is at least 75% of the dRPS estimator variance for api_gpt_4_1 (ce_map), ens_logit_avg_cemap and H3_astra_native_probs at N=316.
- H2: going from m = 3.16 to m = 32 ratings per item on the fixed tasks shrinks the 25-task dRPS CI width by less than 15% (ratio above 0.85).
- H3: for K = 5..25 (200 random task subsets per K) RPS and Spearman widths scale as K^(-0.5 +- 0.15); K* of about 30 to 50 tasks halves the 10-task width and gives 80% power for modest ce_map gains (|dRPS| 0.0025 to 0.005); strong frontier gains (|dRPS| about 0.025) reach 80% power by K* of 15 or fewer.
- H4: in 5x5 task CV on N=316, RPS selection beats Pearson selection under formulation 3 (dRPS < 0, hi < 0), while formulations 3 and 4 are tied (CI on rps_3 - rps_4 covers 0).

### Verdicts

**H1 HOLDS.** Between-task share of dRPS variance (needs at least 75% in each frame):

| arm | LOTO, 25 tasks | test, 10 tasks |
|---|---|---|
| api_gpt_4_1 (ce_map) | 97.6% | 98.5% |
| ens_logit_avg_cemap | 96.7% | 99.2% |
| H3_astra_native_probs (native) | 86.6% | 93.9% |

**H2 HOLDS.** Predicted dRPS width ratio, m = 3.16 to 32 (needs above 0.85 for every arm in each frame; medians LOTO 0.9706, test 0.979):

| arm | LOTO, 25 tasks | test, 10 tasks |
|---|---|---|
| api_gpt_4_1 (ce_map) | 0.9893 | 0.993 |
| api_gpt_5_4 (ce_map) | 0.9706 | 0.9885 |
| snap_qwen3_8b (ce_map) | 0.9848 | 0.979 |
| api_gpt_4_1_cot (ce_map) | 0.9118 | 0.9783 |
| ens_logit_avg_cemap | 0.9848 | 0.9964 |
| H3_astra_native_probs (native) | 0.9372 | 0.9717 |
| h4_codex_astra (native) | 0.9134 | 0.9599 |

**H3 PARTIAL.** Components: (a) beta in range for all arms and both metrics: False; (b) fitted-beta K to halve the 10-task width in 30 to 50 for all arms: False; (c) frontier arms reach 80% power by K = 15 at the observed effect: False.

| arm | beta dRPS | beta Spearman | K to halve 10-task width (fitted beta) | K for 80% power at observed LOTO dRPS (1/sqrt(K) planning law) |
|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | -0.21 | -0.419 | 271.122 | never (effect not below 0) |
| api_gpt_5_4 (ce_map) | -0.3685 | -0.4543 | 65.591 | never (effect not below 0) |
| snap_qwen3_8b (ce_map) | -0.2821 | -0.8148 | 116.689 | never (effect not below 0) |
| api_gpt_4_1_cot (ce_map) | -0.357 | -0.2789 | 69.713 | 1,547 |
| ens_logit_avg_cemap | -0.2732 | -0.4429 | 126.420 | never (effect not below 0) |
| H3_astra_native_probs (native) | -0.3398 | -0.3586 | 76.898 | 19.313 |
| h4_codex_astra (native) | -0.3296 | -0.3496 | 81.913 | 14.311 |

**H4 on N316: HOLDS.** Pooled over the 7 judge arms, mean paired 25-task difference: rps_3 minus pearson_3 = -0.04614 [-0.05889, -0.0354] (first_beats); rps_3 minus rps_4 = -0.000132 [-0.002925, 0.002352] (tie).

**H4 on N250: HOLDS.** Pooled over the 7 judge arms, mean paired 25-task difference: rps_3 minus pearson_3 = -0.04928 [-0.06095, -0.03885] (first_beats); rps_3 minus rps_4 = -0.000469 [-0.003073, 0.001904] (tie).

## 2. Judges versus CONST at N=316 (point and 95% one-stage task-bootstrap CI)

dX_vs_CONST = judge minus CONST, lower is better, negative means the judge beats CONST. CONST is the Laplace-smoothed marginal fit on the training tasks. Primary metrics first (dRPS, dCE, dTVD), then Spearman and Pearson (diagnostic, higher is better). B = 2,000, seed 69.

**25-task leave-one-task-out (LOTO)**

| arm | dRPS | dCE | dTVD | Spearman | Pearson |
|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | 0.004972 [0.000294, 0.0108] | 0.05405 [0.003344, 0.123] | 0.009904 [-0.005549, 0.03177] | -0.644 [-0.8033, -0.3008] | -0.4071 [-0.6407, -0.2291] |
| api_gpt_5_4 (ce_map) | 0.001937 [-0.000239, 0.004414] | 0.0215 [-0.000505, 0.04763] | 0.003767 [-0.005161, 0.01339] | -0.417 [-0.6231, -0.1352] | -0.34 [-0.5255, -0.1071] |
| snap_qwen3_8b (ce_map) | 0.001857 [0.000498, 0.00364] | 0.02066 [0.004916, 0.03916] | 0.00412 [0.000162, 0.008553] | -0.7767 [-0.8303, -0.6045] | -0.5777 [-0.7246, -0.4744] |
| api_gpt_4_1_cot (ce_map) | -0.000887 [-0.005379, 0.003849] | -0.000597 [-0.03858, 0.04151] | -0.008858 [-0.02361, 0.006306] | -0.3414 [-0.5549, -0.06553] | 0.08405 [-0.1622, 0.3131] |
| ens_logit_avg_cemap | 0.002846 [0.000247, 0.006026] | 0.03134 [0.003475, 0.06579] | 0.004988 [-0.002789, 0.01438] | -0.6452 [-0.7894, -0.3424] | -0.5353 [-0.7055, -0.3188] |
| H3_astra_native_probs (native) | -0.03366 [-0.05571, -0.01381] | -0.1506 [-0.4089, 0.1756] | -0.1502 [-0.2116, -0.08684] | 0.5782 [0.2703, 0.7684] | 0.8954 [0.7678, 0.9428] |
| h4_codex_astra (native) | -0.03593 [-0.05719, -0.01719] | -0.2897 [-0.4594, -0.1516] | -0.156 [-0.2109, -0.1055] | 0.6642 [0.3632, 0.8333] | 0.9096 [0.8276, 0.9443] |

**10 sealed test tasks**

| arm | dRPS | dCE | dTVD | Spearman | Pearson |
|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | -0.002933 [-0.009088, 0.001713] | 0.001453 [-0.08481, 0.09119] | -0.02254 [-0.06728, 0.008966] | 0.2496 [-0.06189, 0.4486] | 0.1936 [-0.06071, 0.3634] |
| api_gpt_5_4 (ce_map) | 0.000246 [-0.006941, 0.008036] | 0.02215 [-0.05831, 0.122] | -0.01139 [-0.04732, 0.02781] | 0.2705 [-0.02587, 0.5401] | 0.009839 [-0.216, 0.3407] |
| snap_qwen3_8b (ce_map) | -0.002648 [-0.009007, 0.00371] | -0.006282 [-0.08463, 0.08746] | -0.02733 [-0.06065, 0.00536] | 0.02628 [-0.4507, 0.5194] | -0.06367 [-0.2687, 0.3633] |
| api_gpt_4_1_cot (ce_map) | -0.000984 [-0.001897, 6.26e-05] | 0.02322 [-0.01405, 0.09273] | -0.006676 [-0.009345, -0.004114] | -0.006671 [-0.2465, 0.1623] | 0.002665 [-0.2618, 0.1311] |
| ens_logit_avg_cemap | -0.003079 [-0.007579, 0.001005] | -0.001255 [-0.06646, 0.08506] | -0.02271 [-0.04922, -0.000721] | 0.2846 [-0.06606, 0.5375] | 0.08539 [-0.1738, 0.3979] |
| H3_astra_native_probs (native) | -0.02519 [-0.04746, -0.0041] | 0.03109 [-0.4357, 0.7899] | -0.1832 [-0.2806, -0.0761] | 0.3589 [0.01472, 0.6018] | 0.8374 [0.07728, 0.9799] |
| h4_codex_astra (native) | -0.03177 [-0.05042, -0.016] | -0.334 [-0.4375, -0.2126] | -0.2205 [-0.2845, -0.1455] | 0.5397 [-0.1169, 0.784] | 0.8981 [-0.03354, 0.9856] |

All 13 arms (native and ce_map for 6 judges plus the ensemble) and all cohorts are in `results/ci_trace_by_cohort.csv`.

## 3. CI width along the real arrival trajectory, N=100 to N=316

Each cell is the 95% CI width of the one-stage task bootstrap (tasks resampled, observed rating lists held fixed). N=100 is one rater per item (seeded random pick of T05 or T08, per item); N=200 is T05 + T08; N=250 and N=251 are the two committed snapshots; N=316 is the frozen live snapshot. The two-stage (task-then-rater) width for dRPS is in the last column; at m = 1 the rater stage is degenerate and not computed. Widths for all metrics and arms: `results/ci_trace_by_cohort.csv`.

**25-task leave-one-task-out (LOTO)**

| arm | cohort | ratings per item | dRPS width | dCE width | dTVD width | Spearman width | Pearson width | dRPS two-stage width |
|---|---|---|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | N=100 | 1.0 | 0.008089 | 0.1128 | 0.01661 | 0.2589 | 0.3885 | n/a (m=1) |
| api_gpt_4_1 (ce_map) | N=200 | 2.0 | 0.005438 | 0.07121 | 0.01706 | 0.1261 | 0.3253 | 0.005765 |
| api_gpt_4_1 (ce_map) | N=250 | 2.5 | 0.00711 | 0.09044 | 0.02537 | 0.2237 | 0.4224 | 0.007079 |
| api_gpt_4_1 (ce_map) | N=251 | 2.51 | 0.007102 | 0.09007 | 0.02566 | 0.235 | 0.4174 | 0.007058 |
| api_gpt_4_1 (ce_map) | N=316 | 3.16 | 0.0105 | 0.1197 | 0.03732 | 0.5024 | 0.4116 | 0.01081 |
| api_gpt_5_4 (ce_map) | N=100 | 1.0 | 0.004117 | 0.0432 | 0.006473 | 0.1894 | 0.2802 | n/a (m=1) |
| api_gpt_5_4 (ce_map) | N=200 | 2.0 | 0.002797 | 0.0306 | 0.007566 | 0.2438 | 0.2623 | 0.002922 |
| api_gpt_5_4 (ce_map) | N=250 | 2.5 | 0.003133 | 0.03488 | 0.01148 | 0.38 | 0.3225 | 0.003263 |
| api_gpt_5_4 (ce_map) | N=251 | 2.51 | 0.003173 | 0.03515 | 0.01178 | 0.384 | 0.3268 | 0.003304 |
| api_gpt_5_4 (ce_map) | N=316 | 3.16 | 0.004653 | 0.04814 | 0.01855 | 0.4879 | 0.4184 | 0.004919 |
| snap_qwen3_8b (ce_map) | N=100 | 1.0 | 0.004049 | 0.0435 | 0.01906 | 0.3393 | 0.2331 | n/a (m=1) |
| snap_qwen3_8b (ce_map) | N=200 | 2.0 | 0.003296 | 0.03591 | 0.01726 | 0.3668 | 0.2477 | 0.003616 |
| snap_qwen3_8b (ce_map) | N=250 | 2.5 | 0.002561 | 0.02986 | 0.009228 | 0.2056 | 0.2506 | 0.002744 |
| snap_qwen3_8b (ce_map) | N=251 | 2.51 | 0.002561 | 0.02993 | 0.009191 | 0.2101 | 0.2511 | 0.002746 |
| snap_qwen3_8b (ce_map) | N=316 | 3.16 | 0.003143 | 0.03424 | 0.008391 | 0.2258 | 0.2501 | 0.003191 |
| api_gpt_4_1_cot (ce_map) | N=100 | 1.0 | 0.007816 | 0.08321 | 0.02663 | 0.5203 | 0.537 | n/a (m=1) |
| api_gpt_4_1_cot (ce_map) | N=200 | 2.0 | 0.006325 | 0.06466 | 0.02169 | 0.496 | 0.5328 | 0.006808 |
| api_gpt_4_1_cot (ce_map) | N=250 | 2.5 | 0.007003 | 0.07097 | 0.02412 | 0.5169 | 0.5084 | 0.007418 |
| api_gpt_4_1_cot (ce_map) | N=251 | 2.51 | 0.007066 | 0.07155 | 0.02425 | 0.5169 | 0.5085 | 0.007457 |
| api_gpt_4_1_cot (ce_map) | N=316 | 3.16 | 0.009227 | 0.0801 | 0.02992 | 0.4893 | 0.4753 | 0.01021 |
| ens_logit_avg_cemap | N=100 | 1.0 | 0.005312 | 0.06161 | 0.007101 | 0.153 | 0.2324 | n/a (m=1) |
| ens_logit_avg_cemap | N=200 | 2.0 | 0.003325 | 0.03809 | 0.008449 | 0.1397 | 0.2178 | 0.00365 |
| ens_logit_avg_cemap | N=250 | 2.5 | 0.004121 | 0.04713 | 0.01205 | 0.1848 | 0.288 | 0.004153 |
| ens_logit_avg_cemap | N=251 | 2.51 | 0.004115 | 0.04663 | 0.01222 | 0.1961 | 0.2902 | 0.004115 |
| ens_logit_avg_cemap | N=316 | 3.16 | 0.005779 | 0.06231 | 0.01717 | 0.447 | 0.3866 | 0.005907 |
| H3_astra_native_probs (native) | N=100 | 1.0 | 0.04671 | 0.5199 | 0.1408 | 0.5107 | 0.2488 | n/a (m=1) |
| H3_astra_native_probs (native) | N=200 | 2.0 | 0.03557 | 0.6021 | 0.1321 | 0.5348 | 0.1904 | 0.04116 |
| H3_astra_native_probs (native) | N=250 | 2.5 | 0.03745 | 0.5936 | 0.1225 | 0.5132 | 0.1884 | 0.0432 |
| H3_astra_native_probs (native) | N=251 | 2.51 | 0.03755 | 0.5937 | 0.1222 | 0.5132 | 0.1884 | 0.04332 |
| H3_astra_native_probs (native) | N=316 | 3.16 | 0.04189 | 0.5844 | 0.1248 | 0.4981 | 0.175 | 0.04601 |
| h4_codex_astra (native) | N=100 | 1.0 | 0.04372 | 0.4823 | 0.1267 | 0.3416 | 0.2101 | n/a (m=1) |
| h4_codex_astra (native) | N=200 | 2.0 | 0.03324 | 0.3725 | 0.1175 | 0.4968 | 0.1458 | 0.04049 |
| h4_codex_astra (native) | N=250 | 2.5 | 0.03487 | 0.3309 | 0.105 | 0.4786 | 0.1451 | 0.04145 |
| h4_codex_astra (native) | N=251 | 2.51 | 0.035 | 0.3318 | 0.105 | 0.4786 | 0.1451 | 0.04162 |
| h4_codex_astra (native) | N=316 | 3.16 | 0.03999 | 0.3078 | 0.1054 | 0.4702 | 0.1166 | 0.04367 |

**10 sealed test tasks**

| arm | cohort | ratings per item | dRPS width | dCE width | dTVD width | Spearman width | Pearson width | dRPS two-stage width |
|---|---|---|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | N=100 | 1.0 | 0.0119 | 0.2704 | 0.07944 | 0.4431 | 0.1787 | n/a (m=1) |
| api_gpt_4_1 (ce_map) | N=200 | 2.0 | 0.004736 | 0.1605 | 0.02176 | 0.4107 | 0.24 | 0.004807 |
| api_gpt_4_1 (ce_map) | N=250 | 2.5 | 0.005398 | 0.1576 | 0.03627 | 0.654 | 0.5027 | 0.005414 |
| api_gpt_4_1 (ce_map) | N=251 | 2.51 | 0.005398 | 0.1576 | 0.03627 | 0.654 | 0.5027 | 0.005414 |
| api_gpt_4_1 (ce_map) | N=316 | 3.16 | 0.0108 | 0.176 | 0.07624 | 0.5105 | 0.4241 | 0.01086 |
| api_gpt_5_4 (ce_map) | N=100 | 1.0 | 0.0297 | 0.3577 | 0.1442 | 0.4455 | 0.3718 | n/a (m=1) |
| api_gpt_5_4 (ce_map) | N=200 | 2.0 | 0.0152 | 0.2123 | 0.07942 | 0.5726 | 0.5155 | 0.01544 |
| api_gpt_5_4 (ce_map) | N=250 | 2.5 | 0.01224 | 0.1864 | 0.06974 | 0.6054 | 0.5322 | 0.01244 |
| api_gpt_5_4 (ce_map) | N=251 | 2.51 | 0.01224 | 0.1864 | 0.06974 | 0.6054 | 0.5322 | 0.01244 |
| api_gpt_5_4 (ce_map) | N=316 | 3.16 | 0.01498 | 0.1803 | 0.07513 | 0.566 | 0.5567 | 0.01498 |
| snap_qwen3_8b (ce_map) | N=100 | 1.0 | 0.01748 | 0.2747 | 0.08411 | 0.6119 | 0.4857 | n/a (m=1) |
| snap_qwen3_8b (ce_map) | N=200 | 2.0 | 0.01517 | 0.2251 | 0.07717 | 1.000 | 0.6175 | 0.01589 |
| snap_qwen3_8b (ce_map) | N=250 | 2.5 | 0.01196 | 0.1892 | 0.06754 | 0.9776 | 0.6199 | 0.01238 |
| snap_qwen3_8b (ce_map) | N=251 | 2.51 | 0.01196 | 0.1892 | 0.06754 | 0.9776 | 0.6199 | 0.01238 |
| snap_qwen3_8b (ce_map) | N=316 | 3.16 | 0.01272 | 0.1721 | 0.06601 | 0.9701 | 0.6319 | 0.01306 |
| api_gpt_4_1_cot (ce_map) | N=100 | 1.0 | 0.006577 | 0.2078 | 0.01409 | 0.2787 | 0.5219 | n/a (m=1) |
| api_gpt_4_1_cot (ce_map) | N=200 | 2.0 | 0.00479 | 0.1571 | 0.01843 | 0.2799 | 0.3883 | 0.004914 |
| api_gpt_4_1_cot (ce_map) | N=250 | 2.5 | 0.004364 | 0.1424 | 0.01896 | 0.4169 | 0.4459 | 0.004679 |
| api_gpt_4_1_cot (ce_map) | N=251 | 2.51 | 0.004364 | 0.1424 | 0.01896 | 0.4169 | 0.4459 | 0.004679 |
| api_gpt_4_1_cot (ce_map) | N=316 | 3.16 | 0.00196 | 0.1068 | 0.005231 | 0.4088 | 0.3928 | 0.00198 |
| ens_logit_avg_cemap | N=100 | 1.0 | 0.01426 | 0.2633 | 0.07342 | 0.459 | 0.4492 | n/a (m=1) |
| ens_logit_avg_cemap | N=200 | 2.0 | 0.00844 | 0.1796 | 0.04135 | 0.6858 | 0.644 | 0.008494 |
| ens_logit_avg_cemap | N=250 | 2.5 | 0.006844 | 0.1572 | 0.03847 | 0.6754 | 0.6305 | 0.006729 |
| ens_logit_avg_cemap | N=251 | 2.51 | 0.006844 | 0.1572 | 0.03847 | 0.6754 | 0.6305 | 0.006729 |
| ens_logit_avg_cemap | N=316 | 3.16 | 0.008585 | 0.1515 | 0.0485 | 0.6036 | 0.5717 | 0.008578 |
| H3_astra_native_probs (native) | N=100 | 1.0 | 0.04744 | 0.3949 | 0.1778 | 0.5599 | 0.737 | n/a (m=1) |
| H3_astra_native_probs (native) | N=200 | 2.0 | 0.04078 | 1.191 | 0.2225 | 0.5105 | 0.843 | 0.04163 |
| H3_astra_native_probs (native) | N=250 | 2.5 | 0.04239 | 1.181 | 0.2061 | 0.4418 | 0.7846 | 0.04417 |
| H3_astra_native_probs (native) | N=251 | 2.51 | 0.04239 | 1.181 | 0.2061 | 0.4418 | 0.7846 | 0.04417 |
| H3_astra_native_probs (native) | N=316 | 3.16 | 0.04336 | 1.226 | 0.2045 | 0.5871 | 0.9026 | 0.04442 |
| h4_codex_astra (native) | N=100 | 1.0 | 0.0365 | 0.1879 | 0.07513 | 0.3927 | 0.3889 | n/a (m=1) |
| h4_codex_astra (native) | N=200 | 2.0 | 0.0306 | 0.1835 | 0.1565 | 0.4694 | 0.5031 | 0.03224 |
| h4_codex_astra (native) | N=250 | 2.5 | 0.03415 | 0.2039 | 0.1401 | 0.5511 | 0.7807 | 0.03624 |
| h4_codex_astra (native) | N=251 | 2.51 | 0.03415 | 0.2039 | 0.1401 | 0.5511 | 0.7807 | 0.03624 |
| h4_codex_astra (native) | N=316 | 3.16 | 0.03442 | 0.2249 | 0.139 | 0.9009 | 1.019 | 0.03616 |

**N=250 to N=316 width ratio (one-stage), per frame and metric, median over the 7 arms** (label by the rule in section 1):

| frame | metric | median ratio | range over 7 arms | label (of the median) |
|---|---|---|---|---|
| 25-task leave-one-task-out (LOTO) | dRPS | 1.318 | 1.119 to 1.485 | task-limited / unchanged |
| 25-task leave-one-task-out (LOTO) | dCE | 1.147 | 0.9302 to 1.380 | task-limited / unchanged |
| 25-task leave-one-task-out (LOTO) | dTVD | 1.240 | 0.9093 to 1.616 | task-limited / unchanged |
| 25-task leave-one-task-out (LOTO) | Spearman | 1.098 | 0.9467 to 2.419 | task-limited / unchanged |
| 25-task leave-one-task-out (LOTO) | Pearson | 0.9744 | 0.804 to 1.342 | task-limited / unchanged |
| 10 sealed test tasks | dRPS | 1.064 | 0.4491 to 2.001 | task-limited / unchanged |
| 10 sealed test tasks | dCE | 0.9672 | 0.7499 to 1.117 | task-limited / unchanged |
| 10 sealed test tasks | dTVD | 0.9921 | 0.2759 to 2.102 | task-limited / unchanged |
| 10 sealed test tasks | Spearman | 0.9805 | 0.7806 to 1.635 | task-limited / unchanged |
| 10 sealed test tasks | Pearson | 1.019 | 0.8436 to 1.305 | task-limited / unchanged |

Per-arm ratios and labels: `results/width_ratio_N316_over_N250.csv`.

## 4. Variance split at N=316: between-task versus within-item rater

Between-task share = (V_total - V_within) / V_total, with V_total the one-stage task-bootstrap-equivalent variance of the mean task difference. For dRPS and dCE V_within is the exact unbiased law-of-total-variance estimate. For dTVD, Spearman and Pearson (not linear in the rating histogram) V_within is the plug-in variance of a rater-only bootstrap, which is biased low, so their within shares are lower bounds. Within share = 1 - between share.

**25-task leave-one-task-out (LOTO): within-item rater share of variance**

| arm | dRPS | dCE | dTVD (plug-in) | Spearman (plug-in) | Pearson (plug-in) |
|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | 2.4% | 3.6% | 1.6% | 9.8% | 3.6% |
| api_gpt_5_4 (ce_map) | 6.3% | 9.6% | 6.4% | 9.3% | 4.5% |
| snap_qwen3_8b (ce_map) | 3.3% | 5.6% | 4.3% | 34.2% | 13.2% |
| api_gpt_4_1_cot (ce_map) | 18.3% | 23.1% | 13.7% | 12.9% | 7.5% |
| ens_logit_avg_cemap | 3.3% | 4.1% | 3.0% | 10.7% | 6.9% |
| H3_astra_native_probs (native) | 13.4% | 72.5% | 18.8% | 7.8% | 18.4% |
| h4_codex_astra (native) | 18.2% | 50.9% | 27.1% | 8.1% | 35.4% |

**10 sealed test tasks: within-item rater share of variance**

| arm | dRPS | dCE | dTVD (plug-in) | Spearman (plug-in) | Pearson (plug-in) |
|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | 1.5% | 0.6% | 0.6% | 24.1% | 2.5% |
| api_gpt_5_4 (ce_map) | 2.5% | 1.5% | 2.0% | 10.6% | 3.1% |
| snap_qwen3_8b (ce_map) | 4.5% | 2.2% | 2.3% | 5.7% | 1.8% |
| api_gpt_4_1_cot (ce_map) | 4.6% | 0.0% | 6.5% | 43.0% | 4.0% |
| ens_logit_avg_cemap | 0.8% | 0.3% | 0.6% | 9.2% | 2.1% |
| H3_astra_native_probs (native) | 6.1% | 70.1% | 6.0% | 12.6% | 0.9% |
| h4_codex_astra (native) | 8.5% | 52.5% | 10.1% | 10.3% | 0.8% |

## 5. Rater depth: projected width at m = 10 and m = 32 ratings per item on the same tasks

Predicted width ratio = sqrt((V_between + V_within(m)) / V_total) with V_within(m) = V_within at one rating per item divided by m. This is an extrapolation (no data exist at m = 10 or 32): the denominator for m = 32 is 3,200 cells, 316 are scored. 'm to infinity' is the floor sqrt(V_between / V_total). 'Literal two-stage' recomputes the ratio treating the two-stage bootstrap variance (which counts within-item noise twice) as the baseline.

**25-task leave-one-task-out (LOTO)**

| arm | dRPS m=10 | dRPS m=32 | dRPS m to infinity | dRPS m=32 literal two-stage | dCE m=32 | dTVD m=32 | Spearman m=32 (approx.) | Pearson m=32 (approx.) |
|---|---|---|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | 0.9921 | 0.9893 | 0.988 | 0.9895 | 0.9838 | 0.9928 | 0.9549 | 0.9835 |
| api_gpt_5_4 (ce_map) | 0.9768 | 0.9706 | 0.9678 | 0.9724 | 0.9554 | 0.9709 | 0.957 | 0.9793 |
| snap_qwen3_8b (ce_map) | 0.9885 | 0.9848 | 0.9832 | 0.9853 | 0.9745 | 0.9806 | 0.8318 | 0.9388 |
| api_gpt_4_1_cot (ce_map) | 0.9294 | 0.9118 | 0.9037 | 0.926 | 0.8882 | 0.9364 | 0.9401 | 0.9658 |
| ens_logit_avg_cemap | 0.9886 | 0.9848 | 0.9831 | 0.9853 | 0.9815 | 0.9864 | 0.9505 | 0.9686 |
| H3_astra_native_probs (native) | 0.9516 | 0.9372 | 0.9306 | 0.9448 | 0.5686 | 0.9113 | 0.9644 | 0.9135 |
| h4_codex_astra (native) | 0.9331 | 0.9134 | 0.9043 | 0.9273 | 0.7318 | 0.8694 | 0.9628 | 0.8253 |

**10 sealed test tasks**

| arm | dRPS m=10 | dRPS m=32 | dRPS m to infinity | dRPS m=32 literal two-stage | dCE m=32 | dTVD m=32 | Spearman m=32 (approx.) | Pearson m=32 (approx.) |
|---|---|---|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | 0.9945 | 0.993 | 0.9923 | 0.9931 | 0.997 | 0.9973 | 0.8849 | 0.9888 |
| api_gpt_5_4 (ce_map) | 0.9913 | 0.9885 | 0.9873 | 0.9888 | 0.9932 | 0.9908 | 0.951 | 0.9857 |
| snap_qwen3_8b (ce_map) | 0.9829 | 0.979 | 0.9772 | 0.9799 | 0.9898 | 0.9895 | 0.9739 | 0.992 |
| api_gpt_4_1_cot (ce_map) | 0.9822 | 0.9783 | 0.9766 | 0.9793 | 0.9998 | 0.9703 | 0.7825 | 0.9816 |
| ens_logit_avg_cemap | 0.9972 | 0.9964 | 0.996 | 0.9964 | 0.9986 | 0.9973 | 0.9577 | 0.9904 |
| H3_astra_native_probs (native) | 0.9773 | 0.9717 | 0.9691 | 0.9733 | 0.5859 | 0.9726 | 0.9417 | 0.9958 |
| h4_codex_astra (native) | 0.9677 | 0.9599 | 0.9563 | 0.9631 | 0.7177 | 0.9534 | 0.9526 | 0.9962 |

Spearman and Pearson projections use the rater-only plug-in within variance with a 1/m scaling approximation. Full table: `results/m_projection_N316.csv` (N=250 version: `results/m_projection_N250.csv`).

## 6. Task count: measured scaling (K <= 25) and planning projection (K > 25)

Measured part: for each K in {5, 10, 15, 20, 25}, 200 random subsets of the 25 LOTO tasks (K = 25 is the single full set), each with a one-stage task bootstrap (B = 2,000, seed 69); width is the mean over subsets. beta is the slope of log(width) on log(K). Subsets of the same 25 tasks overlap strongly near K = 25, so the measured spread near 25 is understated. The planning projection beyond K = 25 is NOT measured: it assumes width proportional to 1/sqrt(K) from the measured K = 25 width.

| arm | dRPS width K=5 | K=10 | K=15 | K=20 | K=25 | K=25 / K=10 | beta dRPS | beta dCE | beta dTVD | beta Spearman | beta Pearson |
|---|---|---|---|---|---|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | 0.01457 | 0.01359 | 0.01247 | 0.01132 | 0.01028 | 0.7563 | -0.21 | -0.1681 | -0.1931 | -0.419 | -0.496 |
| api_gpt_5_4 (ce_map) | 0.008246 | 0.006626 | 0.005831 | 0.005078 | 0.004489 | 0.6775 | -0.3685 | -0.3508 | -0.3666 | -0.4543 | -0.4581 |
| snap_qwen3_8b (ce_map) | 0.004938 | 0.004189 | 0.003836 | 0.003359 | 0.003125 | 0.746 | -0.2821 | -0.2864 | -0.3272 | -0.8148 | -0.6109 |
| api_gpt_4_1_cot (ce_map) | 0.01716 | 0.01331 | 0.01177 | 0.01021 | 0.009761 | 0.7334 | -0.357 | -0.3468 | -0.3944 | -0.2789 | -0.3222 |
| ens_logit_avg_cemap | 0.00849 | 0.007642 | 0.006958 | 0.006148 | 0.005336 | 0.6982 | -0.2732 | -0.2488 | -0.2759 | -0.4429 | -0.4867 |
| H3_astra_native_probs (native) | 0.07223 | 0.05952 | 0.05277 | 0.04608 | 0.04139 | 0.6953 | -0.3398 | -0.2936 | -0.4221 | -0.3586 | -0.9849 |
| h4_codex_astra (native) | 0.06564 | 0.05488 | 0.04908 | 0.04285 | 0.03803 | 0.693 | -0.3296 | -0.3361 | -0.4166 | -0.3496 | -1.173 |

**Planning projection (NOT measured), dRPS, effect = observed LOTO dRPS at N=316.** Width from the measured K = 25 width times sqrt(25 / K); power = P(point + 1.96 se < 0) with a normal approximation.

| arm | observed dRPS | K=35 width / power | K=50 | K=75 | measured power at K=25 |
|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | 0.004972 | 0.00869 / 0.00 | 0.00727 / 0.00 | 0.005936 / 0.00 | 0 |
| api_gpt_5_4 (ce_map) | 0.001937 | 0.003794 / 0.00 | 0.003174 / 0.00 | 0.002592 / 0.00 | 0 |
| snap_qwen3_8b (ce_map) | 0.001857 | 0.002641 / 0.00 | 0.002209 / 0.00 | 0.001804 / 0.00 | 0 |
| api_gpt_4_1_cot (ce_map) | -0.000887 | 0.00825 / 0.06 | 0.006902 / 0.07 | 0.005636 / 0.09 | 0 |
| ens_logit_avg_cemap | 0.002846 | 0.00451 / 0.00 | 0.003773 / 0.00 | 0.003081 / 0.00 | 0 |
| H3_astra_native_probs (native) | -0.03366 | 0.03498 / 0.96 | 0.02927 / 0.99 | 0.0239 / 1.00 | 1.000 |
| h4_codex_astra (native) | -0.03593 | 0.03214 / 0.99 | 0.02689 / 1.00 | 0.02196 / 1.00 | 1.000 |

**K* (RPS).** 'Halve' = width at most 0.50 of the K = 10 width. 'Grid' reads the first K in {5, 10, 15, 20, 25, 35, 50, 75} meeting the rule (kind tells whether it is measured or a planning projection). Under the 1/sqrt(K) law the width halves at K = 40 exactly. Power K at the observed effect is infinite when the observed dRPS is not below 0.

| arm | observed dRPS | beta | K half (grid) | grid kind | K half (fitted beta, continuous) | K for 80% power (1/sqrt(K), continuous) | K for 80% power (grid) |
|---|---|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | 0.004972 | -0.21 | 75 | planning_projection | 271.122 | never (effect not below 0) | none up to 75 |
| api_gpt_5_4 (ce_map) | 0.001937 | -0.3685 | 50 | planning_projection | 65.591 | never (effect not below 0) | none up to 75 |
| snap_qwen3_8b (ce_map) | 0.001857 | -0.2821 | 75 | planning_projection | 116.689 | never (effect not below 0) | none up to 75 |
| api_gpt_4_1_cot (ce_map) | -0.000887 | -0.357 | 75 | planning_projection | 69.713 | 1,547 | none up to 75 |
| ens_logit_avg_cemap | 0.002846 | -0.2732 | 50 | planning_projection | 126.420 | never (effect not below 0) | none up to 75 |
| H3_astra_native_probs (native) | -0.03366 | -0.3398 | 50 | planning_projection | 76.898 | 19.313 | 15 |
| h4_codex_astra (native) | -0.03593 | -0.3296 | 50 | planning_projection | 81.913 | 14.311 | 10 |

**Hypothetical effects** (what H3 assumed: modest ce_map gains 0.0025 to 0.005, strong frontier gains 0.025), using each arm's measured K = 25 width and the 1/sqrt(K) law. Planning numbers, not measurements.

| arm | assumed dRPS | power at K=10 | power at K=25 | K for 80% power (continuous) | K for 80% power (grid) |
|---|---|---|---|---|---|
| api_gpt_4_1 (ce_map) | -0.0025 | 0.09 | 0.16 | 215.999 | none up to 75 |
| api_gpt_4_1 (ce_map) | -0.005 | 0.23 | 0.48 | 54.000 | 75 |
| api_gpt_4_1 (ce_map) | -0.025 | 1.00 | 1.00 | 2.160 | 5 |
| api_gpt_5_4 (ce_map) | -0.0025 | 0.28 | 0.59 | 41.173 | 50 |
| api_gpt_5_4 (ce_map) | -0.005 | 0.79 | 0.99 | 10.293 | 15 |
| api_gpt_5_4 (ce_map) | -0.025 | 1.00 | 1.00 | 0.4117 | 5 |
| snap_qwen3_8b (ce_map) | -0.0025 | 0.51 | 0.88 | 19.949 | 20 |
| snap_qwen3_8b (ce_map) | -0.005 | 0.98 | 1.00 | 4.987 | 5 |
| snap_qwen3_8b (ce_map) | -0.025 | 1.00 | 1.00 | 0.1995 | 5 |
| api_gpt_4_1_cot (ce_map) | -0.0025 | 0.09 | 0.17 | 194.679 | none up to 75 |
| api_gpt_4_1_cot (ce_map) | -0.005 | 0.25 | 0.52 | 48.670 | 50 |
| api_gpt_4_1_cot (ce_map) | -0.025 | 1.00 | 1.00 | 1.947 | 5 |
| ens_logit_avg_cemap | -0.0025 | 0.21 | 0.45 | 58.173 | 75 |
| ens_logit_avg_cemap | -0.005 | 0.64 | 0.96 | 14.543 | 15 |
| ens_logit_avg_cemap | -0.025 | 1.00 | 1.00 | 0.5817 | 5 |
| H3_astra_native_probs (native) | -0.0025 | 0.04 | 0.04 | 3,500 | none up to 75 |
| H3_astra_native_probs (native) | -0.005 | 0.05 | 0.07 | 875.010 | none up to 75 |
| H3_astra_native_probs (native) | -0.025 | 0.32 | 0.66 | 35.000 | 50 |
| h4_codex_astra (native) | -0.0025 | 0.04 | 0.04 | 2,956 | none up to 75 |
| h4_codex_astra (native) | -0.005 | 0.05 | 0.07 | 738.877 | none up to 75 |
| h4_codex_astra (native) | -0.025 | 0.37 | 0.73 | 29.555 | 35 |

Full measured tables for all arms and metrics, with p10 and p90 widths: `results/k_scaling_and_power.csv`, `results/k_star.csv`.

## 7. Repeated 5x5 task CV: formulation 3 versus 4, RPS versus Pearson selection

5 repeats (seeded permutations default_rng(69 + r)) of 5 disjoint folds of 5 tasks. For each outer test fold the next fold is the validation set and the other 15 tasks are train. Formulation 4 fits and selects on the 15 train tasks (4_20: fits and selects on all 20 non-test tasks); formulation 3 fits on the 15 train tasks and selects on the 5 validation tasks. Candidates per judge: native, ce_map, pearson_map and CONST (ensemble: log pool of ce_maps and CONST). Out-of-fold losses are averaged over the 5 repeats per task; differences are paired over the 25 tasks (B = 2,000, seed 69). const_15 is CONST fitted on the 15 train tasks. 'first_beats' means the first arm has mean < 0 and CI hi < 0; otherwise tie (ties go to formulation 4).

**N316: mean out-of-fold test loss per arm, pooled over the 7 judge arms** (lower is better)

| arm (objective_formulation) | RPS | CE | TVD |
|---|---|---|---|
| rps_3 | 0.06559 | 0.8684 | 0.3294 |
| rps_4 | 0.06572 | 0.8569 | 0.3203 |
| rps_4_20 | 0.06521 | 0.8489 | 0.3215 |
| ce_3 | 0.06522 | 0.8556 | 0.3235 |
| ce_4 | 0.06576 | 0.8573 | 0.3203 |
| ce_4_20 | 0.06523 | 0.8494 | 0.3218 |
| pearson_3 | 0.1117 | 3.905 | 0.4089 |
| pearson_4 | 0.08323 | 1.651 | 0.3585 |
| pearson_4_20 | 0.07888 | 1.419 | 0.3518 |
| const_15 | 0.07389 | 0.9096 | 0.3604 |

**N316: paired differences, pooled over the 7 judge arms (mean [95% CI], verdict)**

| difference | RPS | CE | TVD |
|---|---|---|---|
| rps_3_minus_rps_4 | -0.000132 [-0.002925, 0.002352] tie | 0.01156 [-0.01297, 0.03425] tie | 0.009097 [-0.003954, 0.02116] tie |
| rps_3_minus_rps_4_20 | 0.000382 [-0.002109, 0.002607] tie | 0.01957 [0.002171, 0.03597] second_beats | 0.007855 [-0.004736, 0.01909] tie |
| ce_3_minus_ce_4 | -0.000539 [-0.002845, 0.001356] tie | -0.001667 [-0.02282, 0.0173] tie | 0.003261 [-0.006299, 0.01242] tie |
| rps_3_minus_pearson_3 | -0.04614 [-0.05889, -0.0354] first_beats | -3.036 [-3.330, -2.742] first_beats | -0.07956 [-0.09779, -0.06288] first_beats |
| rps_4_minus_pearson_4 | -0.01751 [-0.02629, -0.009854] first_beats | -0.7941 [-1.083, -0.516] first_beats | -0.03825 [-0.05599, -0.02081] first_beats |
| rps_4_20_minus_pearson_4_20 | -0.01367 [-0.02041, -0.007719] first_beats | -0.5701 [-0.8373, -0.3456] first_beats | -0.03028 [-0.04335, -0.01804] first_beats |
| rps_3_minus_const_15 | -0.008293 [-0.0146, -0.002619] first_beats | -0.0412 [-0.08325, -0.005557] first_beats | -0.03098 [-0.04888, -0.015] first_beats |
| rps_4_minus_const_15 | -0.008161 [-0.01264, -0.004237] first_beats | -0.05276 [-0.09378, -0.0156] first_beats | -0.04008 [-0.05133, -0.02874] first_beats |

**N316: per judge verdicts on RPS**

| judge | rps_3 - pearson_3 | rps_3 - rps_4 | folds picking CONST under rps_3 | folds picking CONST under rps_4 |
|---|---|---|---|---|
| api_gpt_4_1 | -0.02569 first_beats | -0.000794 tie | 14 / 25 | 1 / 25 |
| api_gpt_5_4 | -0.2124 first_beats | 0.000169 tie | 13 / 25 | 1 / 25 |
| snap_qwen3_8b | -0.07936 first_beats | 0.000141 tie | 13 / 25 | 6 / 25 |
| api_gpt_4_1_cot | -0.002249 tie | 0.000938 tie | 10 / 25 | 1 / 25 |
| H3_astra_native_probs | -0.001665 first_beats | 0.0006 tie | 0 / 25 | 0 / 25 |
| h4_codex_astra | 6.44e-05 tie | -0.000287 tie | 0 / 25 | 0 / 25 |
| ens_logit_avg_cemap | -0.001689 tie | -0.001689 tie | 17 / 25 | 0 / 25 |

**N250: mean out-of-fold test loss per arm, pooled over the 7 judge arms** (lower is better)

| arm (objective_formulation) | RPS | CE | TVD |
|---|---|---|---|
| rps_3 | 0.06196 | 0.8366 | 0.331 |
| rps_4 | 0.06243 | 0.8355 | 0.3254 |
| rps_4_20 | 0.06187 | 0.8253 | 0.3261 |
| ce_3 | 0.06252 | 0.8392 | 0.3315 |
| ce_4 | 0.06243 | 0.8357 | 0.3252 |
| ce_4_20 | 0.06195 | 0.8269 | 0.3262 |
| pearson_3 | 0.1112 | 3.958 | 0.4156 |
| pearson_4 | 0.07986 | 1.587 | 0.3637 |
| pearson_4_20 | 0.07348 | 1.253 | 0.3544 |
| const_15 | 0.0697 | 0.8836 | 0.3637 |

**N250: paired differences, pooled over the 7 judge arms (mean [95% CI], verdict)**

| difference | RPS | CE | TVD |
|---|---|---|---|
| rps_3_minus_rps_4 | -0.000469 [-0.003073, 0.001904] tie | 0.001114 [-0.02219, 0.02456] tie | 0.00559 [-0.005408, 0.01661] tie |
| rps_3_minus_rps_4_20 | 9.33e-05 [-0.002157, 0.002126] tie | 0.01134 [-0.008803, 0.03002] tie | 0.004873 [-0.00538, 0.01494] tie |
| ce_3_minus_ce_4 | 8.16e-05 [-0.002218, 0.002221] tie | 0.003516 [-0.02385, 0.02702] tie | 0.006345 [-0.003949, 0.01775] tie |
| rps_3_minus_pearson_3 | -0.04928 [-0.06095, -0.03885] first_beats | -3.122 [-3.417, -2.822] first_beats | -0.08462 [-0.103, -0.06767] first_beats |
| rps_4_minus_pearson_4 | -0.01743 [-0.02516, -0.01034] first_beats | -0.7513 [-1.018, -0.5011] first_beats | -0.03828 [-0.05519, -0.0213] first_beats |
| rps_4_20_minus_pearson_4_20 | -0.01161 [-0.01731, -0.006462] first_beats | -0.4282 [-0.6209, -0.2451] first_beats | -0.02826 [-0.0422, -0.01454] first_beats |
| rps_3_minus_const_15 | -0.007735 [-0.0134, -0.00259] first_beats | -0.04701 [-0.09761, -0.006109] first_beats | -0.03272 [-0.04795, -0.01788] first_beats |
| rps_4_minus_const_15 | -0.007266 [-0.01146, -0.003677] first_beats | -0.04812 [-0.08921, -0.01294] first_beats | -0.03831 [-0.04956, -0.02653] first_beats |

**N250: per judge verdicts on RPS**

| judge | rps_3 - pearson_3 | rps_3 - rps_4 | folds picking CONST under rps_3 | folds picking CONST under rps_4 |
|---|---|---|---|---|
| api_gpt_4_1 | -0.02715 first_beats | -0.000277 tie | 13 / 25 | 2 / 25 |
| api_gpt_5_4 | -0.2233 first_beats | -0.000633 tie | 15 / 25 | 1 / 25 |
| snap_qwen3_8b | -0.08294 first_beats | -0.001909 tie | 15 / 25 | 5 / 25 |
| api_gpt_4_1_cot | -0.00782 tie | -0.000138 tie | 12 / 25 | 0 / 25 |
| H3_astra_native_probs | -0.002192 first_beats | 0.000895 tie | 0 / 25 | 0 / 25 |
| h4_codex_astra | -0.000138 tie | 0.000179 tie | 0 / 25 | 0 / 25 |
| ens_logit_avg_cemap | -0.001402 tie | -0.001402 tie | 18 / 25 | 0 / 25 |

Everything (all comparisons, per-judge, selection counts): `results/cv_formulation.json`.

## 8. Data, pins and fetch log

- Ratings source: frozen snapshot of the public Google Sheets CSV export (read only); snapshot SHA-256 d36e497a73f4927f7f2335fd2a3793c6c6386994539a6835adc0692a99ff6c9a. Fetched 2026-12-01T19:47:42Z = 12-01-2026 11:47:42 PST. The snapshot itself is not committed; only aggregates are.
- Sheets listed: 34 (33 excluding A1, who is excluded from all analyses); fetched without error: 33. Failed: T30: HTTP Error 401: Unauthorized. T30 failed with HTTP 401 and is counted as unmeasured, not dropped.
- Denominators: 33 non-A1 sheets x 100 files = 3,300 cells; 3,200 accessible; 316 scored (9.6% of all cells, 9.9% of accessible cells). 25 accessible sheets had zero scores.
- Scored ratings per rater ID (IDs only, no names): T05: 100, T06: 16, T08: 100, T10: 53, T12: 30, V02: 1, V04: 16.

| cohort | ratings | mean raters per item | ratings by rater ID | items by number of ratings |
|---|---|---|---|---|
| N100_single_random | 100 | 1.000 | T05: 39, T08: 61 | 1 raters: 100 items |
| N200_T05_T08 | 200 | 2.000 | T05: 100, T08: 100 | 2 raters: 100 items |
| N250 | 250 | 2.500 | T05: 100, T06: 16, T08: 100, T12: 30, V02: 1, V04: 3 | 2 raters: 52 items, 3 raters: 46 items, 4 raters: 2 items |
| N251 | 251 | 2.510 | T05: 100, T06: 16, T08: 100, T10: 1, T12: 30, V02: 1, V04: 3 | 2 raters: 52 items, 3 raters: 45 items, 4 raters: 3 items |
| N316_live | 316 | 3.160 | T05: 100, T06: 16, T08: 100, T10: 53, T12: 30, V02: 1, V04: 16 | 2 raters: 24 items, 3 raters: 42 items, 4 raters: 28 items, 5 raters: 6 items |
| N100_single_T05 | 100 | 1.000 | T05: 100 | 1 raters: 100 items |
| N100_single_T08 | 100 | 1.000 | T08: 100 | 1 raters: 100 items |

All SHA-256 pins checked before the run (the script refuses to run on a mismatch):

| file | expected prefix | actual SHA-256 | ok |
|---|---|---|---|
| 69b common.py | 92e4e708ffae | 92e4e708ffae4c26... | True |
| 68 metrics.py | e3b0e986cf85 | e3b0e986cf8511e5... | True |
| 69B forecasts_all_measured.jsonl | 679ca9e3 | 679ca9e31632d83b... | True |
| 71B forecasts_api_gpt_4_1_cot.jsonl | 774bcd51 | 774bcd5164467d6c... | True |
| TTJ 27 h3_features_trainval | 2f2e6c5a | 2f2e6c5a2483e232... | True |
| TTJ 27 h3_features_test | 50ae8b64 | 50ae8b642c8920ca... | True |
| TTJ 28 h4_codex_astra | 90a9a790 | 90a9a79074e142ff... | True |
| TTJ 09 RAW_MANIFEST.json (N=251) | 26884c22 | 26884c226e5edf73... | True |

cert-judge HEAD at run time c267c027053f (PREREG pin c44586a87 is an ancestor: True); trustworthy-theorem-judges HEAD 0eacee05f3e0 (matches PREREG pin: True).

![variance and power](results/fig_variance_and_power_316.png)

Figure: `results/fig_variance_and_power_316.png`. Panel 1: dRPS CI width versus ratings per item (measured N=100, 200, 250, 251 to 316, projected m = 10, 32). Panel 2: width versus task count K (measured up to 25, dashed planning projection beyond). Panel 3: power (share of subsets with CI hi < 0 at the observed effect). `ax.grid(True)` is on every axis. After the main run the figure was re-drawn from the saved result files with one change, the panel 1 title (it said width barely moves; the measured width rose from N=250 to N=316, see section 3), so the title now reads no narrowing, measured or projected.

## 9. Deviations from the PREREG, stated plainly

- Fetch time. The PREREG header says the live readback was at 11:51:44 PST; the frozen snapshot manifest says 12-01-2026 11:47:42 PST (2026-12-01T19:47:42Z). The analysis uses the frozen snapshot (shared with experiments 72 and 73), as instructed, and no new fetch was made; the optional read-only live mode in `run_exp74.py` (`--live-fetch`) was not run. The 316-rating count matches the PREREG.
- Repository pin. The PREREG pins cert-judge HEAD c44586a8; the checkout used is a later commit that has c44586a8 as an ancestor. All pinned file SHA-256 values match.
- N100_single. The PREREG says 'random/paired single rater from T05/T08'. The main N=100 cohort is one seeded random pick (seed 69) of T05 or T08 per item; T05-only and T08-only cohorts are computed as sensitivities and are in `results/analysis_by_cohort.json`. N=100 has no two-stage interval (the rater stage is degenerate at m = 1).
- The two-stage bootstrap is reported as specified, but it counts within-item noise twice (the observed item histograms already carry rater noise, so resampling raters inside a task-bootstrap draw adds it again). The primary decomposition is therefore the exact law-of-total-variance split (unbiased for dRPS and dCE), and the predicted m = 32 ratios use it; the literal two-stage ratios are given next to them.
- H2 is judged on the analytic m = 32 projection of the 25-task dRPS CI width because no data exist at m = 32. The PREREG wording 'two-stage CI width' is read as that projection; the literal two-stage ratio is in section 5.
- K beyond 25 is not measurable with 25 tasks. Everything for K = 30 to 75 is a labelled planning projection (width proportional to 1/sqrt(K) from the measured K = 25 width); the measured subsets (K = 5..25) are never mixed with it.
- The figure has three panels (rater depth; width versus K; power versus K) rather than two, so that width and power are not on one axis. All panels have `ax.grid(True)`.
- PREREG item 3 of the research question mentions a per-judge test as in 69C; here formulations 3 and 4 are compared in pooled form over the 7 judge arms and per judge, each with 25-task paired bootstrap, in the 5x5 CV. The 69C selection candidates (native, ce_map, pearson_map, CONST) are used.
- Spearman and Pearson subset-width curves and beta values exist for the 7 representative arms only (RPS, CE, TVD for all 13 arms).
- H1, H2 and H3 are scored 'HOLDS' only if every named arm passes in every frame (LOTO and 10-task test). The tables show every arm so a reader can apply a looser rule; this is stricter than a median rule. The SUPPORTS rule uses medians over the 7 representative arms, as the PREREG words 'across the representative judges'.

## 10. Caveats and what was not checked

- Cohort-to-cohort width comparisons (section 3) mix rater depth with which ratings were added and with refitting of ce_map and CONST on each cohort's own ratings. The new N=316 ratings (mainly T10 and V04) are not a random draw of extra raters, so a wider interval at N=316 than at N=250 is not evidence that more raters widen intervals; it only shows the width is not rater-count-limited.
- The forecasts are frozen: only the evaluation side (which tasks, which raters) is resampled. Sampling variation from fitting ce_map on the training tasks, and from the judges' own sampling, is not part of the CIs. The within-item rater component therefore covers evaluation-side rater sampling only.
- For dTVD, Spearman and Pearson the within-item share is a rater-only bootstrap plug-in and is biased low (lower bound); the 70% / 30% thresholds were applied to dRPS only, where the split is exact.
- H3_astra_native_probs has exactly zero probabilities. It is scored as is with the canonical 1e-12 floor in CE, so its dCE is dominated by that floor; dRPS and dTVD are not affected in that way.
- Random subsets of 25 tasks drawn without replacement from the same 25 tasks overlap heavily as K approaches 25, so the measured width spread and power near K = 25 are optimistic, and K = 25 is a single set. The 1/sqrt(K) projections additionally assume the observed effect and variance carry over to new tasks.
- Power in section 6 is computed at the observed LOTO effect, which for several arms is positive (judge worse than CONST). Observed effects are noisy estimates; the hypothetical-effect table separates that from the PREREG's assumed effects.
- H2 is scored on its quantitative m = 3.16 to 32 width_ratio > 0.85 clause only (the earlier m = 1 to 2 to 3.16 part of the PREREG sentence is described in section 3, where the measured widths rose). H3 width-halving uses the K = 10 mean width of random 25-task subsets as the baseline, because K = 15, 20, 25 cannot be drawn from the 10 test tasks.
- The LOTO frame refits ce_map and CONST on 24 tasks per fold; the test frame fits on the train tasks only. N=100 and N=200 cohorts refit on their own ratings.
- In the CV, validation has 5 tasks (20 files; fixed 69C split at N=316: train 10 tasks / 40 files / 129 ratings [101 at N=250], validation 5 tasks / 20 files / 63 ratings [47], test 10 tasks / 40 files / 124 ratings [102]), the same small-validation setting as 69C, so formulation 3's selection is noisy by construction; ties go to formulation 4.
- Reproduction checks against earlier experiments (in `tests/test_exp74.py`): the N=250 LOTO dRPS, dCE, dTVD, Spearman and Pearson of api_gpt_4_1 native with CI match 69B to 1e-9 or better; the train-fit ens_logit_avg_cemap test RPS matches 71A to about 3e-7 (iterative ce_map fit, single-thread BLAS here).
- Not checked: the live sheets were not re-read (frozen snapshot only); T30 (HTTP 401) is unmeasured. No rater-level analysis was done and none is possible without rater rows, which are intentionally not stored.
- No model, API or Lean call was made; there is nothing to audit on that side.

## 11. Reproduction

`unset OPENAI_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY XAI_API_KEY; $HOME/.venvs/cj72/bin/python scripts/run_exp74.py` then `python3 scripts/render_results.py`. B = 2000, seed 69, 200 random task subsets per K; wall time 35 minutes on CPU; run 2026-12-01T23:23:01Z. Python 3.12.3, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2. harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5; all statistics are deterministic CPU code, no model call produced any score; cost $0.
