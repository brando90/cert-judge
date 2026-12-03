# 12-02-2026: E80 sealed-split falsification with shuffle controls

**Doc link:** <https://github.com/brando90/cert-judge/blob/main/experiments/80_sealed_falsification_with_shuffle_controls_start_02Dec2026/results.md>

**Verdict: INCONCLUSIVE.** On the sealed tasks the cert judge cannot be told apart from the constant forecast (the dRPS interval contains 0); this test shows neither that it is correct nor that it is not.

**Scope qualification:** “cert judge” in that preregistered sentence means only `ref_gpt41_cemap` (GPT-4.1 native probabilities with a train-fit cumulative-logit map), not the certified-property trust index. The 10 tasks are held out of this fit, but are **not fresh or never inspected**: their outcomes appeared in earlier experiments. The stronger requested fresh-task claim remains **INCONCLUSIVE / not testable with these inputs**.

As of: 12-02-2026 22:33:44 PST. Lane: **personal-codex**, host **skampere1**, execution harness **deterministic CPU Python, no model call**. Agent harness: Codex (GPT-6-based runtime; exact model suffix and effort not exposed to this session). Earlier draft attribution: Claude Code, claude-opus-5-5, Stanford lane (from STATUS and draft, not independently verified). **$0.00 experiment inference cost; 0 calls, 0 input/output tokens for every evaluated model. No Lean checks; no DT applicable.** Scoring makes no network requests. Historical judge network restrictions were not verified.

## Primary evidence

Ranked probability score (RPS), cross-entropy (CE, nats), then total variation distance (TVD): lower is better. RPS and CE are proper scores; TVD here is distance to each empirical rating distribution. RPS is normalized individual-rating ordinal loss, averaged first within file, so absolute RPS includes empirical rater disagreement; CE likewise averages individual-rating log loss. Equal file weight within task, equal task weight. Primary sample: 124 ratings / 40 files / 10 test tasks; full snapshot 316 ratings / 100 files / 25 tasks. CONST is the training marginal with Laplace alpha 0.5. Score and difference intervals resample tasks (10,000 draws, seed 80); they condition on fitted forecasts and observed rater composition. Correlation intervals use 2,000 draws, seed 69.

| Method | RPS [95% task CI] | CE [95% task CI] | TVD [95% task CI] |
|---|---|---|---|
| CONST | 0.055823 [0.034033, 0.087925] | 0.734073 [0.476870, 1.082923] | 0.384564 [0.354167, 0.425852] |
| ref_gpt41_cemap | 0.052897 [0.029203, 0.087732] | 0.735595 [0.431367, 1.163662] | 0.362065 [0.309663, 0.411305] |
| SEL:strong_simple_by_val_rps | 0.054729 [0.032357, 0.087883] | 0.755767 [0.467494, 1.156041] | 0.377425 [0.346567, 0.419608] |
| SEL:best_frontier_by_val_rps | 0.033932 [0.025337, 0.045124] | 0.538603 [0.417721, 0.696694] | 0.325000 [0.289744, 0.362833] |
| ORACLE:per_task_mean | 0.035118 [0.013454, 0.067515] | 0.402724 [0.208051, 0.642910] | 0.219753 [0.164765, 0.285410] |
| ORACLE:per_file_empirical | 0.008968 [0.000948, 0.018446] | 0.132630 [0.019021, 0.265835] | 0.004777 [0.004579, 0.004950] |
| NOISE:Dirichlet_seed804_first_draw | 0.290397 [0.253632, 0.323498] | 2.238990 [1.842447, 2.711813] | 0.807039 [0.749270, 0.867654] |

| Method − CONST | dRPS [95% task CI] | dCE [95% task CI] | dTVD [95% task CI] | Spearman [95% task CI] | Pearson [95% task CI] |
|---|---|---|---|---|---|
| CONST | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | undefined [undefined, undefined] | undefined [undefined, undefined] |
| ref_gpt41_cemap | -0.002926 [-0.009066, 0.001625] | 0.001521 [-0.085399, 0.096379] | -0.022499 [-0.067648, 0.008641] | 0.249607 [-0.061888, 0.448637] | 0.193560 [-0.060724, 0.363432] |
| SEL:strong_simple_by_val_rps | -0.001094 [-0.002116, -0.000044] | 0.021693 [-0.016699, 0.091561] | -0.007139 [-0.011098, -0.003703] | -0.029489 [-0.440593, 0.391738] | 0.035366 [-0.249624, 0.246186] |
| SEL:best_frontier_by_val_rps | -0.021891 [-0.050499, -0.005618] | -0.195471 [-0.453006, -0.038551] | -0.059564 [-0.090004, -0.028083] | 0.260506 [-0.119955, 0.513781] | 0.893398 [-0.064859, 0.970594] |
| ORACLE:per_task_mean | -0.020705 [-0.024331, -0.016793] | -0.331349 [-0.475297, -0.232868] | -0.164811 [-0.211366, -0.106774] | 0.662977 [0.040579, 0.822253] | 0.637265 [0.016349, 0.879121] |
| ORACLE:per_file_empirical | -0.046855 [-0.072866, -0.031835] | -0.601443 [-0.837001, -0.443515] | -0.379787 [-0.421100, -0.349291] | 1.000000 [1.000000, 1.000000] | 1.000000 [1.000000, 1.000000] |
| NOISE:Dirichlet_seed804_first_draw | 0.234574 [0.179658, 0.283174] | 1.504917 [0.938438, 2.104056] | 0.422475 [0.346164, 0.494438] | not computed | not computed |

Best frontier chosen on the five validation tasks: **h4_agy_opus:raw**; RPS then CE then name breaks ties. H3 excluded due to prompt leakage. Strong simple baseline fixed in advance: train-fit SequenceMatcher text similarity. Primary minus this simple baseline: RPS -0.001832 [-0.008383, 0.003287], CE -0.020172 [-0.087130, 0.029110], TVD -0.015360 [-0.062216, 0.017724].

The per-task oracle pools test-label counts with Laplace alpha 0.5; it is a label-informed comparator, **not a mathematical upper bound** on file-level prediction. The per-file empirical comparator is an additional optimistic label-informed diagnostic, clipped at 0.001 per class and renormalized by the canonical smoothing helper. Noise row is one pre-seeded forecast, with task intervals; C4 below additionally integrates over 10,000 noise forecasts.

## Controls and literal decision rule

REFUTED if dRPS CI is entirely positive or C1 upper-tail permutation p ≤ 0.05. SUPPORTED requires dRPS CI entirely negative, negative dCE and dTVD points, and observed dRPS strictly below the fifth percentile of C1 and C3 with lower-tail p ≤ 0.05. NOT SUPPORTED means RPS beats CONST but another condition fails; otherwise INCONCLUSIVE. “Not distinguishable” means insufficient evidence, not equivalence. CE and TVD separately beat CONST only if their entire paired intervals are negative.

### Primary reference: INCONCLUSIVE

| Control | Observed dRPS | Null mean dRPS | Null 5th / 95th percentile | Lower-tail p | Upper-tail p |
|---|---|---|---|---|---|
| C1_within_task_label_shuffle | -0.002926 | -0.003052 | -0.003177 / -0.002924 | 0.820418 | 0.179882 |
| C2_cross_task_label_shuffle | -0.002926 | -0.000047 | -0.002650 / 0.003220 | 0.021298 | 0.978802 |
| C3_permuted_rater | -0.002926 | -0.003067 | -0.003263 / -0.002822 | 0.764424 | 0.235676 |
| C4_noise_dirichlet_judge | -0.002926 | 0.257205 | 0.224602 / 0.290308 | 0.000100 | 1.000000 |

Metric-specific interval decisions: {"rps": "CI includes 0", "ce": "CI includes 0", "tvd": "CI includes 0"}.

### Validation-selected frontier: NOT SUPPORTED

| Control | Observed dRPS | Null mean dRPS | Null 5th / 95th percentile | Lower-tail p | Upper-tail p |
|---|---|---|---|---|---|
| C1_within_task_label_shuffle | -0.021891 | -0.000089 | -0.022641 / 0.009059 | 0.114489 | 0.888211 |
| C2_cross_task_label_shuffle | -0.021891 | 0.010568 | 0.002992 / 0.015051 | 0.000500 | 0.999600 |
| C3_permuted_rater | -0.021891 | -0.000587 | -0.012841 / 0.009552 | 0.003100 | 0.997000 |
| C4_noise_dirichlet_judge | -0.021891 | 0.257205 | 0.224602 / 0.290308 | 0.000100 | 1.000000 |

Metric-specific interval decisions: {"rps": "beats CONST", "ce": "beats CONST", "tvd": "beats CONST"}.

C1 permutes whole file rating distributions within each task; C2 permutes them across all test files; C3 shuffles individual rating values within each task and preserves each file’s number of ratings. C3 tests within-task rating/file association, **not rater identity or rater reliability**. Every null rescores CONST too. Monte Carlo p = (1 + count(null ≤ observed))/10,001; the upper-tail analogue includes ties. C4 is a noise benchmark, not an exchangeability-based permutation p-value. Full RPS/CE/TVD draws are in `results/null_draws_*_{primary,frontier}.npz`; summaries for every method are in the JSON.

Post hoc descriptive power diagnostic (not a changed decision rule): only 4/10 test tasks have differing file-level rating distributions at N316, versus 3/10 at N251. The C1 null has 4608 distinct joint label assignments at N316; repeating 10,000 draws does not create more independent tasks. Non-rejection is therefore especially weak evidence for absence of within-task signal. See results/c1_support_posthoc.json.

## Rating-snapshot comparison

| Snapshot | Test ratings | dRPS [95% task CI] | dCE [95% task CI] | dTVD [95% task CI] | C1 p | C3 p | Literal verdict |
|---|---|---|---|---|---|---|---|
| N250 | 102 | -0.002548 [-0.005651, -0.000333] | 0.011391 [-0.053491, 0.105787] | -0.017700 [-0.039296, -0.003198] | 0.808319 | 0.599740 | NOT SUPPORTED |
| N251 | 102 | -0.002548 [-0.005651, -0.000333] | 0.011391 [-0.053491, 0.105787] | -0.017700 [-0.039296, -0.003198] | 0.808319 | 0.599740 | NOT SUPPORTED |
| N_live | 124 | -0.002926 [-0.009066, 0.001625] | 0.001521 [-0.085399, 0.096379] | -0.022499 [-0.067648, 0.008641] | 0.820418 | 0.764424 | INCONCLUSIVE |

N250 is historical context; N251 is the requested earlier snapshot. Maps and CONST are refit using only each snapshot’s training ratings. Thus the comparison changes both training and test ratings; it is not a randomized rater-count intervention.

## All 13 available forecast judges, raw and train-fit maps

This is the Exp72 forecast panel, **not** the historical 13-model certification gate. All rows are descriptive, with no selection on this test set. H3 rows are contaminated by prompt training on two test tasks. The 26 comparisons are not 26 confirmatory hypotheses.

| Method | RPS [95% task CI] | CE [95% task CI] | TVD [95% task CI] |
|---|---|---|---|
| CONST | 0.055823 [0.034033, 0.087925] | 0.734073 [0.476870, 1.082923] | 0.384564 [0.354167, 0.425852] |
| edit_similarity_seqmatcher:ce_map | 0.054729 [0.032357, 0.087883] | 0.755767 [0.467494, 1.156041] | 0.377425 [0.346567, 0.419608] |
| api_gpt_4_1:raw | 0.141001 [0.062720, 0.241104] | 4.923259 [1.873720, 8.613719] | 0.427362 [0.250366, 0.616508] |
| api_gpt_4_1:ce_map | 0.052897 [0.029203, 0.087732] | 0.735595 [0.431367, 1.163662] | 0.362065 [0.309663, 0.411305] |
| api_gpt_4_1_mini:raw | 0.173378 [0.125126, 0.216501] | 6.475670 [4.256587, 8.707953] | 0.696453 [0.507179, 0.865462] |
| api_gpt_4_1_mini:ce_map | 0.053488 [0.029246, 0.089674] | 0.740990 [0.437218, 1.171296] | 0.367128 [0.328599, 0.411555] |
| api_gpt_5_4:raw | 0.414872 [0.323393, 0.505897] | 25.896715 [23.483048, 27.631021] | 0.943669 [0.869964, 1.000000] |
| api_gpt_5_4:ce_map | 0.056070 [0.030424, 0.093869] | 0.756214 [0.446909, 1.195351] | 0.373148 [0.322586, 0.426108] |
| api_gpt_5_4_mini:raw | 0.367398 [0.282163, 0.462484] | 15.158110 [10.571009, 20.078137] | 0.905289 [0.817901, 0.968090] |
| api_gpt_5_4_mini:ce_map | 0.053099 [0.028680, 0.088817] | 0.735829 [0.433114, 1.150044] | 0.362170 [0.325313, 0.409483] |
| snap_qwen3_8b:raw | 0.311644 [0.250941, 0.369153] | 5.792753 [4.242194, 7.422225] | 0.914675 [0.819730, 0.975182] |
| snap_qwen3_8b:ce_map | 0.053171 [0.027468, 0.091423] | 0.727750 [0.419073, 1.166141] | 0.357212 [0.308215, 0.410868] |
| api_gpt_4_1_cot:raw | 0.088495 [0.043748, 0.140741] | 7.678420 [3.830500, 11.754248] | 0.308333 [0.156250, 0.468750] |
| api_gpt_4_1_cot:ce_map | 0.054837 [0.032393, 0.087835] | 0.757270 [0.467321, 1.157743] | 0.377876 [0.346223, 0.420468] |
| api_gpt_5_4_cot:raw | 0.358866 [0.286037, 0.430615] | 25.873104 [23.654670, 27.631021] | 0.944937 [0.877083, 1.000000] |
| api_gpt_5_4_cot:ce_map | 0.054958 [0.030785, 0.089731] | 0.756144 [0.453740, 1.165646] | 0.374376 [0.335085, 0.424958] |
| H2_astra:raw | 0.086250 [0.078403, 0.095625] | 0.822218 [0.598134, 1.090338] | 0.447917 [0.414583, 0.485417] |
| H2_astra:ce_map | 0.037397 [0.015950, 0.065866] | 0.635039 [0.318359, 1.067498] | 0.293630 [0.243181, 0.359609] |
| H2_opus:raw | 0.080556 [0.077222, 0.084931] | 0.732776 [0.567982, 0.946827] | 0.429167 [0.410417, 0.458333] |
| H2_opus:ce_map | 0.037721 [0.016794, 0.066059] | 0.645979 [0.321356, 1.079181] | 0.301601 [0.255298, 0.365835] |
| H3_astra_native_probs:raw | 0.030630 [0.008156, 0.057767] | 0.765164 [0.156829, 1.696160] | 0.201333 [0.094917, 0.320085] |
| H3_astra_native_probs:ce_map | 0.040633 [0.017650, 0.069253] | 0.662149 [0.331061, 1.114135] | 0.309182 [0.249192, 0.379207] |
| h4_codex_astra:raw | 0.024052 [0.004297, 0.049660] | 0.400056 [0.120008, 0.773665] | 0.164083 [0.077750, 0.269833] |
| h4_codex_astra:ce_map | 0.036444 [0.014514, 0.065322] | 0.623292 [0.302056, 1.058635] | 0.284460 [0.231979, 0.353693] |
| h4_agy_opus:raw | 0.033932 [0.025337, 0.045124] | 0.538603 [0.417721, 0.696694] | 0.325000 [0.289744, 0.362833] |
| h4_agy_opus:ce_map | 0.037530 [0.016073, 0.065631] | 0.639126 [0.316324, 1.075784] | 0.297006 [0.242071, 0.366668] |
| h4_agy_argon:raw | 0.022013 [0.007229, 0.040148] | 0.382442 [0.180741, 0.628374] | 0.202083 [0.134000, 0.276502] |
| h4_agy_argon:ce_map | 0.035695 [0.013474, 0.065333] | 0.619959 [0.286829, 1.067151] | 0.284115 [0.230214, 0.359311] |

| Method − CONST | dRPS [95% task CI] | dCE [95% task CI] | dTVD [95% task CI] | Spearman [95% task CI] | Pearson [95% task CI] |
|---|---|---|---|---|---|
| CONST | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | undefined [undefined, undefined] | undefined [undefined, undefined] |
| edit_similarity_seqmatcher:ce_map | -0.001094 [-0.002116, -0.000044] | 0.021693 [-0.016699, 0.091561] | -0.007139 [-0.011098, -0.003703] | -0.029489 [-0.440593, 0.391738] | 0.035366 [-0.249624, 0.246186] |
| api_gpt_4_1:raw | 0.085178 [0.018017, 0.183689] | 4.189186 [1.332038, 7.828766] | 0.042798 [-0.119180, 0.218602] | -0.249607 [-0.448637, 0.061888] | -0.186487 [-0.353337, 0.038070] |
| api_gpt_4_1:ce_map | -0.002926 [-0.009066, 0.001625] | 0.001521 [-0.085399, 0.096379] | -0.022499 [-0.067648, 0.008641] | 0.249607 [-0.061888, 0.448637] | 0.193560 [-0.060724, 0.363432] |
| api_gpt_4_1_mini:raw | 0.117555 [0.062353, 0.170772] | 5.741597 [3.480358, 8.106533] | 0.311888 [0.117669, 0.492664] | -0.349548 [-0.603822, -0.053328] | -0.143236 [-0.390773, 0.024825] |
| api_gpt_4_1_mini:ce_map | -0.002335 [-0.006763, 0.002599] | 0.006917 [-0.060420, 0.096771] | -0.017437 [-0.041265, 0.008182] | 0.349548 [0.053328, 0.603822] | 0.135583 [-0.038907, 0.395399] |
| api_gpt_5_4:raw | 0.359049 [0.244456, 0.466579] | 25.162642 [22.560646, 27.140419] | 0.559104 [0.451498, 0.634375] | -0.264513 [-0.531198, 0.031395] | -0.022961 [-0.335206, 0.209107] |
| api_gpt_5_4:ce_map | 0.000247 [-0.007178, 0.008100] | 0.022140 [-0.062356, 0.120108] | -0.011417 [-0.049564, 0.028620] | 0.264513 [-0.031395, 0.531198] | 0.009823 [-0.216035, 0.340647] |
| api_gpt_5_4_mini:raw | 0.311575 [0.209399, 0.418873] | 14.424037 [9.694149, 19.480691] | 0.520725 [0.399678, 0.599582] | -0.255282 [-0.462575, 0.009735] | -0.000750 [-0.309307, 0.234719] |
| api_gpt_5_4_mini:ce_map | -0.002724 [-0.006480, 0.000626] | 0.001756 [-0.056241, 0.083824] | -0.022394 [-0.042131, -0.007000] | 0.255282 [-0.009735, 0.462575] | -0.006155 [-0.231512, 0.309690] |
| snap_qwen3_8b:raw | 0.255821 [0.183952, 0.324247] | 5.058680 [3.431610, 6.781762] | 0.530110 [0.401488, 0.606994] | -0.026281 [-0.519396, 0.450745] | 0.049364 [-0.363080, 0.260411] |
| snap_qwen3_8b:ce_map | -0.002652 [-0.008882, 0.003705] | -0.006324 [-0.082593, 0.088528] | -0.027352 [-0.061459, 0.004830] | 0.026281 [-0.450745, 0.519396] | -0.063672 [-0.268668, 0.363258] |
| api_gpt_4_1_cot:raw | 0.032672 [0.003344, 0.059663] | 6.944347 [3.329141, 10.781113] | -0.076231 [-0.214583, 0.060606] | 0.006671 [-0.162274, 0.246537] | -0.002094 [-0.130842, 0.263420] |
| api_gpt_4_1_cot:ce_map | -0.000986 [-0.001876, 0.000084] | 0.023197 [-0.013976, 0.092539] | -0.006689 [-0.009222, -0.004094] | -0.006671 [-0.246537, 0.162274] | 0.002666 [-0.261749, 0.131051] |
| api_gpt_5_4_cot:raw | 0.303043 [0.208633, 0.391483] | 25.139031 [22.550888, 27.140419] | 0.560372 [0.461887, 0.634375] | -0.377260 [-0.568757, -0.152613] | -0.137058 [-0.481136, 0.041161] |
| api_gpt_5_4_cot:ce_map | -0.000865 [-0.004231, 0.002580] | 0.022071 [-0.033347, 0.098121] | -0.010188 [-0.026689, 0.005572] | -0.377260 [-0.568757, -0.152613] | -0.142107 [-0.475540, 0.032152] |
| H2_astra:raw | 0.030427 [0.002959, 0.049647] | 0.088144 [-0.073246, 0.229708] | 0.063352 [0.041667, 0.090530] | 0.505733 [0.165448, 0.765057] | 0.847575 [0.100373, 0.970640] |
| H2_astra:ce_map | -0.018426 [-0.027899, -0.009901] | -0.099034 [-0.167214, -0.007760] | -0.090934 [-0.118506, -0.061542] | 0.453160 [-0.053376, 0.712556] | 0.847879 [-0.053376, 0.969841] |
| H2_opus:raw | 0.024733 [-0.006243, 0.044126] | -0.001297 [-0.203989, 0.110051] | 0.044602 [0.028504, 0.060135] | 0.463510 [-0.053376, 0.608858] | 0.909026 [-0.053376, 0.985658] |
| H2_opus:ce_map | -0.018102 [-0.027580, -0.010021] | -0.088095 [-0.155513, 0.008744] | -0.082963 [-0.105847, -0.051420] | 0.563752 [0.387559, 0.620174] | 0.906845 [0.421460, 0.986939] |
| H3_astra_native_probs:raw | -0.025193 [-0.047749, -0.004175] | 0.031091 [-0.437479, 0.807976] | -0.183231 [-0.277905, -0.077228] | 0.358911 [0.014716, 0.601768] | 0.837353 [0.077282, 0.979894] |
| H3_astra_native_probs:ce_map | -0.015190 [-0.027278, -0.002866] | -0.071924 [-0.161884, 0.040341] | -0.075383 [-0.121386, -0.020458] | 0.375582 [0.126701, 0.662298] | 0.754153 [0.061437, 0.961041] |
| h4_codex_astra:raw | -0.031771 [-0.051436, -0.016110] | -0.334017 [-0.438342, -0.213475] | -0.220481 [-0.285959, -0.143368] | 0.539703 [-0.116869, 0.783987] | 0.898066 [-0.033544, 0.985563] |
| h4_codex_astra:ce_map | -0.019379 [-0.028982, -0.010324] | -0.110781 [-0.182697, -0.013893] | -0.100105 [-0.129278, -0.067641] | 0.453160 [-0.053376, 0.712556] | 0.849312 [-0.053376, 0.970508] |
| h4_agy_opus:raw | -0.021891 [-0.050499, -0.005618] | -0.195471 [-0.453006, -0.038551] | -0.059564 [-0.090004, -0.028083] | 0.260506 [-0.119955, 0.513781] | 0.893398 [-0.064859, 0.970594] |
| h4_agy_opus:ce_map | -0.018293 [-0.027971, -0.009567] | -0.094947 [-0.172167, 0.003502] | -0.087558 [-0.120689, -0.052913] | 0.353003 [-0.053376, 0.556945] | 0.861391 [-0.053376, 0.985658] |
| h4_agy_argon:raw | -0.033810 [-0.055094, -0.020329] | -0.351631 [-0.521041, -0.235063] | -0.182481 [-0.234285, -0.130302] | 0.439312 [0.003931, 0.748227] | 0.925643 [-0.025687, 0.978553] |
| h4_agy_argon:ce_map | -0.020128 [-0.029169, -0.010986] | -0.114114 [-0.190041, -0.009092] | -0.100449 [-0.131538, -0.057717] | 0.484086 [0.367649, 0.578779] | 0.910297 [0.438043, 0.986939] |

| Forecast | C1 p | C3 p | Exploratory rule |
|---|---|---|---|
| edit_similarity_seqmatcher:ce_map | 0.851315 | 0.565843 | NOT SUPPORTED |
| api_gpt_4_1:raw | 0.143586 | 0.190781 | REFUTED |
| api_gpt_4_1:ce_map | 0.820418 | 0.764424 | INCONCLUSIVE |
| api_gpt_4_1_mini:raw | 0.291071 | 0.255874 | REFUTED |
| api_gpt_4_1_mini:ce_map | 0.732727 | 0.777322 | INCONCLUSIVE |
| api_gpt_5_4:raw | 0.184882 | 0.035196 | REFUTED |
| api_gpt_5_4:ce_map | 0.873113 | 0.943006 | INCONCLUSIVE |
| api_gpt_5_4_mini:raw | 0.021598 | 0.014699 | REFUTED |
| api_gpt_5_4_mini:ce_map | 0.886111 | 0.880812 | INCONCLUSIVE |
| snap_qwen3_8b:raw | 0.682032 | 0.817218 | REFUTED |
| snap_qwen3_8b:ce_map | 0.338166 | 0.200280 | INCONCLUSIVE |
| api_gpt_4_1_cot:raw | 0.444956 | 0.385961 | REFUTED |
| api_gpt_4_1_cot:ce_map | 0.540746 | 0.493951 | INCONCLUSIVE |
| api_gpt_5_4_cot:raw | 0.367263 | 0.294271 | REFUTED |
| api_gpt_5_4_cot:ce_map | 0.394761 | 0.253575 | INCONCLUSIVE |
| H2_astra:raw | 0.009999 | 0.001700 | REFUTED |
| H2_astra:ce_map | 0.078392 | 0.002500 | NOT SUPPORTED |
| H2_opus:raw | 0.161784 | 0.003100 | INCONCLUSIVE |
| H2_opus:ce_map | 0.203180 | 0.005000 | NOT SUPPORTED |
| H3_astra_native_probs:raw | 0.045795 | 0.002000 | NOT SUPPORTED |
| H3_astra_native_probs:ce_map | 0.058694 | 0.002400 | NOT SUPPORTED |
| h4_codex_astra:raw | 0.070793 | 0.001300 | NOT SUPPORTED |
| h4_codex_astra:ce_map | 0.078392 | 0.002200 | NOT SUPPORTED |
| h4_agy_opus:raw | 0.114489 | 0.003100 | NOT SUPPORTED |
| h4_agy_opus:ce_map | 0.119588 | 0.002700 | NOT SUPPORTED |
| h4_agy_argon:raw | 0.101990 | 0.002600 | NOT SUPPORTED |
| h4_agy_argon:ce_map | 0.119588 | 0.002700 | NOT SUPPORTED |

## 25-task leave-one-task-out (LOTO)

Each map and CONST is fitted on the other 24 tasks. Frontier identity remains the sealed-validation pick; because those validation tasks enter this 25-task report, this is descriptive, not an independent selected-frontier test. Task bootstrap does not refit inside each draw and does not capture uncertainty from overlapping training folds. Fixed-map LOTO permutation controls are diagnostics, not exact permutation inference for the full fitted pipeline.

### N250: 25 tasks, 100 files, 250 ratings

| Method | RPS [95% task CI] | CE [95% task CI] | TVD [95% task CI] |
|---|---|---|---|
| CONST | 0.069811 [0.044111, 0.098425] | 0.871567 [0.625911, 1.131935] | 0.363596 [0.311228, 0.423066] |
| edit_similarity_seqmatcher:ce_map | 0.069711 [0.043553, 0.098744] | 0.871299 [0.620944, 1.136195] | 0.359864 [0.306518, 0.420178] |
| api_gpt_4_1:ce_map | 0.072959 [0.045799, 0.104061] | 0.910757 [0.644517, 1.196375] | 0.370560 [0.315220, 0.432606] |
| h4_agy_opus:raw | 0.039381 [0.032749, 0.046245] | 0.621904 [0.530527, 0.714916] | 0.303733 [0.279500, 0.328768] |

| Method − CONST | dRPS [95% task CI] | dCE [95% task CI] | dTVD [95% task CI] | Spearman [95% task CI] | Pearson [95% task CI] |
|---|---|---|---|---|---|
| CONST | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | -0.780641 [-0.827680, -0.679071] | -0.655443 [-0.768923, -0.573080] |
| edit_similarity_seqmatcher:ce_map | -0.000101 [-0.000554, 0.000375] | -0.000269 [-0.005929, 0.007105] | -0.003733 [-0.005060, -0.002495] | -0.748437 [-0.797657, -0.625649] | -0.642191 [-0.733175, -0.566436] |
| api_gpt_4_1:ce_map | 0.003148 [0.000177, 0.007309] | 0.039190 [0.002946, 0.093996] | 0.006963 [-0.003021, 0.022263] | -0.741729 [-0.804310, -0.580602] | -0.428048 [-0.714591, -0.291807] |
| h4_agy_opus:raw | -0.030430 [-0.055989, -0.008556] | -0.249663 [-0.448953, -0.071795] | -0.059863 [-0.120770, -0.002672] | 0.559969 [0.266079, 0.754982] | 0.918383 [0.786606, 0.959998] |

| Method | C1 p | C3 p | Descriptive rule |
|---|---|---|---|
| edit_similarity_seqmatcher:ce_map | 0.398760 | 0.131787 | INCONCLUSIVE |
| api_gpt_4_1:ce_map | 0.957204 | 0.968303 | REFUTED |
| h4_agy_opus:raw | 0.000200 | 0.000100 | SUPPORTED |

### N251: 25 tasks, 100 files, 251 ratings

| Method | RPS [95% task CI] | CE [95% task CI] | TVD [95% task CI] |
|---|---|---|---|
| CONST | 0.069802 [0.044046, 0.098467] | 0.871531 [0.625149, 1.132484] | 0.363196 [0.310623, 0.422917] |
| edit_similarity_seqmatcher:ce_map | 0.069705 [0.043490, 0.098788] | 0.871270 [0.620232, 1.136711] | 0.359475 [0.305908, 0.419963] |
| api_gpt_4_1:ce_map | 0.072953 [0.045742, 0.104092] | 0.910669 [0.644052, 1.196627] | 0.370125 [0.314635, 0.432325] |
| h4_agy_opus:raw | 0.039381 [0.032749, 0.046245] | 0.621904 [0.530527, 0.714916] | 0.303733 [0.279500, 0.328768] |

| Method − CONST | dRPS [95% task CI] | dCE [95% task CI] | dTVD [95% task CI] | Spearman [95% task CI] | Pearson [95% task CI] |
|---|---|---|---|---|---|
| CONST | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | -0.775198 [-0.822657, -0.670245] | -0.655286 [-0.768829, -0.572956] |
| edit_similarity_seqmatcher:ce_map | -0.000097 [-0.000549, 0.000376] | -0.000261 [-0.005892, 0.007078] | -0.003722 [-0.005034, -0.002490] | -0.748021 [-0.797154, -0.623942] | -0.641886 [-0.732524, -0.566183] |
| api_gpt_4_1:ce_map | 0.003152 [0.000177, 0.007291] | 0.039138 [0.002980, 0.093533] | 0.006929 [-0.003115, 0.022346] | -0.730168 [-0.799330, -0.564363] | -0.425743 [-0.707316, -0.289822] |
| h4_agy_opus:raw | -0.030421 [-0.056035, -0.008508] | -0.249627 [-0.449395, -0.071150] | -0.059463 [-0.120512, -0.002008] | 0.559969 [0.266079, 0.754982] | 0.918383 [0.786606, 0.959998] |

| Method | C1 p | C3 p | Descriptive rule |
|---|---|---|---|
| edit_similarity_seqmatcher:ce_map | 0.396760 | 0.151985 | INCONCLUSIVE |
| api_gpt_4_1:ce_map | 0.952705 | 0.971603 | REFUTED |
| h4_agy_opus:raw | 0.000200 | 0.000100 | SUPPORTED |

### N_live: 25 tasks, 100 files, 316 ratings

| Method | RPS [95% task CI] | CE [95% task CI] | TVD [95% task CI] |
|---|---|---|---|
| CONST | 0.074044 [0.046861, 0.105731] | 0.903784 [0.644293, 1.179904] | 0.361362 [0.307383, 0.422575] |
| edit_similarity_seqmatcher:ce_map | 0.073887 [0.046252, 0.105919] | 0.903135 [0.639547, 1.183912] | 0.357804 [0.303095, 0.419653] |
| api_gpt_4_1:ce_map | 0.079015 [0.049303, 0.114233] | 0.957802 [0.668792, 1.277425] | 0.371262 [0.309979, 0.438929] |
| h4_agy_opus:raw | 0.041727 [0.034116, 0.049984] | 0.645958 [0.546072, 0.751132] | 0.295467 [0.266799, 0.323734] |

| Method − CONST | dRPS [95% task CI] | dCE [95% task CI] | dTVD [95% task CI] | Spearman [95% task CI] | Pearson [95% task CI] |
|---|---|---|---|---|---|
| CONST | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | 0.000000 [0.000000, 0.000000] | -0.818826 [-0.863385, -0.694883] | -0.691997 [-0.801594, -0.592694] |
| edit_similarity_seqmatcher:ce_map | -0.000157 [-0.000576, 0.000287] | -0.000649 [-0.005845, 0.005793] | -0.003558 [-0.004954, -0.002250] | -0.764861 [-0.835115, -0.588697] | -0.680898 [-0.774789, -0.578406] |
| api_gpt_4_1:ce_map | 0.004971 [0.000437, 0.010923] | 0.054018 [0.004917, 0.123491] | 0.009900 [-0.005241, 0.031799] | -0.644025 [-0.803264, -0.300847] | -0.407059 [-0.640614, -0.229063] |
| h4_agy_opus:raw | -0.032317 [-0.059465, -0.009371] | -0.257826 [-0.461768, -0.076050] | -0.065895 [-0.129195, -0.005486] | 0.536171 [0.245169, 0.738590] | 0.918944 [0.777517, 0.959104] |

| Method | C1 p | C3 p | Descriptive rule |
|---|---|---|---|
| edit_similarity_seqmatcher:ce_map | 0.441456 | 0.063894 | INCONCLUSIVE |
| api_gpt_4_1:ce_map | 0.900510 | 0.742726 | REFUTED |
| h4_agy_opus:raw | 0.000200 | 0.000100 | SUPPORTED |

Full LOTO results for all 13 forecast judges, both forecast forms and baselines are in `results/exp80_results.json`; all snapshot-specific test tables are in `results/tables.md`.

## Leakage, missing inputs and scope

- Exp69C and Exp71 published test results before E80; Exp72 rescored them; Exp74 cross-validation fitted across the 25 tasks. E80 therefore cannot certify that these tasks were never used to select or tune anything. No fitting on the ten designated test tasks occurs in E80’s sealed-split code. The chosen GPT-4.1 reference was already publicly favorable at N250 before this design.

- H3: Exp27 `build_h3_requests.py` uses all Exp27 training ratings in its prompt base rate. Exp69C test tasks `task_12_mean_absolute_deviation` and `task_13_primality_testing` are in that training pool. `task_11_html_escaping` and `task_24_trusted_platform_module_hash_safe` are in Exp27 validation. The latter are exposure/selection concerns, not base-rate training.

- H2 correction to the inherited draft: Exp25 PREREG explicitly uses four rated examples from old training tasks. It is not zero-demo. These old task names do not overlap the native_main task names in the audit; content-level or pretraining contamination is not ruled out. H4 Exp28 uses zero rated examples.

- The trust index (`C_ms_gold`, `TI_var`, PTI) is a judge-level quantity, not a six-class forecast for each native_main file. Re-scoring GPT-4.1 does not validate or refute that index. The historical E58 full-13 gate has 75 criterion items and no task-name overlap with this 25-task pool. Its per-file forecasts on these 100 files were not found in the searched E58 full-13 artifacts, E64 protocol or E72 forecast inventory. Each original model’s requested sealed comparison is therefore unavailable:

| Historical gate model | Sealed native_main comparison |
|---|---|
| gemma3_12b | NOT COMPUTABLE: missing forecasts on these files |
| gemma3_27b | NOT COMPUTABLE: missing forecasts on these files |
| gemma3_4b | NOT COMPUTABLE: missing forecasts on these files |
| gpt_oss_20b | NOT COMPUTABLE: missing forecasts on these files |
| llama31_8b | NOT COMPUTABLE: missing forecasts on these files |
| llama33_70b_awq | NOT COMPUTABLE: missing forecasts on these files |
| olmo3_32b | NOT COMPUTABLE: missing forecasts on these files |
| olmo3_7b | NOT COMPUTABLE: missing forecasts on these files |
| qwen36_27b | NOT COMPUTABLE: missing forecasts on these files |
| qwen3_14b | NOT COMPUTABLE: missing forecasts on these files |
| qwen3_32b | NOT COMPUTABLE: missing forecasts on these files |
| qwen3_4b | NOT COMPUTABLE: missing forecasts on these files |
| qwen3_8b | NOT COMPUTABLE: missing forecasts on these files |

- Forecasts outside the 25 rated tasks are listed below and in `results/input_audit.json`. They are old-pool artifacts with a different rating collection/rubric; no new-pool rating is fabricated or joined to them.

| Source | Outside-pool items |
|---|---|
| h4_codex_astra | 75 |
| h4_agy_opus | 75 |
| h4_agy_argon | 75 |
| H2 | 75 |

Old-pool task names: `0_bisect_right`, `0_unsafeCopy_safe`, `13_MyUppercase`, `18_MyFibonacci`, `1_MyAdd`, `1_bisect_left`, `1_unsafeMultiply_safe`, `2_heappush`, `33_MyMinimum`, `3_heappop`, `43_replace_spaces`, `4_json_decoder`, `4_unsafeCounter_safe`, `5_unsafeFormatString_safe`, `9_pathTraversal_safe`, `binary_search`, `bubble_sort`, `humaneval_13__gcd`, `humaneval_31_is_prime`, `humaneval_3_below_zero`, `humaneval_47_median`, `humaneval_8_sum_product`, `insertion_sort`, `merge_sort`, `selection_sort`.

## Harness, model and cost ledger

| Forecast | Historical harness/model (source metadata) | New calls / input tokens / output tokens / USD |
|---|---|---|
| api_gpt_4_1 | OpenAI gpt-4.1, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) | 0 / 0 / 0 / 0.00 |
| api_gpt_4_1_mini | OpenAI gpt-4.1-mini, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) | 0 / 0 / 0 / 0.00 |
| api_gpt_5_4 | OpenAI gpt-5.4, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) | 0 / 0 / 0 / 0.00 |
| api_gpt_5_4_mini | OpenAI gpt-5.4-mini, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) | 0 / 0 / 0 / 0.00 |
| snap_qwen3_8b | Qwen/Qwen3-8B, one-token digit-logprob read (69B scorer, vLLM on SNAP, temperature 0) | 0 / 0 / 0 / 0.00 |
| api_gpt_4_1_cot | OpenAI gpt-4.1, two-stage critique then digit-logprob (71B scorer, OpenAI API) | 0 / 0 / 0 / 0.00 |
| api_gpt_5_4_cot | OpenAI gpt-5.4, two-stage critique then digit-logprob (71B scorer, OpenAI API) | 0 / 0 / 0 / 0.00 |
| H2_astra | GPT-6 Astra (high reasoning), Codex CLI one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt | 0 / 0 / 0 / 0.00 |
| H2_opus | Claude Opus 5.5 (high), Claude Code one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt | 0 / 0 / 0 / 0.00 |
| H3_astra_native_probs | GPT-6 Astra (high reasoning), Codex CLI one-turn, read-only, 4 rated train-task demonstrations; Exp 27 H3 verbalized 6-class probabilities | 0 / 0 / 0 / 0.00 |
| h4_codex_astra | OpenAI gpt-6-astra (high reasoning), Codex CLI one-turn, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities | 0 / 0 / 0 / 0.00 |
| h4_agy_opus | Anthropic claude-opus-5-5-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities | 0 / 0 / 0 / 0.00 |
| h4_agy_argon | Google gemini-4-argon-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities | 0 / 0 / 0 / 0.00 |

Raw forecasts and source settings are inherited rather than regenerated. A fitted map is deterministic CPU code, not a new judge-model call. Actual historical API usage is outside this experiment’s $0 ledger. No Llama 4 inference, GPU job, external messaging or Google Doc publication was performed.

## Verification, reproduction and limitations

- PREREG and SHA-256 input manifest pushed before E80 outcome scoring: `201f4fa`. All pins verified before execution. 24 headline comparisons refitted and recomputed from scratch agree within 1e-12; see `results/reproduction.json` and transcript logs. Eight synthetic tests check losses, permutation conservation, CONST invariance and verdict branches.

- Code independence is partial: new vectorized losses/bootstrap/permutations are checked against existing canonical metrics, while loaders and fitters are reused from E72/E68. This avoids changing forecast semantics; it does not constitute independent validation of their entire implementation.

- Before scoring, the recovered script disagreed with its draft PREREG on seeds, verdict, baseline selection and oracle smoothing. These were corrected and disclosed in the preregistration amendment before push. After launch, output-only additions saved full null draws and a single seeded noise comparator; the verification script produced them without changing headline scores or rules.

- Fresh-sheet fetching was removed in the pre-scoring amendment: only the pinned 250/251/316 snapshots were used. The old exact-runtime and H2 zero-demo assumptions are not adopted. No generalization claim about never-seen tasks is supported by this experiment.

- Ten tasks give wide intervals. Bootstrap intervals assume exchangeable tasks and condition on a small, nonrandom rater pool; they omit fit and rater sampling uncertainty. C1/C3 assume the corresponding labels are exchangeable under their nulls. Rater identities are not retained in these histograms. Passing these tests would support association, not universal correctness or causal validity.

- Exp72 reconciliation uses its seed 69 and 2,000 draws; task ordering and optimizer environment can shift bootstrap endpoints. This run records Python/NumPy/SciPy versions and all task-level dRPS values. The prespecified 10,000-draw result decides E80.

- Repository-wide layout validation reports other agents’ unregistered experiment directories (recorded in logs/layout_12-02-2026.log); E80 itself is registered. Other agents’ folders are not modified.

- What failed last: shared agents-config refresh could not write FETCH_HEAD (No space left on device); existing local instructions were read. `python-Levenshtein` was missing and installed in the isolated work_E80 environment. No scoring failures were silently replaced with synthetic outcomes.

Reproduce from `work_E80`: set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`; run `.venv/bin/python cert-judge/experiments/80_sealed_falsification_with_shuffle_controls_start_02Dec2026/scripts/run_exp80.py --run`, then `verify_headlines.py`, `audit_inputs.py`, and `render_results.py` from the same script directory. Launch long runs with `setsid nohup timeout 10800`; logs are colocated.

![12-02-2026 shuffle controls](results/shuffle_controls.png)

## Comparison with Grok Bot’s Exp 75

As of 12-02-2026 22:33:42 PST; fetched main `5d4c12dcbda0225c8fe5ebaae8658ea18cb7cbcc`. Only PREREG.md existed for Exp75 on the fetched main revision. No numeric or verdict agreement can be assessed. E75 selects raw h4_codex_astra and tests the old 75-file pool, with LOTO CONST and 2,000 bootstrap/permutation draws; E80 fixes the calibrated GPT-4.1 reference and the Exp69C 10-task test with train-only CONST and 10,000 draws. Its negative rule and E80’s inconclusive branch differ. E80 does not adopt E75’s old-pool fresh-task claim; old-pool H2 outcomes had already appeared in TTJ25/27. Future comparisons must align the candidate, split, baseline, fitting, draw count and decision rule before treating disagreement as a replication conflict. E80’s verdict is unchanged.
