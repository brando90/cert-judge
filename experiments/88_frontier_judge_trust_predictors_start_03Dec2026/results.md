# 12-03-2026 — Exp 88: when can a frontier forecast be trusted?

Date: 12-03-2026, America/Los_Angeles. As of 2026-12-03T13:37:35.309831-08:00. Lane: personal-codex; host skampere1. Authoring: Codex, gpt-6-astra, configured ultra. Analysis: deterministic CPU Python, no model call. Judge forecasts: model readings, no new Lean verification, no differential testing (no DT).

**H1: SUPPORTED.** This is the literal preregistered global verdict. Fresh five-sample frontier forecasts were evaluated using task-nested reliability prediction. Missing forecast/feature comparisons preclude a fully evaluable negative global test; they do not invalidate a positive comparison that passes the registered gate. A successful selective forecast is not a semantic correctness certificate.

Passing comparisons: gpt-6.1-sol / entropy / native_main; gpt-6.1-sol / confidence / native_main. 2 of 42 planned comparisons pass the registered rule. For the first passing feature in the preregistered family order, selective-minus-all RPS is -0.02600 [-0.03993, -0.01298], CE -0.33663 [-0.52923, -0.16027], and TVD -0.10998 [-0.16875, -0.05899]; coverage is 50.35%, Holm p=0.04198. No old-pool predictor passes. Evidence is limited to the model/pool combinations named here; broad label-free correctness certification is not established.

Control caveat for gpt-6.1-sol on native_main: the fixed random-abstention mask has selective-minus-all RPS -0.00204 [-0.00425, -0.00001], CE -0.02666 [-0.05571, 0.00001], and TVD -0.00385 [-0.01064, 0.00335]. For entropy, the registered task-shuffled-target loss Spearman is -0.33378 [-0.53104, -0.07932]; the additional task-and-file shuffle gives -0.38547 [-0.62415, -0.08390]. The random control has a small nominal RPS win, and the shuffled associations are negative. These are descriptive controls, not additional H1 gates. Independent QA must assess what they imply for interpreting the conditional intervals before making certification claims.

Operational missingness was fixed before outcome scoring: Opus has 752/875 valid samples, with 78 complete-five native files across 6 complete native tasks, and 72 old files across 24 complete old tasks. The native Opus arm fails the registered minimum of 20 complete tasks. Native Astra/Sol retain all 25 tasks; their three-judge disagreement feature is unavailable there. The old-pool comparison uses the shared 24 complete tasks across all three frontier judges. Missing forecasts are operational missingness, not a scientific refutation.

Ranked probability score (RPS), cross-entropy (CE, nats) and total variation distance (TVD) are lower-is-better. RPS is expected individual-rating RPS, including empirical rater disagreement; TVD is a distribution distance, not a strictly proper individual-rating score. Every displayed interval is a 95% task-cluster percentile bootstrap, 2,000 draws, seed 880088, conditional on fitted cross-validation models and the observed rater pools. Repeats and files are not independent task samples. Bootstrap draws with zero accepted coverage have undefined selective risk and are omitted from percentile limits; finite-draw counts are retained in summary.json.

The historical E69C 10/5/10 task split is retained for the supplemental table. Primary analysis uses five outer task folds, 20 repeats, and five inner task folds; ridge alpha is selected from 0.1, 1, 10 using inner training outcomes. A training-derived median cutoff targets 50% coverage; actual held-out coverage can differ. Deployment features are label-free; fitting the loss predictor uses training-task human labels. Each rater pool is fitted and evaluated separately: old-pool cross-validation trains on other old tasks, so it is not a test of native-trained reliability transferring to the old pool.

Each frontier forecast averages five fresh probability vectors. CONST is the outer-training rating marginal with 0.5 pseudocount per class; edit_similarity_ce_map is the strong simple forecast baseline, an ordinal map fitted by CE on outer-training ratings.

Reliability features: self_consistency is the variance of five normalized expected ratings; cross_judge_disagreement is mean pairwise TVD between the three averaged forecasts; entropy is normalized forecast entropy; confidence is one minus the largest class probability; deterministic_agreement combines forecast–edit-similarity discrepancy with structural features and, for native files, measured compile/test features. edit_similarity alone is the strong simple reliability baseline. Each feature family is fitted separately to training-task RPS loss. Reported loss correlations compare fitted held-out loss predictions with realised loss, not raw feature values.

Within-task pair error is secondary: compare expected-rating order with human-mean order inside each task; opposing orders count 1, one tied order counts 0.5, both tied count 0. Lower is better. Its intervals also resample whole tasks; repeated fits do not create additional independent pairs. Baseline correlations use mean out-of-fold expected ratings; CONST can vary between held-out tasks because its training marginal changes, so its pooled correlations do not represent within-task discrimination.

## Fresh frontier forecast quality

### native_main: 100 files / 25 tasks / 316 ratings

Available input before forecast-completeness exclusions: 100 files / 25 tasks / 316 ratings. Exact included/excluded task IDs and model-specific completeness counts are retained in summary.json.

| Forecast | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman (secondary) | Pearson (secondary) | Within-task pair error (secondary) |
| --- | --- | --- | --- | --- | --- | --- |
| gpt-6-astra | 0.03880 [0.02400, 0.05407] | 0.62037 [0.41056, 0.83451] | 0.21488 [0.15936, 0.27481] | 0.62219 [0.29839, 0.80552] | 0.90494 [0.80974, 0.94154] | 0.43000 [0.35333, 0.50333] |
| gpt-6.1-sol | 0.04218 [0.02738, 0.05742] | 0.65290 [0.44806, 0.86431] | 0.24199 [0.18705, 0.30156] | 0.62629 [0.32699, 0.80531] | 0.88489 [0.75152, 0.93266] | 0.41667 [0.33000, 0.50675] |
| CONST | 0.07394 [0.04505, 0.10377] | 0.90214 [0.62870, 1.17879] | 0.36017 [0.30479, 0.42376] | -0.64675 [-0.79725, -0.32846] | -0.63053 [-0.75200, -0.48607] | 0.24333 [0.16000, 0.32667] |
| edit_similarity_ce_map | 0.07360 [0.04444, 0.10355] | 0.90061 [0.62476, 1.17700] | 0.35662 [0.30064, 0.41926] | -0.44283 [-0.65110, -0.12506] | -0.37143 [-0.50486, -0.16070] | 0.54333 [0.47333, 0.61000] |
| claude-opus-5-5 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |

Unavailable: {"claude-opus-5-5": "Fewer than 20 complete-five tasks or shared support gate failed"}

Descriptive paired all-answer differences; unadjusted 95% task-bootstrap intervals, p-val=n/a. These do not determine H1.

| Frontier minus forecast baseline (answer all) | RPS difference | CE difference | TVD difference |
| --- | --- | --- | --- |
| gpt-6-astra minus CONST | -0.03514 [-0.05580, -0.01720] | -0.28177 [-0.44602, -0.14640] | -0.14529 [-0.19843, -0.09461] |
| gpt-6-astra minus edit_similarity_ce_map | -0.03480 [-0.05562, -0.01647] | -0.28025 [-0.44607, -0.14526] | -0.14174 [-0.19475, -0.09279] |
| gpt-6.1-sol minus CONST | -0.03176 [-0.05355, -0.01144] | -0.24924 [-0.43292, -0.09514] | -0.11818 [-0.18285, -0.05693] |
| gpt-6.1-sol minus edit_similarity_ce_map | -0.03143 [-0.05338, -0.01109] | -0.24771 [-0.42951, -0.09163] | -0.11463 [-0.17818, -0.05556] |

### native_main: gpt-6-astra reliability predictors

| Predictor | Selective RPS | Selective CE | Selective TVD | RPS difference vs all | Coverage | Loss Spearman | Holm p | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| self_consistency | 0.04115 [0.02395, 0.05822] | 0.65466 [0.41555, 0.89586] | 0.22271 [0.15795, 0.29111] | 0.00235 [-0.00168, 0.00679] | 0.46300 [0.40800, 0.51400] | -0.48856 [-0.68323, -0.12886] | 1 | NOT SUPPORTED |
| cross_judge_disagreement | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | INCONCLUSIVE |
| entropy | 0.01705 [0.00620, 0.02987] | 0.33554 [0.15037, 0.55472] | 0.12180 [0.07839, 0.17342] | -0.02175 [-0.03652, -0.00832] | 0.51200 [0.35647, 0.67055] | 0.60147 [0.30591, 0.83556] | 0.11994 | NOT SUPPORTED |
| confidence | 0.01695 [0.00634, 0.02969] | 0.33402 [0.15225, 0.54939] | 0.12165 [0.07896, 0.17230] | -0.02185 [-0.03636, -0.00875] | 0.52050 [0.36250, 0.67904] | 0.56661 [0.27005, 0.81298] | 0.11994 | NOT SUPPORTED |
| deterministic_agreement | 0.02395 [0.01072, 0.04192] | 0.40344 [0.21471, 0.64939] | 0.16130 [0.11228, 0.22460] | -0.01485 [-0.02909, -0.00241] | 0.56300 [0.42297, 0.69454] | 0.32319 [-0.01182, 0.57958] | 1 | NOT SUPPORTED |
| certified_property_index | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | INCONCLUSIVE |
| edit_similarity | 0.02894 [0.01459, 0.04529] | 0.48621 [0.27234, 0.72760] | 0.16313 [0.11028, 0.22315] | -0.00986 [-0.02064, 0.00045] | 0.46200 [0.32900, 0.60450] | 0.08122 [-0.21847, 0.37379] | 1 | NOT SUPPORTED |

![Risk versus coverage](results/scored/native_main_gpt-6-astra_risk_coverage.png)

Descriptive RPS decomposition: selecting files with less observed human disagreement can lower RPS even without lowering forecast error relative to their empirical rating distributions. These components do not alter H1.

| Predictor | RPS difference vs all | Empirical-noise-floor difference | Excess-RPS difference |
| --- | --- | --- | --- |
| self_consistency | 0.00235 [-0.00168, 0.00679] | 0.00085 [-0.00124, 0.00306] | 0.00149 [-0.00070, 0.00391] |
| entropy | -0.02175 [-0.03652, -0.00832] | -0.00975 [-0.01782, -0.00265] | -0.01200 [-0.02003, -0.00483] |
| confidence | -0.02185 [-0.03636, -0.00875] | -0.00980 [-0.01753, -0.00291] | -0.01205 [-0.02003, -0.00488] |
| deterministic_agreement | -0.01485 [-0.02909, -0.00241] | -0.00921 [-0.01666, -0.00247] | -0.00564 [-0.01323, 0.00085] |
| edit_similarity | -0.00986 [-0.02064, 0.00045] | -0.00354 [-0.00978, 0.00265] | -0.00632 [-0.01183, -0.00136] |

Baselines on the same selected files (same masks as the frontier row):

| Selection predictor / forecast baseline | Selective RPS | Selective CE | Selective TVD | Frontier minus baseline RPS | CE | TVD |
| --- | --- | --- | --- | --- | --- | --- |
| self_consistency / CONST | 0.07648 [0.04548, 0.10671] | 0.93249 [0.64384, 1.22316] | 0.36912 [0.31224, 0.43312] | -0.03534 [-0.05360, -0.01802] | -0.27783 [-0.40701, -0.16550] | -0.14641 [-0.19326, -0.09966] |
| self_consistency / edit_similarity_ce_map | 0.07598 [0.04506, 0.10667] | 0.93046 [0.63762, 1.22556] | 0.36462 [0.30641, 0.42847] | -0.03484 [-0.05332, -0.01710] | -0.27579 [-0.40191, -0.16111] | -0.14191 [-0.18915, -0.09580] |
| entropy / CONST | 0.03436 [0.02374, 0.05198] | 0.51244 [0.39992, 0.65572] | 0.27144 [0.25112, 0.29395] | -0.01731 [-0.03434, -0.00608] | -0.17689 [-0.30873, -0.05371] | -0.14964 [-0.20737, -0.08431] |
| entropy / edit_similarity_ce_map | 0.03329 [0.02227, 0.05105] | 0.50484 [0.38803, 0.65395] | 0.26495 [0.24383, 0.28838] | -0.01625 [-0.03320, -0.00521] | -0.16930 [-0.30217, -0.04565] | -0.14315 [-0.20080, -0.07792] |
| confidence / CONST | 0.03886 [0.02440, 0.06425] | 0.54433 [0.40966, 0.73052] | 0.27945 [0.25698, 0.31022] | -0.02191 [-0.04647, -0.00765] | -0.21030 [-0.38242, -0.07476] | -0.15781 [-0.21667, -0.09253] |
| confidence / edit_similarity_ce_map | 0.03780 [0.02313, 0.06302] | 0.53771 [0.39790, 0.72823] | 0.27312 [0.24928, 0.30347] | -0.02086 [-0.04519, -0.00669] | -0.20368 [-0.38100, -0.06524] | -0.15147 [-0.20894, -0.08725] |
| deterministic_agreement / CONST | 0.03731 [0.02608, 0.05247] | 0.56728 [0.41653, 0.76678] | 0.30910 [0.27787, 0.35193] | -0.01336 [-0.02208, -0.00554] | -0.16385 [-0.26907, -0.06175] | -0.14780 [-0.19198, -0.10166] |
| deterministic_agreement / edit_similarity_ce_map | 0.03677 [0.02521, 0.05224] | 0.56159 [0.41300, 0.75904] | 0.30593 [0.27459, 0.34864] | -0.01283 [-0.02175, -0.00509] | -0.15815 [-0.26164, -0.05541] | -0.14463 [-0.18734, -0.10103] |
| edit_similarity / CONST | 0.05003 [0.03289, 0.07150] | 0.67396 [0.49803, 0.88538] | 0.30474 [0.27524, 0.34721] | -0.02109 [-0.03625, -0.01067] | -0.18775 [-0.34035, -0.06232] | -0.14160 [-0.19797, -0.08543] |
| edit_similarity / edit_similarity_ce_map | 0.04870 [0.03098, 0.07092] | 0.66134 [0.47876, 0.88030] | 0.29423 [0.26329, 0.33793] | -0.01976 [-0.03538, -0.00926] | -0.17513 [-0.32701, -0.05340] | -0.13110 [-0.18369, -0.07758] |

Mean within-file five-repeat expected-rating SD: 0.042926 on the 0–5 rating scale. Empirical-noise-subtracted RPS: 0.017521. Mean bias (judge minus human): -0.017451; judge mean 4.534216, human mean 4.551667; mean absolute error 0.240229.

The registered task-block shuffle preserves file position within each block. The additional task-and-file shuffle also permutes positions within each received block (seed 880091), while preserving task-level outcome multisets. Both refit once, are descriptive controls, and do not alter H1; one permutation is not a full randomization test.

| Predictor | Shuffled-target Spearman (secondary) | True-target Spearman after shuffle (secondary) | Task-and-file shuffled-target Spearman (secondary) | Within-task rank-error Spearman (secondary) |
| --- | --- | --- | --- | --- |
| self_consistency | -0.11574 [-0.39328, 0.17633] | 0.13300 [-0.21652, 0.47201] | -0.39887 [-0.61636, -0.08491] | 0.24272 [-0.10957, 0.58126] |
| entropy | -0.23812 [-0.49230, 0.05945] | 0.47232 [0.16548, 0.70179] | -0.34486 [-0.60128, -0.02040] | -0.21919 [-0.47719, 0.06317] |
| confidence | -0.06068 [-0.35338, 0.24526] | 0.61048 [0.34152, 0.79660] | -0.34856 [-0.60481, -0.03222] | -0.19544 [-0.46863, 0.10024] |
| deterministic_agreement | 0.09138 [-0.12563, 0.31549] | 0.00152 [-0.30319, 0.27788] | -0.25869 [-0.43537, -0.05971] | -0.28050 [-0.49985, -0.01136] |
| edit_similarity | -0.34094 [-0.55454, -0.06713] | -0.16478 [-0.44365, 0.15541] | -0.14750 [-0.37123, 0.12212] | 0.05366 [-0.17236, 0.26919] |

| Control | RPS | CE | TVD | RPS difference vs all | Coverage |
| --- | --- | --- | --- | --- | --- |
| random_abstention | 0.03643 [0.02248, 0.05070] | 0.59205 [0.39000, 0.79954] | 0.21080 [0.15590, 0.26900] | -0.00237 [-0.00457, -0.00036] | 0.48900 |
| per_task_mean_oracle | 0.00563 [0.00142, 0.01058] | 0.13789 [0.07797, 0.20920] | 0.09908 [0.06831, 0.13596] | -0.03317 [-0.04876, -0.01823] | 0.48000 |
| CONST (answer all) | 0.07394 [0.04505, 0.10377] | 0.90214 [0.62870, 1.17879] | 0.36017 [0.30479, 0.42376] | reference | 1.00000 |
| edit_similarity_ce_map (answer all) | 0.07360 [0.04444, 0.10355] | 0.90061 [0.62476, 1.17700] | 0.35662 [0.30064, 0.41926] | reference | 1.00000 |

The per-task-mean oracle sees held-out losses and is nondeployable. Random abstention is a fixed seeded control. Shuffled task-block loss controls, within-task ranking-error associations, selective CONST and edit-similarity baseline scores are fully retained in summary.json.

Historical sealed supplemental check (cannot override H1):

| Predictor | Sealed selective RPS | CE | TVD | RPS difference vs all | Coverage |
| --- | --- | --- | --- | --- | --- |
| self_consistency | 0.00627 [0.00065, 0.01661] | 0.15496 [0.05582, 0.33403] | 0.07702 [0.05417, 0.11872] | -0.01859 [-0.03841, -0.00184] | 0.47500 |
| self_consistency / CONST | 0.03526 [0.03372, 0.03813] | 0.50373 [0.47000, 0.56696] | 0.35307 [0.31548, 0.37500] | same selection mask | 0.47500 |
| self_consistency / edit_similarity_ce_map | 0.03391 [0.02991, 0.03784] | 0.49371 [0.44501, 0.55511] | 0.34540 [0.30149, 0.38119] | same selection mask | 0.47500 |
| entropy | 0.00685 [0.00085, 0.01840] | 0.16437 [0.06353, 0.35559] | 0.08421 [0.06124, 0.12732] | -0.01802 [-0.03693, -0.00217] | 0.67500 |
| entropy / CONST | 0.03542 [0.03372, 0.03872] | 0.50730 [0.47000, 0.57986] | 0.35185 [0.30988, 0.37500] | same selection mask | 0.67500 |
| entropy / edit_similarity_ce_map | 0.03416 [0.03103, 0.03818] | 0.49818 [0.45422, 0.57140] | 0.34507 [0.30127, 0.37922] | same selection mask | 0.67500 |
| confidence | 0.00700 [0.00077, 0.01941] | 0.16595 [0.06103, 0.36719] | 0.08299 [0.05903, 0.12829] | -0.01786 [-0.03635, -0.00217] | 0.65000 |
| confidence / CONST | 0.03548 [0.03372, 0.03905] | 0.50874 [0.47000, 0.58720] | 0.35096 [0.30556, 0.37500] | same selection mask | 0.65000 |
| confidence / edit_similarity_ce_map | 0.03384 [0.03057, 0.03793] | 0.49637 [0.45021, 0.57301] | 0.34218 [0.29368, 0.37633] | same selection mask | 0.65000 |
| deterministic_agreement | 0.02009 [0.00285, 0.04903] | 0.32222 [0.09902, 0.70109] | 0.15099 [0.07583, 0.25614] | -0.00478 [-0.02405, 0.00697] | 0.70000 |
| deterministic_agreement / CONST | 0.04042 [0.03372, 0.05363] | 0.57007 [0.47000, 0.76098] | 0.37689 [0.35417, 0.40029] | same selection mask | 0.70000 |
| deterministic_agreement / edit_similarity_ce_map | 0.03908 [0.03073, 0.05270] | 0.55848 [0.44782, 0.74949] | 0.36998 [0.34971, 0.39257] | same selection mask | 0.70000 |
| edit_similarity | 0.01082 [0.00089, 0.02852] | 0.22039 [0.06398, 0.48320] | 0.09725 [0.06162, 0.15896] | -0.01405 [-0.03270, -0.00042] | 0.42500 |
| edit_similarity / CONST | 0.03691 [0.03372, 0.04298] | 0.54001 [0.47000, 0.67345] | 0.34559 [0.30278, 0.37500] | same selection mask | 0.42500 |
| edit_similarity / edit_similarity_ce_map | 0.03238 [0.02763, 0.04033] | 0.50203 [0.42028, 0.64831] | 0.32066 [0.28379, 0.35575] | same selection mask | 0.42500 |

### native_main: gpt-6.1-sol reliability predictors

| Predictor | Selective RPS | Selective CE | Selective TVD | RPS difference vs all | Coverage | Loss Spearman | Holm p | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| self_consistency | 0.03786 [0.02151, 0.05545] | 0.60513 [0.38333, 0.84545] | 0.21295 [0.15904, 0.27079] | -0.00431 [-0.01206, 0.00258] | 0.47950 [0.41300, 0.53801] | -0.28023 [-0.48526, 0.00172] | 1 | NOT SUPPORTED |
| cross_judge_disagreement | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | INCONCLUSIVE |
| entropy | 0.01618 [0.00643, 0.02819] | 0.31627 [0.16156, 0.50269] | 0.13201 [0.09593, 0.17402] | -0.02600 [-0.03993, -0.01298] | 0.50350 [0.34100, 0.66500] | 0.66772 [0.42293, 0.84981] | 0.041979 | SUPPORTED |
| confidence | 0.01634 [0.00670, 0.02793] | 0.31930 [0.16760, 0.50339] | 0.13184 [0.09580, 0.17413] | -0.02584 [-0.04014, -0.01258] | 0.50450 [0.34500, 0.66355] | 0.62840 [0.37944, 0.82610] | 0.041979 | SUPPORTED |
| deterministic_agreement | 0.02565 [0.01242, 0.04363] | 0.42592 [0.24715, 0.66702] | 0.18478 [0.13689, 0.24515] | -0.01653 [-0.03021, -0.00398] | 0.53700 [0.40049, 0.65901] | 0.38731 [0.07289, 0.61634] | 1 | NOT SUPPORTED |
| certified_property_index | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | INCONCLUSIVE |
| edit_similarity | 0.02921 [0.01480, 0.04561] | 0.48223 [0.28193, 0.70865] | 0.17345 [0.12543, 0.22473] | -0.01297 [-0.02371, -0.00264] | 0.46300 [0.32547, 0.60702] | 0.20286 [-0.13821, 0.49219] | 1 | NOT SUPPORTED |

![Risk versus coverage](results/scored/native_main_gpt-6.1-sol_risk_coverage.png)

Descriptive RPS decomposition: selecting files with less observed human disagreement can lower RPS even without lowering forecast error relative to their empirical rating distributions. These components do not alter H1.

| Predictor | RPS difference vs all | Empirical-noise-floor difference | Excess-RPS difference |
| --- | --- | --- | --- |
| self_consistency | -0.00431 [-0.01206, 0.00258] | 0.00021 [-0.00349, 0.00325] | -0.00452 [-0.01145, 0.00116] |
| entropy | -0.02600 [-0.03993, -0.01298] | -0.01063 [-0.01840, -0.00378] | -0.01537 [-0.02430, -0.00737] |
| confidence | -0.02584 [-0.04014, -0.01258] | -0.01022 [-0.01784, -0.00342] | -0.01562 [-0.02497, -0.00749] |
| deterministic_agreement | -0.01653 [-0.03021, -0.00398] | -0.00918 [-0.01655, -0.00259] | -0.00735 [-0.01547, 0.00024] |
| edit_similarity | -0.01297 [-0.02371, -0.00264] | -0.00301 [-0.00982, 0.00368] | -0.00996 [-0.01754, -0.00357] |

Baselines on the same selected files (same masks as the frontier row):

| Selection predictor / forecast baseline | Selective RPS | Selective CE | Selective TVD | Frontier minus baseline RPS | CE | TVD |
| --- | --- | --- | --- | --- | --- | --- |
| self_consistency / CONST | 0.07239 [0.03984, 0.10855] | 0.89071 [0.58909, 1.20451] | 0.35512 [0.29417, 0.42202] | -0.03452 [-0.06006, -0.01316] | -0.28558 [-0.46148, -0.14539] | -0.14217 [-0.19504, -0.09382] |
| self_consistency / edit_similarity_ce_map | 0.07177 [0.03902, 0.10830] | 0.88839 [0.57983, 1.20831] | 0.34991 [0.28782, 0.41717] | -0.03391 [-0.05955, -0.01229] | -0.28327 [-0.46515, -0.13749] | -0.13697 [-0.18985, -0.08936] |
| entropy / CONST | 0.04508 [0.02499, 0.08019] | 0.58596 [0.41668, 0.83214] | 0.29476 [0.26194, 0.34430] | -0.02890 [-0.06324, -0.00954] | -0.26969 [-0.48727, -0.12314] | -0.16275 [-0.22481, -0.10275] |
| entropy / edit_similarity_ce_map | 0.04393 [0.02351, 0.07922] | 0.57944 [0.40301, 0.83645] | 0.28795 [0.25401, 0.33676] | -0.02775 [-0.06160, -0.00834] | -0.26317 [-0.48832, -0.11114] | -0.15594 [-0.21831, -0.09544] |
| confidence / CONST | 0.04878 [0.02547, 0.08731] | 0.62281 [0.42200, 0.91266] | 0.30325 [0.26120, 0.36809] | -0.03245 [-0.06958, -0.01022] | -0.30351 [-0.55921, -0.13183] | -0.17140 [-0.24427, -0.10556] |
| confidence / edit_similarity_ce_map | 0.04766 [0.02391, 0.08642] | 0.61646 [0.40985, 0.91361] | 0.29654 [0.25381, 0.36073] | -0.03132 [-0.06838, -0.00886] | -0.29716 [-0.56051, -0.12047] | -0.16469 [-0.23757, -0.09809] |
| deterministic_agreement / CONST | 0.03769 [0.02581, 0.05356] | 0.56959 [0.41463, 0.77329] | 0.30959 [0.27619, 0.35445] | -0.01204 [-0.02079, -0.00408] | -0.14368 [-0.23985, -0.04844] | -0.12481 [-0.16630, -0.07977] |
| deterministic_agreement / edit_similarity_ce_map | 0.03709 [0.02507, 0.05311] | 0.56338 [0.41063, 0.76497] | 0.30595 [0.27228, 0.34944] | -0.01144 [-0.02029, -0.00343] | -0.13746 [-0.23376, -0.04073] | -0.12118 [-0.16332, -0.07657] |
| edit_similarity / CONST | 0.04770 [0.03118, 0.06837] | 0.66555 [0.48666, 0.88357] | 0.30227 [0.26896, 0.34879] | -0.01849 [-0.03520, -0.00715] | -0.18332 [-0.35326, -0.05462] | -0.12882 [-0.18987, -0.07175] |
| edit_similarity / edit_similarity_ce_map | 0.04636 [0.02913, 0.06776] | 0.65209 [0.46708, 0.87544] | 0.29180 [0.25819, 0.33977] | -0.01715 [-0.03427, -0.00583] | -0.16985 [-0.33957, -0.04134] | -0.11835 [-0.17767, -0.06448] |

Mean within-file five-repeat expected-rating SD: 0.058730 on the 0–5 rating scale. Empirical-noise-subtracted RPS: 0.020900. Mean bias (judge minus human): -0.105107; judge mean 4.446560, human mean 4.551667; mean absolute error 0.276245.

The registered task-block shuffle preserves file position within each block. The additional task-and-file shuffle also permutes positions within each received block (seed 880091), while preserving task-level outcome multisets. Both refit once, are descriptive controls, and do not alter H1; one permutation is not a full randomization test.

| Predictor | Shuffled-target Spearman (secondary) | True-target Spearman after shuffle (secondary) | Task-and-file shuffled-target Spearman (secondary) | Within-task rank-error Spearman (secondary) |
| --- | --- | --- | --- | --- |
| self_consistency | -0.11197 [-0.37371, 0.19365] | -0.29787 [-0.55590, -0.01535] | -0.45912 [-0.64615, -0.17829] | 0.09515 [-0.26564, 0.42568] |
| entropy | -0.33378 [-0.53104, -0.07932] | -0.28933 [-0.51072, -0.00708] | -0.38547 [-0.62415, -0.08390] | -0.36261 [-0.57763, -0.10380] |
| confidence | -0.29413 [-0.51485, -0.02355] | -0.27841 [-0.52256, -0.00611] | -0.37006 [-0.60075, -0.06234] | -0.33693 [-0.55820, -0.07352] |
| deterministic_agreement | 0.14935 [-0.07268, 0.35745] | 0.17573 [-0.13955, 0.44576] | -0.19786 [-0.41386, 0.05088] | -0.31998 [-0.52139, -0.05527] |
| edit_similarity | -0.30639 [-0.51980, -0.04030] | -0.07554 [-0.38235, 0.24655] | -0.19351 [-0.39983, 0.07607] | -0.06642 [-0.29692, 0.16083] |

| Control | RPS | CE | TVD | RPS difference vs all | Coverage |
| --- | --- | --- | --- | --- | --- |
| random_abstention | 0.04014 [0.02616, 0.05509] | 0.62624 [0.43318, 0.83178] | 0.23814 [0.18374, 0.29963] | -0.00204 [-0.00425, -0.00001] | 0.48900 |
| per_task_mean_oracle | 0.00991 [0.00490, 0.01534] | 0.19885 [0.13265, 0.27048] | 0.13633 [0.10304, 0.17225] | -0.03227 [-0.04780, -0.01779] | 0.48000 |
| CONST (answer all) | 0.07394 [0.04505, 0.10377] | 0.90214 [0.62870, 1.17879] | 0.36017 [0.30479, 0.42376] | reference | 1.00000 |
| edit_similarity_ce_map (answer all) | 0.07360 [0.04444, 0.10355] | 0.90061 [0.62476, 1.17700] | 0.35662 [0.30064, 0.41926] | reference | 1.00000 |

The per-task-mean oracle sees held-out losses and is nondeployable. Random abstention is a fixed seeded control. Shuffled task-block loss controls, within-task ranking-error associations, selective CONST and edit-similarity baseline scores are fully retained in summary.json.

Historical sealed supplemental check (cannot override H1):

| Predictor | Sealed selective RPS | CE | TVD | RPS difference vs all | Coverage |
| --- | --- | --- | --- | --- | --- |
| self_consistency | 0.01712 [0.00480, 0.03385] | 0.30151 [0.13550, 0.52637] | 0.14537 [0.09739, 0.20767] | -0.01624 [-0.03045, -0.00313] | 0.70000 |
| self_consistency / CONST | 0.03833 [0.03372, 0.04483] | 0.57136 [0.47000, 0.71417] | 0.34970 [0.30977, 0.37500] | same selection mask | 0.70000 |
| self_consistency / edit_similarity_ce_map | 0.03656 [0.03130, 0.04347] | 0.55628 [0.45754, 0.69754] | 0.33956 [0.29754, 0.37425] | same selection mask | 0.70000 |
| entropy | 0.00571 [0.00167, 0.01287] | 0.15463 [0.08770, 0.26751] | 0.09897 [0.08017, 0.12341] | -0.02765 [-0.04981, -0.00850] | 0.62500 |
| entropy / CONST | 0.03489 [0.03372, 0.03705] | 0.49564 [0.47000, 0.54324] | 0.35833 [0.32870, 0.37500] | same selection mask | 0.62500 |
| entropy / edit_similarity_ce_map | 0.03312 [0.03026, 0.03630] | 0.48247 [0.44893, 0.53246] | 0.34905 [0.31416, 0.37680] | same selection mask | 0.62500 |
| confidence | 0.00571 [0.00167, 0.01287] | 0.15463 [0.08770, 0.26751] | 0.09897 [0.08017, 0.12341] | -0.02765 [-0.04981, -0.00850] | 0.62500 |
| confidence / CONST | 0.03489 [0.03372, 0.03705] | 0.49564 [0.47000, 0.54324] | 0.35833 [0.32870, 0.37500] | same selection mask | 0.62500 |
| confidence / edit_similarity_ce_map | 0.03312 [0.03026, 0.03630] | 0.48247 [0.44893, 0.53246] | 0.34905 [0.31416, 0.37680] | same selection mask | 0.62500 |
| deterministic_agreement | 0.02468 [0.00623, 0.05153] | 0.37952 [0.14083, 0.72620] | 0.20596 [0.11779, 0.32023] | -0.00869 [-0.02494, 0.00348] | 0.75000 |
| deterministic_agreement / CONST | 0.03997 [0.03372, 0.05226] | 0.56340 [0.47000, 0.74091] | 0.37677 [0.35484, 0.39877] | same selection mask | 0.75000 |
| deterministic_agreement / edit_similarity_ce_map | 0.03909 [0.03104, 0.05170] | 0.55594 [0.45075, 0.73399] | 0.37236 [0.35145, 0.39403] | same selection mask | 0.75000 |
| edit_similarity | 0.01146 [0.00168, 0.02808] | 0.23575 [0.09222, 0.46119] | 0.11878 [0.08774, 0.16273] | -0.02190 [-0.04315, -0.00429] | 0.42500 |
| edit_similarity / CONST | 0.03691 [0.03372, 0.04298] | 0.54001 [0.47000, 0.67345] | 0.34559 [0.30278, 0.37500] | same selection mask | 0.42500 |
| edit_similarity / edit_similarity_ce_map | 0.03238 [0.02763, 0.04033] | 0.50203 [0.42028, 0.64831] | 0.32066 [0.28379, 0.35575] | same selection mask | 0.42500 |

### old_fresh: 72 files / 24 tasks / 186 ratings

Available input before forecast-completeness exclusions: 75 files / 25 tasks / 195 ratings. Exact included/excluded task IDs and model-specific completeness counts are retained in summary.json.

| Forecast | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman (secondary) | Pearson (secondary) | Within-task pair error (secondary) |
| --- | --- | --- | --- | --- | --- | --- |
| gpt-6-astra | 0.16500 [0.11881, 0.21861] | 2.13630 [1.69490, 2.61588] | 0.53474 [0.43723, 0.63652] | 0.67180 [0.38398, 0.86675] | 0.69564 [0.39212, 0.88422] | 0.32639 [0.22917, 0.43750] |
| claude-opus-5-5 | 0.12584 [0.09916, 0.15774] | 1.48936 [1.26451, 1.75494] | 0.48570 [0.42311, 0.55499] | 0.65524 [0.35516, 0.84884] | 0.73949 [0.57172, 0.84914] | 0.36806 [0.27083, 0.46528] |
| gpt-6.1-sol | 0.14889 [0.11427, 0.18366] | 2.00488 [1.62782, 2.41455] | 0.52513 [0.43738, 0.61305] | 0.75133 [0.52300, 0.88835] | 0.78339 [0.58881, 0.90050] | 0.35417 [0.25000, 0.46528] |
| CONST | 0.18526 [0.15502, 0.21775] | 1.86344 [1.76252, 1.97496] | 0.68071 [0.63941, 0.72230] | -0.83328 [-0.90835, -0.66404] | -0.83683 [-0.90774, -0.72714] | 0.31250 [0.23611, 0.38889] |
| edit_similarity_ce_map | 0.18272 [0.15474, 0.21197] | 1.85014 [1.75317, 1.95052] | 0.67744 [0.63590, 0.71670] | -0.19206 [-0.41643, 0.05701] | -0.17503 [-0.38942, 0.04625] | 0.52083 [0.40972, 0.62500] |

Descriptive paired all-answer differences; unadjusted 95% task-bootstrap intervals, p-val=n/a. These do not determine H1.

| Frontier minus forecast baseline (answer all) | RPS difference | CE difference | TVD difference |
| --- | --- | --- | --- |
| gpt-6-astra minus CONST | -0.02026 [-0.08372, 0.04256] | 0.27286 [-0.23113, 0.80847] | -0.14597 [-0.26514, -0.03130] |
| gpt-6-astra minus edit_similarity_ce_map | -0.01772 [-0.07857, 0.04276] | 0.28616 [-0.21057, 0.81984] | -0.14269 [-0.26137, -0.02866] |
| claude-opus-5-5 minus CONST | -0.05943 [-0.10793, -0.00834] | -0.37408 [-0.67797, -0.03981] | -0.19501 [-0.28298, -0.10238] |
| claude-opus-5-5 minus edit_similarity_ce_map | -0.05689 [-0.10294, -0.00757] | -0.36078 [-0.65359, -0.03876] | -0.19173 [-0.27729, -0.10137] |
| gpt-6.1-sol minus CONST | -0.03637 [-0.09206, 0.01872] | 0.14144 [-0.31741, 0.62201] | -0.15558 [-0.27071, -0.04361] |
| gpt-6.1-sol minus edit_similarity_ce_map | -0.03383 [-0.08644, 0.01829] | 0.15474 [-0.29329, 0.62249] | -0.15230 [-0.26710, -0.04117] |

### old_fresh: gpt-6-astra reliability predictors

| Predictor | Selective RPS | Selective CE | Selective TVD | RPS difference vs all | Coverage | Loss Spearman | Holm p | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| self_consistency | 0.15868 [0.11666, 0.20438] | 2.14003 [1.67286, 2.64062] | 0.53332 [0.43370, 0.63270] | -0.00632 [-0.02161, 0.00606] | 0.73056 [0.66734, 0.78474] | -0.57219 [-0.71373, -0.32918] | 1 | NOT SUPPORTED |
| cross_judge_disagreement | 0.11932 [0.07886, 0.16657] | 1.72276 [1.21706, 2.31928] | 0.45276 [0.33908, 0.57287] | -0.04569 [-0.10294, -0.00427] | 0.47639 [0.32358, 0.63057] | 0.29159 [-0.01744, 0.55269] | 1 | NOT SUPPORTED |
| entropy | 0.13309 [0.08906, 0.18030] | 2.00262 [1.41132, 2.62775] | 0.50148 [0.37294, 0.63860] | -0.03191 [-0.07770, 0.00816] | 0.51042 [0.36458, 0.65905] | -0.00469 [-0.30061, 0.28071] | 1 | NOT SUPPORTED |
| confidence | 0.17225 [0.13138, 0.21505] | 2.31031 [1.86083, 2.78754] | 0.56991 [0.47349, 0.66344] | 0.00724 [-0.01292, 0.02213] | 0.63472 [0.56250, 0.69793] | -0.73246 [-0.80949, -0.57765] | 1 | NOT SUPPORTED |
| deterministic_agreement | 0.15327 [0.08573, 0.24666] | 1.81653 [1.34025, 2.31824] | 0.46483 [0.35212, 0.58488] | -0.01174 [-0.05014, 0.03301] | 0.49097 [0.36873, 0.61668] | 0.08483 [-0.22479, 0.37750] | 1 | NOT SUPPORTED |
| certified_property_index | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | INCONCLUSIVE |
| edit_similarity | 0.13997 [0.09829, 0.18962] | 1.90311 [1.42711, 2.47585] | 0.47937 [0.38483, 0.59344] | -0.02503 [-0.06377, 0.01477] | 0.45764 [0.29859, 0.62155] | -0.03348 [-0.31789, 0.26752] | 1 | NOT SUPPORTED |

![Risk versus coverage](results/scored/old_fresh_gpt-6-astra_risk_coverage.png)

Descriptive RPS decomposition: selecting files with less observed human disagreement can lower RPS even without lowering forecast error relative to their empirical rating distributions. These components do not alter H1.

| Predictor | RPS difference vs all | Empirical-noise-floor difference | Excess-RPS difference |
| --- | --- | --- | --- |
| self_consistency | -0.00632 [-0.02161, 0.00606] | 0.00082 [-0.00078, 0.00256] | -0.00714 [-0.02321, 0.00548] |
| cross_judge_disagreement | -0.04569 [-0.10294, -0.00427] | -0.00306 [-0.01162, 0.00334] | -0.04263 [-0.09921, -0.00182] |
| entropy | -0.03191 [-0.07770, 0.00816] | -0.00029 [-0.00734, 0.00730] | -0.03162 [-0.07912, 0.00653] |
| confidence | 0.00724 [-0.01292, 0.02213] | 0.00195 [-0.00091, 0.00494] | 0.00529 [-0.01586, 0.02050] |
| deterministic_agreement | -0.01174 [-0.05014, 0.03301] | -0.00326 [-0.00966, 0.00363] | -0.00848 [-0.04750, 0.03965] |
| edit_similarity | -0.02503 [-0.06377, 0.01477] | 0.00663 [0.00040, 0.01486] | -0.03166 [-0.07041, 0.00604] |

Baselines on the same selected files (same masks as the frontier row):

| Selection predictor / forecast baseline | Selective RPS | Selective CE | Selective TVD | Frontier minus baseline RPS | CE | TVD |
| --- | --- | --- | --- | --- | --- | --- |
| self_consistency / CONST | 0.18246 [0.15356, 0.21684] | 1.85676 [1.75920, 1.97282] | 0.67840 [0.63509, 0.72279] | -0.02378 [-0.08718, 0.03725] | 0.28327 [-0.25063, 0.84048] | -0.14508 [-0.26788, -0.02771] |
| self_consistency / edit_similarity_ce_map | 0.18101 [0.15392, 0.21201] | 1.84838 [1.75971, 1.94844] | 0.67657 [0.63302, 0.71933] | -0.02233 [-0.08274, 0.03641] | 0.29165 [-0.23435, 0.83730] | -0.14326 [-0.26560, -0.02509] |
| cross_judge_disagreement / CONST | 0.19832 [0.16078, 0.24039] | 1.91934 [1.78347, 2.06945] | 0.70568 [0.66475, 0.74940] | -0.07900 [-0.15141, -0.00920] | -0.19658 [-0.79781, 0.46696] | -0.25292 [-0.38550, -0.12252] |
| cross_judge_disagreement / edit_similarity_ce_map | 0.19923 [0.16480, 0.23723] | 1.92327 [1.79765, 2.05715] | 0.70660 [0.66696, 0.74637] | -0.07991 [-0.14754, -0.01308] | -0.20051 [-0.78760, 0.45624] | -0.25384 [-0.38451, -0.12602] |
| entropy / CONST | 0.20765 [0.16475, 0.25364] | 1.93971 [1.79638, 2.09387] | 0.69616 [0.63069, 0.75665] | -0.07455 [-0.15811, 0.01150] | 0.06291 [-0.66314, 0.80160] | -0.19468 [-0.37464, -0.02166] |
| entropy / edit_similarity_ce_map | 0.20055 [0.16025, 0.24245] | 1.90627 [1.77263, 2.05064] | 0.68753 [0.62333, 0.74806] | -0.06746 [-0.14881, 0.01502] | 0.09636 [-0.62158, 0.82248] | -0.18605 [-0.36583, -0.01541] |
| confidence / CONST | 0.17900 [0.15101, 0.21076] | 1.83857 [1.74953, 1.94455] | 0.67089 [0.62954, 0.70912] | -0.00675 [-0.06771, 0.04968] | 0.47174 [-0.04785, 1.00139] | -0.10098 [-0.22023, 0.00973] |
| confidence / edit_similarity_ce_map | 0.17588 [0.15047, 0.20467] | 1.82221 [1.73868, 1.91728] | 0.66659 [0.62480, 0.70414] | -0.00364 [-0.06184, 0.05052] | 0.48810 [-0.02339, 1.00800] | -0.09669 [-0.21331, 0.01185] |
| deterministic_agreement / CONST | 0.19738 [0.15695, 0.23695] | 1.90412 [1.77500, 2.03347] | 0.69469 [0.63125, 0.75384] | -0.04411 [-0.12570, 0.04278] | -0.08759 [-0.62468, 0.46588] | -0.22986 [-0.37365, -0.09417] |
| deterministic_agreement / edit_similarity_ce_map | 0.19159 [0.15529, 0.22658] | 1.87559 [1.76206, 1.99307] | 0.68815 [0.62768, 0.74623] | -0.03832 [-0.11781, 0.04707] | -0.05907 [-0.59609, 0.48748] | -0.22333 [-0.36514, -0.08797] |
| edit_similarity / CONST | 0.17326 [0.13993, 0.21119] | 1.82806 [1.70191, 1.97424] | 0.65051 [0.59883, 0.70259] | -0.03329 [-0.09568, 0.03330] | 0.07505 [-0.46993, 0.72948] | -0.17114 [-0.29627, -0.03404] |
| edit_similarity / edit_similarity_ce_map | 0.17398 [0.14301, 0.21019] | 1.82922 [1.70822, 1.96807] | 0.65036 [0.59755, 0.70021] | -0.03401 [-0.09512, 0.03223] | 0.07389 [-0.47198, 0.72787] | -0.17099 [-0.29683, -0.02994] |

Mean within-file five-repeat expected-rating SD: 0.116020 on the 0–5 rating scale. Empirical-noise-subtracted RPS: 0.119478. Mean bias (judge minus human): 0.285654; judge mean 2.947691, human mean 2.662037; mean absolute error 0.865589.

The registered task-block shuffle preserves file position within each block. The additional task-and-file shuffle also permutes positions within each received block (seed 880091), while preserving task-level outcome multisets. Both refit once, are descriptive controls, and do not alter H1; one permutation is not a full randomization test.

| Predictor | Shuffled-target Spearman (secondary) | True-target Spearman after shuffle (secondary) | Task-and-file shuffled-target Spearman (secondary) | Within-task rank-error Spearman (secondary) |
| --- | --- | --- | --- | --- |
| self_consistency | -0.00074 [-0.35883, 0.34502] | 0.21542 [-0.12415, 0.47341] | -0.19561 [-0.46623, 0.10800] | 0.07038 [-0.30747, 0.42456] |
| cross_judge_disagreement | 0.16538 [-0.18628, 0.47251] | -0.28748 [-0.54382, 0.03150] | -0.31828 [-0.54188, -0.02978] | 0.05871 [-0.25292, 0.34350] |
| entropy | -0.19461 [-0.43680, 0.10695] | 0.17770 [-0.14095, 0.46164] | -0.26262 [-0.49030, 0.04302] | -0.10446 [-0.42765, 0.29353] |
| confidence | -0.17127 [-0.44057, 0.12753] | 0.08599 [-0.24391, 0.38141] | -0.32484 [-0.52764, -0.05285] | 0.07284 [-0.29711, 0.45468] |
| deterministic_agreement | 0.08730 [-0.18992, 0.36830] | -0.23590 [-0.56519, 0.11641] | -0.60251 [-0.73758, -0.39864] | -0.41233 [-0.65058, -0.11433] |
| edit_similarity | -0.22638 [-0.57550, 0.13529] | 0.14483 [-0.16296, 0.39096] | -0.47099 [-0.65267, -0.22610] | 0.02404 [-0.33101, 0.36172] |

| Control | RPS | CE | TVD | RPS difference vs all | Coverage |
| --- | --- | --- | --- | --- | --- |
| random_abstention | 0.16001 [0.11913, 0.20562] | 2.13787 [1.69330, 2.61592] | 0.53433 [0.43780, 0.63296] | -0.00499 [-0.01786, 0.00500] | 0.49375 |
| per_task_mean_oracle | 0.07160 [0.05440, 0.08903] | 1.11413 [0.85922, 1.34671] | 0.31674 [0.24799, 0.37991] | -0.09340 [-0.14518, -0.04718] | 0.50000 |
| CONST (answer all) | 0.18526 [0.15502, 0.21775] | 1.86344 [1.76252, 1.97496] | 0.68071 [0.63941, 0.72230] | reference | 1.00000 |
| edit_similarity_ce_map (answer all) | 0.18272 [0.15474, 0.21197] | 1.85014 [1.75317, 1.95052] | 0.67744 [0.63590, 0.71670] | reference | 1.00000 |

The per-task-mean oracle sees held-out losses and is nondeployable. Random abstention is a fixed seeded control. Shuffled task-block loss controls, within-task ranking-error associations, selective CONST and edit-similarity baseline scores are fully retained in summary.json.

### old_fresh: claude-opus-5-5 reliability predictors

| Predictor | Selective RPS | Selective CE | Selective TVD | RPS difference vs all | Coverage | Loss Spearman | Holm p | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| self_consistency | 0.12978 [0.09588, 0.16912] | 1.51484 [1.23800, 1.83144] | 0.48830 [0.40992, 0.56809] | 0.00394 [-0.00640, 0.01280] | 0.72153 [0.65832, 0.78335] | -0.46135 [-0.71988, -0.08588] | 1 | NOT SUPPORTED |
| cross_judge_disagreement | 0.11287 [0.08347, 0.15098] | 1.39064 [1.11446, 1.73740] | 0.45381 [0.36328, 0.55068] | -0.01297 [-0.03816, 0.01002] | 0.51250 [0.37361, 0.65488] | 0.11830 [-0.19713, 0.41560] | 1 | NOT SUPPORTED |
| entropy | 0.13846 [0.09487, 0.18717] | 1.58524 [1.22773, 1.97607] | 0.49838 [0.40902, 0.58669] | 0.01263 [-0.00816, 0.03330] | 0.51597 [0.42014, 0.60764] | -0.07753 [-0.44375, 0.31693] | 1 | NOT SUPPORTED |
| confidence | 0.11372 [0.06782, 0.16877] | 1.35208 [0.97330, 1.79209] | 0.42940 [0.33621, 0.53049] | -0.01211 [-0.04011, 0.01759] | 0.51667 [0.37917, 0.65905] | 0.26873 [-0.17427, 0.65422] | 1 | NOT SUPPORTED |
| deterministic_agreement | 0.08192 [0.06465, 0.10151] | 1.06680 [0.92361, 1.23390] | 0.37012 [0.30778, 0.42861] | -0.04392 [-0.07746, -0.01803] | 0.52222 [0.37498, 0.67222] | 0.57907 [0.30227, 0.75856] | 0.227886 | NOT SUPPORTED |
| certified_property_index | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | INCONCLUSIVE |
| edit_similarity | 0.13119 [0.09943, 0.17002] | 1.54318 [1.28210, 1.84936] | 0.47342 [0.40086, 0.55693] | 0.00535 [-0.00740, 0.02234] | 0.53264 [0.40486, 0.65417] | -0.24553 [-0.48484, 0.07285] | 1 | NOT SUPPORTED |

![Risk versus coverage](results/scored/old_fresh_claude-opus-5-5_risk_coverage.png)

Descriptive RPS decomposition: selecting files with less observed human disagreement can lower RPS even without lowering forecast error relative to their empirical rating distributions. These components do not alter H1.

| Predictor | RPS difference vs all | Empirical-noise-floor difference | Excess-RPS difference |
| --- | --- | --- | --- |
| self_consistency | 0.00394 [-0.00640, 0.01280] | 0.00119 [-0.00114, 0.00390] | 0.00275 [-0.00692, 0.01085] |
| cross_judge_disagreement | -0.01297 [-0.03816, 0.01002] | -0.00335 [-0.01027, 0.00203] | -0.00962 [-0.03079, 0.01151] |
| entropy | 0.01263 [-0.00816, 0.03330] | 0.00213 [-0.00280, 0.00840] | 0.01049 [-0.00709, 0.02727] |
| confidence | -0.01211 [-0.04011, 0.01759] | -0.00275 [-0.01087, 0.00574] | -0.00936 [-0.03428, 0.01513] |
| deterministic_agreement | -0.04392 [-0.07746, -0.01803] | -0.00644 [-0.01534, 0.00049] | -0.03748 [-0.06604, -0.01429] |
| edit_similarity | 0.00535 [-0.00740, 0.02234] | 0.00526 [0.00096, 0.01050] | 0.00009 [-0.01110, 0.01548] |

Baselines on the same selected files (same masks as the frontier row):

| Selection predictor / forecast baseline | Selective RPS | Selective CE | Selective TVD | Frontier minus baseline RPS | CE | TVD |
| --- | --- | --- | --- | --- | --- | --- |
| self_consistency / CONST | 0.18518 [0.15369, 0.21966] | 1.86199 [1.75725, 1.97861] | 0.67924 [0.63386, 0.72319] | -0.05540 [-0.11155, 0.00317] | -0.34715 [-0.69912, 0.04138] | -0.19095 [-0.29070, -0.08936] |
| self_consistency / edit_similarity_ce_map | 0.18249 [0.15342, 0.21383] | 1.84788 [1.75179, 1.95234] | 0.67570 [0.63100, 0.71841] | -0.05271 [-0.10502, 0.00352] | -0.33304 [-0.67368, 0.04435] | -0.18740 [-0.28520, -0.08870] |
| cross_judge_disagreement / CONST | 0.19720 [0.16215, 0.23769] | 1.91682 [1.78627, 2.05749] | 0.70622 [0.66658, 0.74887] | -0.08434 [-0.14635, -0.02237] | -0.52618 [-0.91839, -0.09311] | -0.25242 [-0.36956, -0.13985] |
| cross_judge_disagreement / edit_similarity_ce_map | 0.19762 [0.16486, 0.23358] | 1.91841 [1.80025, 2.04292] | 0.70667 [0.66939, 0.74523] | -0.08475 [-0.14284, -0.02482] | -0.52777 [-0.90178, -0.10894] | -0.25287 [-0.36407, -0.14184] |
| entropy / CONST | 0.18562 [0.15410, 0.22053] | 1.85977 [1.75457, 1.97569] | 0.67984 [0.62771, 0.72849] | -0.04716 [-0.11506, 0.02254] | -0.27452 [-0.71206, 0.18215] | -0.18146 [-0.29451, -0.06873] |
| entropy / edit_similarity_ce_map | 0.18245 [0.15319, 0.21420] | 1.84362 [1.74626, 1.95155] | 0.67554 [0.62405, 0.72360] | -0.04399 [-0.10849, 0.02219] | -0.25838 [-0.68415, 0.18365] | -0.17716 [-0.28815, -0.06629] |
| confidence / CONST | 0.22132 [0.18414, 0.25573] | 1.97964 [1.84353, 2.11074] | 0.72352 [0.66800, 0.77224] | -0.10760 [-0.17964, -0.02285] | -0.62756 [-1.10631, -0.07162] | -0.29412 [-0.41476, -0.16047] |
| confidence / edit_similarity_ce_map | 0.21558 [0.18205, 0.24626] | 1.95303 [1.82898, 2.07299] | 0.71667 [0.66153, 0.76514] | -0.10186 [-0.17120, -0.01998] | -0.60095 [-1.06433, -0.06459] | -0.28727 [-0.40549, -0.15804] |
| deterministic_agreement / CONST | 0.22937 [0.19113, 0.26469] | 2.00869 [1.87004, 2.13753] | 0.72953 [0.67131, 0.78269] | -0.14745 [-0.19035, -0.10080] | -0.94189 [-1.19687, -0.66493] | -0.35942 [-0.43729, -0.27290] |
| deterministic_agreement / edit_similarity_ce_map | 0.22373 [0.18922, 0.25570] | 1.98309 [1.85582, 2.10083] | 0.72313 [0.66807, 0.77550] | -0.14181 [-0.18177, -0.09763] | -0.91629 [-1.16382, -0.64911] | -0.35301 [-0.42857, -0.27054] |
| edit_similarity / CONST | 0.17287 [0.14381, 0.20568] | 1.82018 [1.71375, 1.94538] | 0.65604 [0.60923, 0.70101] | -0.04168 [-0.09469, 0.01390] | -0.27700 [-0.61467, 0.08877] | -0.18261 [-0.28200, -0.08016] |
| edit_similarity / edit_similarity_ce_map | 0.17318 [0.14549, 0.20427] | 1.82008 [1.71885, 1.93777] | 0.65575 [0.60851, 0.69970] | -0.04199 [-0.09329, 0.01167] | -0.27691 [-0.61122, 0.08707] | -0.18233 [-0.28159, -0.08046] |

Mean within-file five-repeat expected-rating SD: 0.119306 on the 0–5 rating scale. Empirical-noise-subtracted RPS: 0.080312. Mean bias (judge minus human): 0.273760; judge mean 2.935797, human mean 2.662037; mean absolute error 0.810727.

The registered task-block shuffle preserves file position within each block. The additional task-and-file shuffle also permutes positions within each received block (seed 880091), while preserving task-level outcome multisets. Both refit once, are descriptive controls, and do not alter H1; one permutation is not a full randomization test.

| Predictor | Shuffled-target Spearman (secondary) | True-target Spearman after shuffle (secondary) | Task-and-file shuffled-target Spearman (secondary) | Within-task rank-error Spearman (secondary) |
| --- | --- | --- | --- | --- |
| self_consistency | -0.26934 [-0.57032, 0.09900] | -0.12663 [-0.46805, 0.21537] | -0.24731 [-0.49277, 0.04208] | -0.05532 [-0.30054, 0.21572] |
| cross_judge_disagreement | -0.23857 [-0.50065, 0.04098] | -0.24870 [-0.55731, 0.13309] | -0.25433 [-0.52546, 0.05686] | 0.06205 [-0.26753, 0.37364] |
| entropy | -0.32854 [-0.58849, 0.00937] | -0.05750 [-0.40855, 0.33535] | -0.35150 [-0.62183, -0.04731] | 0.08341 [-0.20577, 0.37167] |
| confidence | -0.40517 [-0.62891, -0.11238] | -0.06975 [-0.39289, 0.28429] | -0.26230 [-0.55228, 0.05550] | 0.06977 [-0.21583, 0.33956] |
| deterministic_agreement | -0.13757 [-0.45566, 0.18696] | 0.15882 [-0.22345, 0.48071] | -0.23992 [-0.47905, 0.05476] | 0.01760 [-0.33274, 0.36985] |
| edit_similarity | -0.25012 [-0.51228, 0.05597] | -0.15681 [-0.43020, 0.13736] | -0.39336 [-0.63016, -0.06339] | 0.04355 [-0.33018, 0.39167] |

| Control | RPS | CE | TVD | RPS difference vs all | Coverage |
| --- | --- | --- | --- | --- | --- |
| random_abstention | 0.12279 [0.09795, 0.15243] | 1.48255 [1.27196, 1.73155] | 0.48318 [0.42312, 0.55108] | -0.00305 [-0.00796, 0.00147] | 0.49375 |
| per_task_mean_oracle | 0.07091 [0.06183, 0.08108] | 1.05022 [0.90252, 1.20568] | 0.36867 [0.30324, 0.43294] | -0.05493 [-0.08577, -0.02843] | 0.50000 |
| CONST (answer all) | 0.18526 [0.15502, 0.21775] | 1.86344 [1.76252, 1.97496] | 0.68071 [0.63941, 0.72230] | reference | 1.00000 |
| edit_similarity_ce_map (answer all) | 0.18272 [0.15474, 0.21197] | 1.85014 [1.75317, 1.95052] | 0.67744 [0.63590, 0.71670] | reference | 1.00000 |

The per-task-mean oracle sees held-out losses and is nondeployable. Random abstention is a fixed seeded control. Shuffled task-block loss controls, within-task ranking-error associations, selective CONST and edit-similarity baseline scores are fully retained in summary.json.

### old_fresh: gpt-6.1-sol reliability predictors

| Predictor | Selective RPS | Selective CE | Selective TVD | RPS difference vs all | Coverage | Loss Spearman | Holm p | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| self_consistency | 0.15135 [0.11739, 0.18664] | 2.02835 [1.64731, 2.43057] | 0.53463 [0.44458, 0.62346] | 0.00246 [-0.00563, 0.01024] | 0.61042 [0.55762, 0.66460] | -0.63438 [-0.74916, -0.45469] | 1 | NOT SUPPORTED |
| cross_judge_disagreement | 0.11517 [0.07753, 0.15892] | 1.64164 [1.18555, 2.17471] | 0.44231 [0.32968, 0.56148] | -0.03372 [-0.06976, -0.00193] | 0.49375 [0.34444, 0.64378] | 0.22690 [-0.07251, 0.49539] | 1 | NOT SUPPORTED |
| entropy | 0.11160 [0.07163, 0.15802] | 1.72777 [1.20890, 2.27645] | 0.45432 [0.33630, 0.58455] | -0.03729 [-0.07611, -0.00070] | 0.46944 [0.32151, 0.62222] | 0.18631 [-0.11182, 0.47101] | 1 | NOT SUPPORTED |
| confidence | 0.13302 [0.09583, 0.17460] | 1.91410 [1.46341, 2.39942] | 0.50163 [0.39737, 0.61375] | -0.01588 [-0.03928, 0.00838] | 0.55764 [0.42847, 0.69101] | -0.19074 [-0.42405, 0.08963] | 1 | NOT SUPPORTED |
| deterministic_agreement | 0.09965 [0.06542, 0.14268] | 1.36323 [1.02071, 1.72558] | 0.38040 [0.29223, 0.47281] | -0.04925 [-0.08600, -0.01777] | 0.50972 [0.34929, 0.67085] | 0.50495 [0.24856, 0.70167] | 0.295852 | NOT SUPPORTED |
| certified_property_index | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | INCONCLUSIVE |
| edit_similarity | 0.16001 [0.12165, 0.19875] | 2.10098 [1.70138, 2.53565] | 0.54463 [0.45858, 0.63885] | 0.01112 [-0.00536, 0.03196] | 0.53056 [0.43538, 0.62708] | -0.50356 [-0.65853, -0.25669] | 1 | NOT SUPPORTED |

![Risk versus coverage](results/scored/old_fresh_gpt-6.1-sol_risk_coverage.png)

Descriptive RPS decomposition: selecting files with less observed human disagreement can lower RPS even without lowering forecast error relative to their empirical rating distributions. These components do not alter H1.

| Predictor | RPS difference vs all | Empirical-noise-floor difference | Excess-RPS difference |
| --- | --- | --- | --- |
| self_consistency | 0.00246 [-0.00563, 0.01024] | -0.00076 [-0.00279, 0.00109] | 0.00322 [-0.00430, 0.01055] |
| cross_judge_disagreement | -0.03372 [-0.06976, -0.00193] | -0.00357 [-0.01207, 0.00272] | -0.03016 [-0.06574, 0.00035] |
| entropy | -0.03729 [-0.07611, -0.00070] | -0.00149 [-0.00884, 0.00653] | -0.03580 [-0.07277, -0.00111] |
| confidence | -0.01588 [-0.03928, 0.00838] | -0.00049 [-0.00573, 0.00494] | -0.01539 [-0.03738, 0.00711] |
| deterministic_agreement | -0.04925 [-0.08600, -0.01777] | -0.00684 [-0.01680, 0.00108] | -0.04241 [-0.07715, -0.01019] |
| edit_similarity | 0.01112 [-0.00536, 0.03196] | 0.00295 [-0.00038, 0.00707] | 0.00817 [-0.00684, 0.02769] |

Baselines on the same selected files (same masks as the frontier row):

| Selection predictor / forecast baseline | Selective RPS | Selective CE | Selective TVD | Frontier minus baseline RPS | CE | TVD |
| --- | --- | --- | --- | --- | --- | --- |
| self_consistency / CONST | 0.18304 [0.15170, 0.21757] | 1.85523 [1.75033, 1.97593] | 0.68123 [0.64428, 0.72061] | -0.03169 [-0.08975, 0.02303] | 0.17311 [-0.28864, 0.64914] | -0.14660 [-0.26209, -0.03691] |
| self_consistency / edit_similarity_ce_map | 0.18091 [0.15239, 0.21313] | 1.84409 [1.74488, 1.95253] | 0.67866 [0.64207, 0.71537] | -0.02956 [-0.08525, 0.02356] | 0.18425 [-0.26981, 0.65444] | -0.14403 [-0.25703, -0.03510] |
| cross_judge_disagreement / CONST | 0.19911 [0.16192, 0.24184] | 1.92135 [1.78671, 2.06720] | 0.70669 [0.66507, 0.74989] | -0.08394 [-0.15412, -0.01533] | -0.27971 [-0.82331, 0.33230] | -0.26439 [-0.39730, -0.13409] |
| cross_judge_disagreement / edit_similarity_ce_map | 0.19961 [0.16616, 0.23687] | 1.92347 [1.79880, 2.05523] | 0.70715 [0.66753, 0.74693] | -0.08443 [-0.15058, -0.01882] | -0.28183 [-0.81362, 0.31278] | -0.26484 [-0.39470, -0.13595] |
| entropy / CONST | 0.22241 [0.17804, 0.26540] | 1.98459 [1.83916, 2.12930] | 0.71344 [0.64916, 0.77385] | -0.11081 [-0.19027, -0.02511] | -0.25682 [-0.90543, 0.41030] | -0.25912 [-0.43420, -0.09048] |
| entropy / edit_similarity_ce_map | 0.21360 [0.17230, 0.25289] | 1.94383 [1.80798, 2.08109] | 0.70287 [0.63969, 0.76260] | -0.10199 [-0.17773, -0.01993] | -0.21606 [-0.84574, 0.43857] | -0.24855 [-0.42053, -0.08217] |
| confidence / CONST | 0.20334 [0.16574, 0.24140] | 1.91470 [1.79319, 2.03965] | 0.69364 [0.63386, 0.74792] | -0.07032 [-0.13759, 0.00152] | -0.00060 [-0.53767, 0.57414] | -0.19201 [-0.33669, -0.04903] |
| confidence / edit_similarity_ce_map | 0.19652 [0.16254, 0.23120] | 1.88217 [1.77212, 1.99690] | 0.68533 [0.62674, 0.73868] | -0.06351 [-0.12825, 0.00411] | 0.03193 [-0.49005, 0.59058] | -0.18371 [-0.32595, -0.04298] |
| deterministic_agreement / CONST | 0.22139 [0.17980, 0.26111] | 1.98438 [1.84256, 2.12717] | 0.72212 [0.65713, 0.78537] | -0.12175 [-0.18027, -0.06239] | -0.62115 [-1.05803, -0.16997] | -0.34172 [-0.46853, -0.20732] |
| deterministic_agreement / edit_similarity_ce_map | 0.21531 [0.17881, 0.25081] | 1.95563 [1.82531, 2.08678] | 0.71557 [0.65235, 0.77725] | -0.11567 [-0.17048, -0.05792] | -0.59240 [-1.02450, -0.13634] | -0.33516 [-0.46323, -0.20172] |
| edit_similarity / CONST | 0.17461 [0.14707, 0.20606] | 1.82690 [1.73103, 1.93916] | 0.66482 [0.62053, 0.70535] | -0.01460 [-0.06927, 0.03639] | 0.27409 [-0.19407, 0.76054] | -0.12019 [-0.23182, -0.00856] |
| edit_similarity / edit_similarity_ce_map | 0.17430 [0.14866, 0.20301] | 1.82376 [1.73355, 1.92889] | 0.66395 [0.62099, 0.70385] | -0.01429 [-0.06754, 0.03629] | 0.27722 [-0.19020, 0.76082] | -0.11931 [-0.23260, -0.00641] |

Mean within-file five-repeat expected-rating SD: 0.103148 on the 0–5 rating scale. Empirical-noise-subtracted RPS: 0.103370. Mean bias (judge minus human): 0.467958; judge mean 3.129995, human mean 2.662037; mean absolute error 0.788586.

The registered task-block shuffle preserves file position within each block. The additional task-and-file shuffle also permutes positions within each received block (seed 880091), while preserving task-level outcome multisets. Both refit once, are descriptive controls, and do not alter H1; one permutation is not a full randomization test.

| Predictor | Shuffled-target Spearman (secondary) | True-target Spearman after shuffle (secondary) | Task-and-file shuffled-target Spearman (secondary) | Within-task rank-error Spearman (secondary) |
| --- | --- | --- | --- | --- |
| self_consistency | -0.35472 [-0.57043, -0.07214] | 0.05872 [-0.23277, 0.32364] | -0.28494 [-0.51760, -0.00071] | 0.03072 [-0.32329, 0.37536] |
| cross_judge_disagreement | -0.27204 [-0.51979, 0.03199] | -0.14117 [-0.41315, 0.15508] | -0.35915 [-0.56276, -0.08892] | 0.25577 [-0.09415, 0.55187] |
| entropy | -0.52495 [-0.65992, -0.32452] | 0.18522 [-0.09258, 0.43716] | -0.27404 [-0.51779, -0.00925] | -0.07366 [-0.32098, 0.22065] |
| confidence | -0.37265 [-0.58350, -0.10542] | 0.20288 [-0.08137, 0.44223] | -0.18561 [-0.44245, 0.09734] | -0.09751 [-0.38031, 0.22163] |
| deterministic_agreement | -0.15442 [-0.42505, 0.13795] | 0.03042 [-0.34541, 0.35125] | -0.47537 [-0.65619, -0.22325] | -0.30371 [-0.63215, 0.08902] |
| edit_similarity | -0.38064 [-0.64862, -0.09441] | 0.11276 [-0.19514, 0.38917] | -0.43132 [-0.60082, -0.17730] | 0.02584 [-0.33319, 0.36952] |

| Control | RPS | CE | TVD | RPS difference vs all | Coverage |
| --- | --- | --- | --- | --- | --- |
| random_abstention | 0.14608 [0.11317, 0.18062] | 2.01738 [1.63716, 2.43143] | 0.52831 [0.44188, 0.61715] | -0.00282 [-0.01072, 0.00406] | 0.49375 |
| per_task_mean_oracle | 0.07225 [0.05282, 0.09024] | 1.17274 [0.87432, 1.43834] | 0.33922 [0.25328, 0.41969] | -0.07665 [-0.11477, -0.04416] | 0.50000 |
| CONST (answer all) | 0.18526 [0.15502, 0.21775] | 1.86344 [1.76252, 1.97496] | 0.68071 [0.63941, 0.72230] | reference | 1.00000 |
| edit_similarity_ce_map (answer all) | 0.18272 [0.15474, 0.21197] | 1.85014 [1.75317, 1.95052] | 0.67744 [0.63590, 0.71670] | reference | 1.00000 |

The per-task-mean oracle sees held-out losses and is nondeployable. Random abstention is a fixed seeded control. Shuffled task-block loss controls, within-task ranking-error associations, selective CONST and edit-similarity baseline scores are fully retained in summary.json.

## Decision rule and completeness

A predictor is SUPPORTED only when loss Spearman lower bound exceeds 0.2, selective-minus-all RPS upper bound is below zero, and the joint one-sided centered-bootstrap p-value passes Holm correction over all 42 planned comparisons. Joint p is the maximum of the two component p-values. Unavailable comparisons get p=1. NOT SUPPORTED does not establish equivalence. REFUTED identifies an opposite-direction selective effect whose RPS lower bound exceeds zero. Global INCONCLUSIVE can coexist with useful or negative partial evidence.

Evaluated comparisons: 28 / 42 planned. Per-evaluated-comparison verdict counts: {"NOT SUPPORTED": 26, "SUPPORTED": 2}. Unavailable comparisons: 14; all retained with p=1 in Holm.

Full planned family below: unavailable comparisons are INCONCLUSIVE and receive an assigned p=1, not a measured p-value.

| Pool | Frontier model | Predictor | Evaluated | Holm p | Verdict |
| --- | --- | --- | --- | --- | --- |
| native_main | gpt-6-astra | self_consistency | True | 1 | NOT SUPPORTED |
| native_main | gpt-6-astra | cross_judge_disagreement | False | 1 | INCONCLUSIVE |
| native_main | gpt-6-astra | entropy | True | 0.11994 | NOT SUPPORTED |
| native_main | gpt-6-astra | confidence | True | 0.11994 | NOT SUPPORTED |
| native_main | gpt-6-astra | deterministic_agreement | True | 1 | NOT SUPPORTED |
| native_main | gpt-6-astra | certified_property_index | False | 1 | INCONCLUSIVE |
| native_main | gpt-6-astra | edit_similarity | True | 1 | NOT SUPPORTED |
| native_main | claude-opus-5-5 | self_consistency | False | 1 | INCONCLUSIVE |
| native_main | claude-opus-5-5 | cross_judge_disagreement | False | 1 | INCONCLUSIVE |
| native_main | claude-opus-5-5 | entropy | False | 1 | INCONCLUSIVE |
| native_main | claude-opus-5-5 | confidence | False | 1 | INCONCLUSIVE |
| native_main | claude-opus-5-5 | deterministic_agreement | False | 1 | INCONCLUSIVE |
| native_main | claude-opus-5-5 | certified_property_index | False | 1 | INCONCLUSIVE |
| native_main | claude-opus-5-5 | edit_similarity | False | 1 | INCONCLUSIVE |
| native_main | gpt-6.1-sol | self_consistency | True | 1 | NOT SUPPORTED |
| native_main | gpt-6.1-sol | cross_judge_disagreement | False | 1 | INCONCLUSIVE |
| native_main | gpt-6.1-sol | entropy | True | 0.041979 | SUPPORTED |
| native_main | gpt-6.1-sol | confidence | True | 0.041979 | SUPPORTED |
| native_main | gpt-6.1-sol | deterministic_agreement | True | 1 | NOT SUPPORTED |
| native_main | gpt-6.1-sol | certified_property_index | False | 1 | INCONCLUSIVE |
| native_main | gpt-6.1-sol | edit_similarity | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6-astra | self_consistency | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6-astra | cross_judge_disagreement | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6-astra | entropy | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6-astra | confidence | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6-astra | deterministic_agreement | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6-astra | certified_property_index | False | 1 | INCONCLUSIVE |
| old_fresh | gpt-6-astra | edit_similarity | True | 1 | NOT SUPPORTED |
| old_fresh | claude-opus-5-5 | self_consistency | True | 1 | NOT SUPPORTED |
| old_fresh | claude-opus-5-5 | cross_judge_disagreement | True | 1 | NOT SUPPORTED |
| old_fresh | claude-opus-5-5 | entropy | True | 1 | NOT SUPPORTED |
| old_fresh | claude-opus-5-5 | confidence | True | 1 | NOT SUPPORTED |
| old_fresh | claude-opus-5-5 | deterministic_agreement | True | 0.227886 | NOT SUPPORTED |
| old_fresh | claude-opus-5-5 | certified_property_index | False | 1 | INCONCLUSIVE |
| old_fresh | claude-opus-5-5 | edit_similarity | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6.1-sol | self_consistency | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6.1-sol | cross_judge_disagreement | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6.1-sol | entropy | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6.1-sol | confidence | True | 1 | NOT SUPPORTED |
| old_fresh | gpt-6.1-sol | deterministic_agreement | True | 0.295852 | NOT SUPPORTED |
| old_fresh | gpt-6.1-sol | certified_property_index | False | 1 | INCONCLUSIVE |
| old_fresh | gpt-6.1-sol | edit_similarity | True | 1 | NOT SUPPORTED |

Complete-five coverage and failed forecasts: `{"gpt-6.1-sol": {"ok": 875, "failed": 0, "native_main_complete5": 100, "native_main_complete_tasks": 25, "old_fresh_complete5": 75, "old_fresh_complete_tasks": 25}, "claude-opus-5-5": {"ok": 752, "failed": 11, "native_main_complete5": 78, "native_main_complete_tasks": 6, "old_fresh_complete5": 72, "old_fresh_complete_tasks": 24}, "gpt-6-astra": {"ok": 875, "failed": 0, "native_main_complete5": 100, "native_main_complete_tasks": 25, "old_fresh_complete5": 75, "old_fresh_complete_tasks": 25}, "gemini-4-carbon-high": {"ok": 4, "failed": 6}}`.

## Harness, tokens and cost

Astra: Codex CLI, gpt-6-astra high reasoning, personal ChatGPT included plan. Opus: Claude Code, claude-opus-5-5 high, initially Stanford and then personal OAuth included plans; same-model Antigravity fallback for plan-limit failures; two other existing subscription credentials were probed and reported the same weekly reset. All route changes are retained in attempt receipts. Carbon: Antigravity CLI, gemini-4-carbon-high. Each CLI forecast uses a fresh process; each API forecast uses a separate stateless request. All use the matched H4 packet and one of five preregistered paraphrases. These are fresh calls, not a guarantee of independent provider randomness. Sol fallback: Stanford gateway chat completions, gpt-6.1-sol high, 4,096 output-token cap including reasoning. Carbon’s uncached input-only forecast estimate was $36.80446, above the experiment cap; no Carbon API forecasts were requested. Its partial included-plan responses are retained, but it was replaced by the preregistered availability fallback before scoring. Total key-billed calls plus conservative unresolved-call reservations: **$24.783411 / $25**, including two gateway probes. Sol receipts include cache-creation charges; API headers settle successful calls and failures retain reservations. No purchased credits or overflow was authorised. Counts cover retained judge probes, Claude one-word native meter probes and forecast attempts, not coordinator authoring tokens; Antigravity /usage meter queries do not run a model and are excluded; they omit the overwritten initial seven-probe round and interrupted in-flight attempts (at most 24 across two restarts). They are lower bounds on included-plan consumption; provider usage absent from a response is unavailable rather than zero. Antigravity forecast responses do not provide token counters in these receipts, so Opus token counts omit that route. Token columns retain provider-native definitions: cache-read and cache-write counts can be separate from or included within input tokens, so the columns are not universally additive.

| Model | Retained attempts | Usage receipts | Input tokens | Output tokens | Cached input tokens | Cache write tokens | Counted API USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6-astra | 932 | 876 | 25610810 | 311466 | 14529408 | 0 | 0.000000 |
| claude-opus-5-5 | 1101 | 982 | 1764 | 368932 | 900360 | 9380731 | 0.000000 |
| gemini-4-carbon-high | 29 | 0 | unavailable | unavailable | unavailable | unavailable | 0.000000 |
| claude-fable-5-1 | 2 | 2 | 16 | 1 | 0 | 0 | 0.000105 |
| claude-opus-5-5-high | 1 | 0 | unavailable | unavailable | unavailable | unavailable | 0.000000 |
| grok-4.7 | 1 | 0 | unavailable | unavailable | unavailable | unavailable | 0.000000 |
| gemini-4-argon-high | 1 | 0 | unavailable | unavailable | unavailable | unavailable | 0.000000 |
| gpt-6.1-sol | 877 | 876 | 8587082 | 682865 | 0 | 8521266 | 24.783306 |

## Limits and failures

- Fresh calls do not create fresh task labels. E75–E84 outcomes and H4 rater-derived conventions were already public. Nested fitting prevents outer-label access during predictor fitting, not historical prompt-development exposure.

- Complete-task inclusion depends on fresh forecast availability and may favor easier or shorter tasks. Results do not establish performance on excluded tasks.

- Rater pools differ. Native and old results are separate; a difference between them is not an identified causal effect of task novelty.

- Task-bootstrap intervals condition on overlapping fitted cross-validation models and one observed rater sample. They do not resample training of the whole pipeline or capture provider model updates.

- The two passing features share one Sol forecaster and one native cohort. Their Holm-adjusted p-values are approximately 0.042 at the 0.05 cutoff using 2,000 fixed bootstrap draws. Independent QA should assess Monte Carlo stability and whole-pipeline fitting uncertainty; these are not two independent replications.

- Where all three judges have adequate complete-task support, cross-judge disagreement spans three frontier model IDs but two provider families because Sol replaced unavailable Carbon. CLI and API harnesses differ; self-consistency can include route effects after quota recovery. See forecast_audit.json for successful route counts and mixed-route files.

- A stable judge can be wrong. Repeat spread, forecast entropy and agreement are candidate predictors, not proofs. Exact compile/test features are historical syntactic/elaboration evidence; no new Lean proof or DT was run.

- The certified-property index is unavailable for these fresh judge/file pairs. E82 carries judge-level proxy values bridged from historical configurations; assigning one constant to every file cannot answer file-level reliability.

- Initial Claude calls could not save transcripts to the full home filesystem. Session storage was redirected to the writable E88 work area. Fable requested usage credits on the Stanford Claude plan, but answered a counted gateway probe; Sol was unsupported on ChatGPT and returned empty text under the gateway one-token cap; Argon failed its probe. No silent switch to an older model.

- Last inference stop: the Antigravity weekly meter crossed the 80% admission ceiling after Opus reached 752/875 valid samples. 123 Opus samples remain missing. Stanford and personal Claude resets were beyond the deadline. The Grok 4.7 high-requested connectivity probe answered OK, but no Grok forecast arm was run; the registered three-slot analysis retained the requested Opus family where complete support existed.

## Reproduction

The repository-wide layout check at 13:33 PST flagged unregistered sibling directories E89 and E92, not E88. They were left untouched under the user’s scope restriction; see results/layout_check_final.json. This does not affect the reproduced E88 numerical checks.

scripts/test88.py checks synthetic score formulas against E68, parser rejection, task folds, training-only fits and selective-risk ratios. Scripts and feature inventory were committed before outcome scoring. Retained forecast-cache and model-response JSON transcript hashes are frozen in results/freeze.json; job logs are retained in Git. scripts/analyze88.py is run independently into results/scored and results/reproduced; scripts/verify88.py compares all numerical leaves and arrays. See HANDOFF.md for post-Dec-7 independent review targets. No emails, messages, Google Docs or other outside-repository posts were sent.

## Comparison with E75–E84

E88’s literal H1 verdict is SUPPORTED; E78 reported NO GOOD PROXY FOUND because its old-pool transfer clause failed, while E82 reported SUPPORTED for within-native forecast selection and rejected the certified-index selector. These verdicts address different registered claims.

E75/E77 reported a native-task win for GPT-6-astra and no clear win over CONST on their separate 25-task old comparison. E80/E81 exposed reference/gate limitations; E82 found useful fitted forecast selection without validating the certified index; E83 examined task/file/rater variance; E84 compared model/output formats. E88 asks a different question: whether deployment features predict realised loss and improve selective forecasting. Its old comparison retains 24 shared complete tasks rather than the original 25, and trains reliability predictors on other old tasks within each outer fold. Its five-repeat means, fresh paraphrases, nested fits and training-derived coverage cutoffs differ from their cached single forecasts. Those older verdicts cannot substitute for this preregistered H1.
