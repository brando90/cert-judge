# 12-02-2026 — E84: open-weight, frontier and API judges on the same files
Date: 12-02-2026. As of 2026-12-02T23:07:11.381961-08:00. Lane: personal-codex. Author/harness: Codex experiment agent for ub9sc (ultimate_brando9); model gpt-6-astra, configured effort ultra (verified from the running Codex process and its configuration). Numerical analysis: deterministic CPU Python, no model call. Judge inference is model reading, no Lean checks, no differential testing (no DT).
**H1: NOT SUPPORTED. H2: SUPPORTED.** These are the literal preregistered decisions. Local F1 was selected on validation as `Qwen3-32B__PH4_F1`; frontier comparator was `h4_agy_opus`. H2's validation-selected paired model is `Qwen3-32B__PH4_F1`.
H1 sealed-test open minus frontier RPS: **0.00728 [-0.01424, 0.03539]**; noninferiority margin +0.003, upper bound must be strictly below the margin.
H2 sealed-test native minus verbalized RPS: **-0.10912 [-0.17419, -0.04524]**; superiority requires upper bound below zero.
A failure to establish noninferiority is not proof of inferiority. These judge–human comparisons do not establish that a label-free certification proxy is correct; this experiment measures forecast quality, not proxy selection validity.
## Primary comparison
100 files / 25 tasks / 316 non-A1 ratings; sealed Exp 69C split: 10 train / 5 validation / 10 test tasks. Headline: 40 files / 10 test tasks. Historical test tasks have been reused in prior experiments. Original VeriBench human-rating packet; no new benchmark release or proof run. RPS = normalized expected individual-rating ranked probability score, CE = cross-entropy in nats, TVD = total variation distance against the item histogram. Lower is better. Equal item weights within each task and equal task weights. Every interval is a 95% task-cluster percentile bootstrap, 10,000 draws, seed 84; p-val=n/a. Correlations are secondary.
| Method | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson |
|---|---|---|---|---|---|
| CONST | 0.05582 [0.03403, 0.08815] | 0.73407 [0.47687, 1.10877] | 0.38456 [0.35417, 0.42585] | undefined | undefined |
| length_ratio_baseline | 0.05172 [0.02964, 0.08553] | 0.74188 [0.44303, 1.20908] | 0.36870 [0.33362, 0.41614] | 0.42676 [0.27083, 0.68694] | 0.71755 [0.60633, 0.80907] |
| ref_gpt41_cemap | 0.05290 [0.02911, 0.08760] | 0.73559 [0.42978, 1.17064] | 0.36206 [0.30811, 0.41250] | 0.24961 [-0.07998, 0.44226] | 0.19356 [-0.06932, 0.35477] |
| selected_frontier | 0.03393 [0.02545, 0.04547] | 0.53860 [0.41952, 0.70097] | 0.32500 [0.28925, 0.36292] | 0.26051 [-0.12812, 0.52243] | 0.89340 [-0.08491, 0.97120] |
| selected_open_F1 | 0.04122 [0.01318, 0.07720] | 0.60203 [0.26059, 1.04417] | 0.27051 [0.19008, 0.36528] | 0.30772 [-0.17359, 0.67917] | 0.53371 [-0.16331, 0.77870] |
| selected_paired_F2 | 0.15034 [0.09456, 0.20404] | 2.94711 [1.43274, 5.33854] | 0.55292 [0.36583, 0.72667] | 0.03119 [-0.46479, 0.48285] | 0.08506 [-0.16233, 0.47142] |

## Model and output-format comparisons
PH4 preserves the same full source, reference, candidate, rubric and conventions. F1 requests one digit and reads its six native probabilities. F2 requests structured JSON probabilities plus a rationale. F3 is the scalar from that F2 response, converted to a distribution; it is not an independent scalar-only prompt. P69 has a shorter rubric and capped input text, so cross-family comparisons are descriptive and cannot isolate format. API F1 is top-5 truncated-support and is excluded from the primary format hypothesis.
| Method | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson |
|---|---|---|---|---|---|
| CONST | 0.05582 [0.03403, 0.08815] | 0.73407 [0.47687, 1.10877] | 0.38456 [0.35417, 0.42585] | undefined | undefined |
| length_ratio_baseline | 0.05172 [0.02964, 0.08553] | 0.74188 [0.44303, 1.20908] | 0.36870 [0.33362, 0.41614] | 0.42676 [0.27083, 0.68694] | 0.71755 [0.60633, 0.80907] |
| ref_gpt41_cemap | 0.05290 [0.02911, 0.08760] | 0.73559 [0.42978, 1.17064] | 0.36206 [0.30811, 0.41250] | 0.24961 [-0.07998, 0.44226] | 0.19356 [-0.06932, 0.35477] |
| h4_codex_astra::raw | 0.02405 [0.00421, 0.05057] | 0.40006 [0.11665, 0.77874] | 0.16408 [0.07737, 0.27234] | 0.53970 [-0.11957, 0.78154] | 0.89807 [-0.05627, 0.98565] |
| h4_agy_opus::raw | 0.03393 [0.02545, 0.04547] | 0.53860 [0.41952, 0.70097] | 0.32500 [0.28925, 0.36292] | 0.26051 [-0.12812, 0.52243] | 0.89340 [-0.08491, 0.97120] |
| h4_agy_argon::raw | 0.02201 [0.00728, 0.04115] | 0.38244 [0.18153, 0.63922] | 0.20208 [0.13416, 0.27950] | 0.43931 [0.01382, 0.75191] | 0.92564 [-0.02096, 0.97864] |
| Kimi K3__PH4_F1::raw | 0.03219 [0.00428, 0.07051] | 0.56424 [0.12754, 1.15845] | 0.19375 [0.08894, 0.33997] | 0.11610 [-0.27091, 0.43761] | 0.86724 [-0.15054, 0.98221] |
| Kimi K3__PH4_F2::raw | 0.07850 [0.07365, 0.08401] | 0.97950 [0.91106, 1.06091] | 0.54333 [0.48741, 0.59050] | -0.01082 [-0.47050, 0.45136] | 0.77147 [-0.54823, 0.95670] |
| Kimi K3__PH4_F2_renorm::raw | 0.07850 [0.07365, 0.08401] | 0.97950 [0.91106, 1.06091] | 0.54333 [0.48741, 0.59050] | -0.01082 [-0.47050, 0.45136] | 0.77147 [-0.54823, 0.95670] |
| Kimi K3__PH4_F3_gauss075::raw | 0.11168 [0.10097, 0.12188] | 1.33036 [1.24485, 1.41548] | 0.64314 [0.55308, 0.71818] | -0.07658 [-0.51656, 0.19163] | 0.62337 [-0.53840, 0.87617] |
| Kimi K3__PH4_F3_onehot::raw | 0.16417 [0.14542, 0.18167] | 22.33508 [19.22659, 25.04061] | 0.80833 [0.69583, 0.90625] | -0.07658 [-0.51656, 0.19163] | 0.51591 [-0.53840, 0.80912] |
| Qwen3-14B__PH4_F1::raw | 0.04637 [0.00675, 0.09508] | 1.09191 [0.16333, 2.31219] | 0.23364 [0.09327, 0.40516] | 0.19273 [-0.24568, 0.50790] | 0.51916 [-0.26795, 0.73170] |
| Qwen3-14B__PH4_F2::raw | 0.11302 [0.07585, 0.14996] | 2.04121 [0.99904, 3.59621] | 0.55833 [0.39874, 0.69750] | 0.24245 [-0.25937, 0.51126] | 0.28516 [-0.27054, 0.45350] |
| Qwen3-14B__PH4_F2_renorm::raw | 0.11302 [0.07585, 0.14996] | 2.04121 [0.99904, 3.59621] | 0.55833 [0.39874, 0.69750] | 0.24245 [-0.25937, 0.51126] | 0.28516 [-0.27054, 0.45350] |
| Qwen3-14B__PH4_F3_gauss075::raw | 0.12774 [0.08758, 0.16920] | 1.60271 [1.12125, 2.12464] | 0.62545 [0.50833, 0.72987] | 0.24608 [-0.30245, 0.57800] | 0.29800 [-0.25801, 0.48464] |
| Qwen3-14B__PH4_F3_onehot::raw | 0.17083 [0.11292, 0.22667] | 19.22659 [13.64282, 24.00445] | 0.69583 [0.49375, 0.86875] | 0.24608 [-0.30245, 0.57800] | 0.28578 [-0.27336, 0.46072] |
| Qwen3-32B__PH4_F1::raw | 0.04122 [0.01318, 0.07720] | 0.60203 [0.26059, 1.04417] | 0.27051 [0.19008, 0.36528] | 0.30772 [-0.17359, 0.67917] | 0.53371 [-0.16331, 0.77870] |
| Qwen3-32B__PH4_F2::raw | 0.15034 [0.09456, 0.20404] | 2.94711 [1.43274, 5.33854] | 0.55292 [0.36583, 0.72667] | 0.03119 [-0.46479, 0.48285] | 0.08506 [-0.16233, 0.47142] |
| Qwen3-32B__PH4_F2_renorm::raw | 0.15034 [0.09456, 0.20404] | 2.94711 [1.43274, 5.33854] | 0.55292 [0.36583, 0.72667] | 0.03119 [-0.46479, 0.48285] | 0.08506 [-0.16233, 0.47142] |
| Qwen3-32B__PH4_F3_gauss075::raw | 0.18371 [0.11828, 0.25032] | 2.55337 [1.68269, 3.43188] | 0.62633 [0.47009, 0.78257] | 0.07798 [-0.39225, 0.51124] | 0.06502 [-0.16824, 0.49000] |
| Qwen3-32B__PH4_F3_onehot::raw | 0.22250 [0.13708, 0.30750] | 16.52105 [10.53433, 22.10482] | 0.59792 [0.38125, 0.80000] | 0.07798 [-0.39225, 0.51124] | 0.08174 [-0.15486, 0.48276] |
| Qwen3-8B__PH4_F1::raw | 0.16004 [0.13392, 0.18323] | 2.26919 [1.79993, 2.76678] | 0.76492 [0.64665, 0.85631] | -0.21654 [-0.72251, 0.33110] | -0.05613 [-0.71322, 0.29920] |
| Qwen3-8B__PH4_F2_renorm::raw | 0.28877 [0.20713, 0.38967] | 4.92662 [2.98501, 7.01796] | 0.75383 [0.65333, 0.85134] | -0.11563 [-0.35457, 0.17403] | -0.08530 [-0.30056, 0.08836] |
| Qwen3-8B__PH4_F3_gauss075::raw | 0.35641 [0.26320, 0.46041] | 6.03259 [3.87521, 8.71369] | 0.83441 [0.74496, 0.92214] | -0.17545 [-0.41770, 0.15845] | -0.10941 [-0.32865, 0.10053] |
| Qwen3-8B__PH4_F3_onehot::raw | 0.42167 [0.32042, 0.53501] | 23.37124 [20.49301, 25.78895] | 0.84583 [0.74167, 0.93333] | -0.17545 [-0.41770, 0.15845] | -0.10063 [-0.32337, 0.09977] |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F1::raw | 0.20243 [0.15262, 0.25741] | 4.06323 [2.99408, 5.26919] | 0.81919 [0.69133, 0.92484] | -0.12832 [-0.51336, 0.32024] | -0.02206 [-0.39810, 0.21337] |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F2_renorm::raw | 0.21080 [0.16514, 0.25285] | 2.51036 [1.69609, 3.77829] | 0.76397 [0.65452, 0.85599] | -0.28245 [-0.63306, 0.14158] | -0.24305 [-0.50876, 0.19584] |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F3_gauss075::raw | 0.22713 [0.17281, 0.27840] | 2.93903 [2.20895, 3.62804] | 0.80768 [0.67636, 0.91981] | -0.27484 [-0.65106, 0.14991] | -0.17676 [-0.39307, 0.20159] |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F3_onehot::raw | 0.29333 [0.23167, 0.35167] | 25.50113 [22.73803, 27.63102] | 0.92292 [0.82292, 1.00000] | -0.27484 [-0.65106, 0.14991] | -0.17676 [-0.39307, 0.20159] |
| h4_codex_astra__F3_onehot::raw | 0.03167 [0.00500, 0.06417] | 4.02952 [0.69078, 8.00148] | 0.14583 [0.02500, 0.28958] | 0.45316 [-0.05338, 0.71256] | 0.84750 [-0.05338, 0.96967] |
| h4_codex_astra__F3_gauss075::raw | 0.03473 [0.02118, 0.05121] | 0.55311 [0.39243, 0.75713] | 0.31638 [0.28056, 0.35766] | 0.45316 [-0.05338, 0.71256] | 0.87373 [-0.05338, 0.98131] |
| h4_agy_opus__F3_onehot::raw | 0.02667 [0.00500, 0.05583] | 3.33875 [0.69078, 6.73506] | 0.12083 [0.02500, 0.24375] | 0.35300 [-0.05338, 0.55426] | 0.88033 [-0.05338, 0.98607] |
| h4_agy_opus__F3_gauss075::raw | 0.03157 [0.02108, 0.04625] | 0.52423 [0.39243, 0.71714] | 0.30676 [0.26420, 0.35351] | 0.35300 [-0.05338, 0.55426] | 0.89117 [-0.05338, 0.98607] |
| h4_agy_argon__F3_onehot::raw | 0.02667 [0.00125, 0.06167] | 3.33875 [0.17269, 7.65610] | 0.12083 [0.00625, 0.27708] | 0.48409 [0.36765, 0.57878] | 0.90880 [0.43804, 0.98706] |
| h4_agy_argon__F3_gauss075::raw | 0.03141 [0.01924, 0.04811] | 0.51833 [0.37021, 0.72125] | 0.30299 [0.27431, 0.33890] | 0.48409 [0.36765, 0.57878] | 0.91273 [0.43804, 0.98706] |

## Paired differences
Positive difference means the first method has greater loss. Every complete model is retained; per-model intervals are exploratory, unadjusted for multiplicity. The primary decision uses the validation-selected model.
### sealed: native minus verbalized

| Model | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |
|---|---|---|---|
| Kimi K3__PH4_F1 | -0.04632 [-0.07252, -0.01015] | -0.41526 [-0.80351, 0.12029] | -0.34958 [-0.49604, -0.15331] |
| Qwen3-14B__PH4_F1 | -0.06665 [-0.11043, -0.01343] | -0.94930 [-1.71670, 0.03400] | -0.32470 [-0.52708, -0.08138] |
| Qwen3-32B__PH4_F1 | -0.10912 [-0.17419, -0.04524] | -2.34508 [-4.46218, -0.90957] | -0.28241 [-0.51227, -0.04694] |
| Kimi K3__PH4_F1 [renormalized sensitivity] | -0.04632 [-0.07252, -0.01015] | -0.41526 [-0.80351, 0.12029] | -0.34958 [-0.49604, -0.15331] |
| Qwen3-14B__PH4_F1 [renormalized sensitivity] | -0.06665 [-0.11043, -0.01343] | -0.94930 [-1.71670, 0.03400] | -0.32470 [-0.52708, -0.08138] |
| Qwen3-32B__PH4_F1 [renormalized sensitivity] | -0.10912 [-0.17419, -0.04524] | -2.34508 [-4.46218, -0.90957] | -0.28241 [-0.51227, -0.04694] |
| Qwen3-8B__PH4_F1 [renormalized sensitivity] | -0.12873 [-0.22040, -0.06136] | -2.65743 [-4.68996, -0.70777] | 0.01109 [-0.09148, 0.11220] |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F1 [renormalized sensitivity] | -0.00837 [-0.05586, 0.03598] | 1.55287 [0.22437, 2.90132] | 0.05522 [-0.00786, 0.11654] |
### loto: native minus verbalized

| Model | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |
|---|---|---|---|
| Kimi K3__PH4_F1 | -0.02649 [-0.04689, -0.00524] | 0.53702 [-0.28847, 1.57945] | -0.23709 [-0.34674, -0.12436] |
| Qwen3-14B__PH4_F1 | -0.05321 [-0.08969, -0.01927] | -1.39240 [-2.96532, -0.15538] | -0.22999 [-0.34974, -0.10743] |
| Qwen3-32B__PH4_F1 | -0.11200 [-0.14968, -0.07631] | -6.27666 [-9.31600, -3.67915] | -0.31767 [-0.42768, -0.20144] |
| Kimi K3__PH4_F1 [renormalized sensitivity] | -0.02649 [-0.04689, -0.00524] | 0.53702 [-0.28847, 1.57945] | -0.23709 [-0.34674, -0.12436] |
| Qwen3-14B__PH4_F1 [renormalized sensitivity] | -0.05321 [-0.08969, -0.01927] | -1.39240 [-2.96532, -0.15538] | -0.22999 [-0.34974, -0.10743] |
| Qwen3-32B__PH4_F1 [renormalized sensitivity] | -0.11200 [-0.14968, -0.07631] | -6.27666 [-9.31600, -3.67915] | -0.31767 [-0.42768, -0.20144] |
| Qwen3-8B__PH4_F1 [renormalized sensitivity] | -0.12306 [-0.17041, -0.08339] | -4.16527 [-6.78428, -1.92091] | -0.07345 [-0.14540, -0.00489] |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F1 [renormalized sensitivity] | -0.03378 [-0.06252, -0.00577] | 0.73422 [-0.32697, 1.60470] | 0.02200 [-0.01908, 0.06408] |

### Each primary local F1 versus validation-selected frontier

| Local minus frontier | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |
|---|---|---|---|
| Qwen3-8B__PH4_F1 | 0.12611 [0.09236, 0.15224] | 1.73059 [1.20266, 2.23112] | 0.43992 [0.30195, 0.53414] |
| Qwen3-14B__PH4_F1 | 0.01243 [-0.01955, 0.05199] | 0.55331 [-0.27033, 1.66406] | -0.09136 [-0.23851, 0.07936] |
| Qwen3-32B__PH4_F1 | 0.00728 [-0.01424, 0.03539] | 0.06343 [-0.17530, 0.37697] | -0.05449 [-0.13645, 0.03329] |

### Descriptive mean format difference across complete primary paired models

| Split | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |
|---|---|---|---|
| sealed | -0.08789 [-0.13174, -0.04136] | -1.64719 [-3.01758, -0.59656] | -0.30355 [-0.47830, -0.11863] |
| loto | -0.08261 [-0.11480, -0.05246] | -3.83453 [-5.66166, -2.25738] | -0.27383 [-0.37091, -0.17786] |

### Sealed selected methods versus baselines

| Method minus reference | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |
|---|---|---|---|
| selected_open_F1 minus CONST | -0.01461 [-0.02490, -0.00147] | -0.13204 [-0.23495, -0.01263] | -0.11406 [-0.17637, -0.04715] |
| selected_open_F1 minus length_ratio_baseline | -0.01051 [-0.01976, 0.00096] | -0.13985 [-0.24879, -0.01616] | -0.09819 [-0.15695, -0.03535] |
| selected_open_F1 minus ref_gpt41_cemap | -0.01168 [-0.02374, 0.00283] | -0.13356 [-0.26524, 0.01809] | -0.09156 [-0.16686, -0.00945] |
| selected_open_F1 minus selected_frontier | 0.00728 [-0.01424, 0.03539] | 0.06343 [-0.17530, 0.37697] | -0.05449 [-0.13645, 0.03329] |
| selected_paired_F2 minus CONST | 0.09451 [0.03706, 0.15383] | 2.21304 [0.82642, 4.32644] | 0.16835 [-0.01654, 0.34722] |
| selected_paired_F2 minus length_ratio_baseline | 0.09862 [0.04110, 0.15808] | 2.20523 [0.85377, 4.24438] | 0.18422 [-0.00220, 0.36438] |
| selected_paired_F2 minus ref_gpt41_cemap | 0.09744 [0.03887, 0.15640] | 2.21152 [0.86278, 4.25011] | 0.19085 [-0.00263, 0.36824] |
| selected_paired_F2 minus selected_frontier | 0.11641 [0.06047, 0.17179] | 2.40851 [0.91383, 4.75125] | 0.22792 [0.04583, 0.40417] |
| selected_frontier minus CONST | -0.02189 [-0.05028, -0.00547] | -0.19547 [-0.45001, -0.03762] | -0.05956 [-0.09051, -0.02832] |
| selected_frontier minus length_ratio_baseline | -0.01779 [-0.04505, -0.00155] | -0.20328 [-0.53312, -0.00603] | -0.04370 [-0.08137, -0.00811] |
| selected_frontier minus ref_gpt41_cemap | -0.01897 [-0.04928, 0.00106] | -0.19699 [-0.53919, 0.02669] | -0.03706 [-0.09134, 0.02795] |
| selected_frontier minus selected_frontier | 0.00000 [0.00000, 0.00000] | 0.00000 [0.00000, 0.00000] | 0.00000 [0.00000, 0.00000] |

## LOTO and fitted CE-map sensitivity
LOTO = leave-one-task-out. Each CE-map and CONST is fit on the other 24 tasks. Raw-model selectors are rerun using only the other 24 tasks. Sealed maps use only 10 train tasks; model selection uses five validation tasks. No map hyperparameters are tuned. Intervals condition on fitted maps and saved forecasts; overlapping LOTO training sets and prior H4 prompt development limit the interpretation of nominal intervals.
| Method | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson |
|---|---|---|---|---|---|
| CONST | 0.07404 [0.04610, 0.10624] | 0.90378 [0.63753, 1.18512] | 0.36136 [0.30521, 0.42225] | -0.81883 [-0.86445, -0.69834] | -0.69200 [-0.80266, -0.59288] |
| length_ratio_baseline | 0.06944 [0.04222, 0.10086] | 0.87344 [0.60699, 1.16043] | 0.34556 [0.28698, 0.40977] | -0.38101 [-0.64518, -0.06315] | 0.32001 [-0.20380, 0.54467] |
| ref_gpt41_cemap | 0.07901 [0.04863, 0.11429] | 0.95780 [0.66223, 1.28469] | 0.37126 [0.30826, 0.43854] | -0.64402 [-0.80177, -0.31358] | -0.40706 [-0.64204, -0.23270] |
| selected_frontier | 0.04562 [0.03045, 0.06166] | 0.70338 [0.49780, 0.91571] | 0.27410 [0.22018, 0.32720] | 0.44665 [0.09631, 0.70591] | 0.85487 [0.66980, 0.92153] |
| selected_open_F1 | 0.06077 [0.03779, 0.08575] | 0.80934 [0.55658, 1.07816] | 0.30540 [0.24242, 0.37233] | 0.37339 [0.15952, 0.54711] | 0.70505 [0.32929, 0.84190] |
| selected_paired_F2 | 0.17277 [0.14016, 0.20578] | 7.08600 [4.31703, 10.33164] | 0.62307 [0.52566, 0.71420] | -0.35310 [-0.58610, -0.06595] | 0.10741 [-0.36072, 0.43276] |

Sealed CE-map results (separate from raw primary hypotheses):
| Method | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson |
|---|---|---|---|---|---|
| CONST | 0.05582 [0.03403, 0.08815] | 0.73407 [0.47687, 1.10877] | 0.38456 [0.35417, 0.42585] | undefined | undefined |
| length_ratio_baseline | 0.05172 [0.02964, 0.08553] | 0.74188 [0.44303, 1.20908] | 0.36870 [0.33362, 0.41614] | 0.42676 [0.27083, 0.68694] | 0.71755 [0.60633, 0.80907] |
| ref_gpt41_cemap | 0.05290 [0.02911, 0.08760] | 0.73559 [0.42978, 1.17064] | 0.36206 [0.30811, 0.41250] | 0.24961 [-0.07998, 0.44226] | 0.19356 [-0.06932, 0.35477] |
| h4_codex_astra::ce_map | 0.03644 [0.01451, 0.06532] | 0.62329 [0.30206, 1.09788] | 0.28446 [0.23198, 0.35410] | 0.45316 [-0.05338, 0.71256] | 0.84931 [-0.05338, 0.97051] |
| h4_agy_opus::ce_map | 0.03753 [0.01607, 0.06613] | 0.63913 [0.31632, 1.11908] | 0.29701 [0.24207, 0.36927] | 0.35300 [-0.05338, 0.55426] | 0.86139 [-0.05338, 0.98607] |
| h4_agy_argon::ce_map | 0.03570 [0.01347, 0.06560] | 0.61996 [0.28683, 1.11613] | 0.28411 [0.23021, 0.36258] | 0.48409 [0.36765, 0.57878] | 0.91030 [0.43804, 0.98706] |
| Kimi K3__PH4_F1::ce_map | 0.04549 [0.02549, 0.07378] | 0.71448 [0.41116, 1.18475] | 0.34937 [0.31143, 0.40258] | 0.11610 [-0.27091, 0.43761] | 0.87507 [-0.14807, 0.98444] |
| Kimi K3__PH4_F2::ce_map | 0.05080 [0.03058, 0.08241] | 0.75015 [0.45208, 1.21720] | 0.37222 [0.33944, 0.41883] | -0.01082 [-0.47050, 0.45136] | 0.80176 [-0.53956, 0.96783] |
| Kimi K3__PH4_F2_renorm::ce_map | 0.05080 [0.03058, 0.08241] | 0.75015 [0.45208, 1.21720] | 0.37222 [0.33944, 0.41883] | -0.01082 [-0.47050, 0.45136] | 0.80176 [-0.53956, 0.96783] |
| Qwen3-14B__PH4_F1::ce_map | 0.04936 [0.02558, 0.08417] | 0.72803 [0.40877, 1.20019] | 0.35606 [0.31389, 0.41359] | 0.19273 [-0.24568, 0.50790] | 0.54500 [-0.26197, 0.74542] |
| Qwen3-14B__PH4_F2::ce_map | 0.05141 [0.02734, 0.08665] | 0.72877 [0.42165, 1.19018] | 0.35889 [0.32227, 0.40957] | 0.24245 [-0.25937, 0.51126] | 0.29025 [-0.26744, 0.46155] |
| Qwen3-14B__PH4_F2_renorm::ce_map | 0.05141 [0.02734, 0.08665] | 0.72877 [0.42165, 1.19018] | 0.35889 [0.32227, 0.40957] | 0.24245 [-0.25937, 0.51126] | 0.29025 [-0.26744, 0.46155] |
| Qwen3-32B__PH4_F1::ce_map | 0.05325 [0.03090, 0.08616] | 0.74974 [0.45467, 1.20570] | 0.37327 [0.34063, 0.41779] | 0.30772 [-0.17359, 0.67917] | 0.54931 [-0.16387, 0.79406] |
| Qwen3-32B__PH4_F2::ce_map | 0.05914 [0.02528, 0.10238] | 0.78225 [0.37330, 1.30461] | 0.34969 [0.25713, 0.45185] | -0.03119 [-0.48285, 0.46479] | -0.10801 [-0.45824, 0.16238] |
| Qwen3-32B__PH4_F2_renorm::ce_map | 0.05914 [0.02528, 0.10238] | 0.78225 [0.37330, 1.30461] | 0.34969 [0.25713, 0.45185] | -0.03119 [-0.48285, 0.46479] | -0.10801 [-0.45824, 0.16238] |
| Qwen3-8B__PH4_F1::ce_map | 0.05622 [0.03287, 0.09089] | 0.77232 [0.47349, 1.22892] | 0.38397 [0.34613, 0.43420] | -0.21654 [-0.72251, 0.33110] | -0.04669 [-0.68518, 0.29682] |
| Qwen3-8B__PH4_F2_renorm::ce_map | 0.05640 [0.02810, 0.09603] | 0.73498 [0.40321, 1.19379] | 0.34652 [0.27408, 0.41819] | 0.12064 [-0.16258, 0.35542] | 0.04386 [-0.11656, 0.28600] |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F1::ce_map | 0.05612 [0.03372, 0.08897] | 0.76872 [0.48143, 1.21413] | 0.38506 [0.35069, 0.42809] | -0.12832 [-0.51336, 0.32024] | -0.02657 [-0.39564, 0.21205] |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F2_renorm::ce_map | 0.05453 [0.02920, 0.08956] | 0.76079 [0.43779, 1.21301] | 0.37265 [0.33258, 0.42156] | 0.28245 [-0.14158, 0.63306] | 0.25284 [-0.17988, 0.52669] |
| h4_codex_astra__F3_onehot::ce_map | 0.03644 [0.01451, 0.06532] | 0.62329 [0.30206, 1.09788] | 0.28446 [0.23198, 0.35410] | 0.45316 [-0.05338, 0.71256] | 0.84931 [-0.05338, 0.97051] |
| h4_codex_astra__F3_gauss075::ce_map | 0.03644 [0.01451, 0.06532] | 0.62329 [0.30206, 1.09788] | 0.28446 [0.23198, 0.35410] | 0.45316 [-0.05338, 0.71256] | 0.84931 [-0.05338, 0.97051] |
| h4_agy_opus__F3_onehot::ce_map | 0.03753 [0.01607, 0.06613] | 0.63913 [0.31632, 1.11908] | 0.29701 [0.24207, 0.36927] | 0.35300 [-0.05338, 0.55426] | 0.86139 [-0.05338, 0.98607] |
| h4_agy_opus__F3_gauss075::ce_map | 0.03753 [0.01607, 0.06613] | 0.63913 [0.31632, 1.11908] | 0.29701 [0.24207, 0.36927] | 0.35300 [-0.05338, 0.55426] | 0.86139 [-0.05338, 0.98607] |
| h4_agy_argon__F3_onehot::ce_map | 0.03570 [0.01347, 0.06560] | 0.61996 [0.28683, 1.11613] | 0.28411 [0.23021, 0.36258] | 0.48409 [0.36765, 0.57878] | 0.91030 [0.43804, 0.98706] |
| h4_agy_argon__F3_gauss075::ce_map | 0.03570 [0.01347, 0.06560] | 0.61996 [0.28683, 1.11613] | 0.28411 [0.23021, 0.36258] | 0.48409 [0.36765, 0.57878] | 0.91030 [0.43804, 0.98706] |

## Controls and agreement
| Method | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson |
|---|---|---|---|---|---|
| CONST | 0.05582 [0.03403, 0.08815] | 0.73407 [0.47687, 1.10877] | 0.38456 [0.35417, 0.42585] | undefined | undefined |
| length_ratio_baseline | 0.05172 [0.02964, 0.08553] | 0.74188 [0.44303, 1.20908] | 0.36870 [0.33362, 0.41614] | 0.42676 [0.27083, 0.68694] | 0.71755 [0.60633, 0.80907] |
| length_ratio_capped::raw | 0.16875 [0.15937, 0.17563] | 1.15020 [0.98770, 1.37450] | 0.62083 [0.60938, 0.63333] | 0.42478 [0.26697, 0.68272] | 0.65460 [0.54791, 0.74143] |
| shuffled_H4::raw | 0.12203 [0.07850, 0.16789] | 2.19309 [1.15638, 3.64650] | 0.43643 [0.31342, 0.56481] | -0.35320 [-0.56979, -0.11216] | -0.18730 [-0.32474, -0.10728] |
| seeded_random_uniform::raw | 0.29156 [0.25343, 0.32531] | 1.92609 [1.83225, 2.01536] | 0.80417 [0.75104, 0.85000] | -0.19631 [-0.48978, 0.19316] | -0.13296 [-0.40031, 0.18022] |

Independent synthetic checks cover the normalized individual-rating RPS, CE and TVD formulas, perfect/all-wrong predictions, constant correlations, paired-bootstrap identity and malformed JSON rejection. All 100 P69 prompt hashes match saved forecasts; all 300 H4 source/reference/candidate file hashes match the prior input audit. The original H4 request bundle is not in the clone; the system/user text was reconstructed from its committed builder. No semantic-control model batch or new label-reproduction batch was run. F2_renorm is a prospectively added, separately labeled sensitivity for probability sums outside the strict tolerance; it never changes primary F2 coverage or H2.
| Method | Mean predicted rating | Mean human rating | MAE | Bias (judge minus human) |
|---|---|---|---|---|
| CONST | 4.43561 | 4.76667 | 0.57652 | -0.33106 |
| length_ratio_baseline | 4.48321 | 4.76667 | 0.52863 | -0.28346 |
| ref_gpt41_cemap | 4.47700 | 4.76667 | 0.52914 | -0.28967 |
| selected_frontier | 4.43450 | 4.76667 | 0.42000 | -0.33217 |
| selected_open_F1 | 4.69111 | 4.76667 | 0.36242 | -0.07556 |
| selected_paired_F2 | 4.05625 | 4.76667 | 0.93125 | -0.71042 |

## Harness, usage, wall time and cost
Initial setup was Claude Code, claude-opus-5-5, stanford-claude lane, per the inherited STATUS record; its unreceipted connectivity probes are covered by the historical reserve. Current implementation and analysis: Codex, gpt-6-astra, configured ultra, personal-codex. Local: vLLM 0.34.0, transformers 5.22.2, torch 2.14.0+cu130, bfloat16, temperature 0, seed 84, thinking disabled, max context 40,960, F2 max output 1,024; skampere1 GPU 2 for the primary models; supplemental Coder on GPU 3 concurrently with 32B under the hardware amendment. Cached checkpoint revisions are recorded in results/model_cache_revisions.json. API: Stanford gateway OpenAI-compatible chat completions, temperature 0, reasoning_effort none, F1 max output 1 / F2 1,024. API response model IDs and usage are saved per request. Cached model identities and harnesses are listed below. Single forecast per file/condition; repeated-score variability not measured.
| Model | Requests | Valid responses | Input tokens | Output tokens | Missing usage requests | Sum request seconds | Known API cost USD | Conservative budget charge USD |
|---|---|---|---|---|---|---|---|---|
| Qwen/Qwen3-14B | 300 | 300 | 3309242 | 19775 | 0 | 473.4 | 0.000000 | 0.000000 |
| Qwen/Qwen3-32B | 300 | 300 | 3309242 | 20867 | 0 | 1451.0 | 0.000000 | 0.000000 |
| Qwen/Qwen3-8B | 200 | 197 | 2645158 | 20593 | 0 | 285.6 | 0.000000 | 0.000000 |
| Qwen/Qwen3-Coder-30B-A3B-Instruct | 300 | 292 | 3308042 | 23491 | 0 | 466.0 | 0.000000 | 0.000000 |
| DeepSeek V4.1 Flash 1017 | 378 | 223 | 3739772 | 52811 | 58 | 432.4 | 0.758363 | 1.596333 |
| Kimi K3 | 302 | 300 | 3234795 | 29592 | 2 | 1128.5 | 13.089740 | 15.809305 |

Total conservative budget charge **$19.405639 / $60**, including a $2 reserve for historic/setup probes without retained usage. Known cost is a lower bound when usage/cost is missing; failure reservations are included in budget charge. Cached forecasts cost $0 to reuse tonight; their historical cost is not counted as new spending. API request seconds overlap due to three concurrent requests. Local batch seconds are divided by batch size for this sum; model loading time is in separate local receipts.
- Qwen/Qwen3-14B: end-to-end wall time 553.6 seconds, GPU 2, $0.
- Qwen/Qwen3-32B: end-to-end wall time 1541.7 seconds, GPU 2, $0.
- Qwen/Qwen3-8B: end-to-end wall time 348.8 seconds, GPU 2, $0.
- Qwen/Qwen3-Coder-30B-A3B-Instruct: end-to-end wall time 604.7 seconds, GPU 3, $0.

| Forecast | Harness and model |
|---|---|
| api_gpt_4_1 | OpenAI gpt-4.1, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) |
| api_gpt_4_1_mini | OpenAI gpt-4.1-mini, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) |
| api_gpt_5_4 | OpenAI gpt-5.4, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) |
| api_gpt_5_4_mini | OpenAI gpt-5.4-mini, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) |
| snap_qwen3_8b | Qwen/Qwen3-8B, one-token digit-logprob read (69B scorer, vLLM on SNAP, temperature 0) |
| api_gpt_4_1_cot | OpenAI gpt-4.1, two-stage critique then digit-logprob (71B scorer, OpenAI API) |
| api_gpt_5_4_cot | OpenAI gpt-5.4, two-stage critique then digit-logprob (71B scorer, OpenAI API) |
| H2_astra | GPT-6 Astra (high reasoning), Codex CLI one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt |
| H2_opus | Claude Opus 5.5 (high), Claude Code one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt |
| H3_astra_native_probs | GPT-6 Astra (high reasoning), Codex CLI one-turn, read-only, 4 rated train-task demonstrations; Exp 27 H3 verbalized 6-class probabilities |
| h4_codex_astra | OpenAI gpt-6-astra (high reasoning), Codex CLI one-turn, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities |
| h4_agy_opus | Anthropic claude-opus-5-5-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities |
| h4_agy_argon | Google gemini-4-argon-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities |
| edit_similarity_seqmatcher | judge-free: difflib.SequenceMatcher ratio of gold vs candidate text, binned (no model) |
| edit_similarity_levenshtein | judge-free: Levenshtein.ratio of gold vs candidate text, binned (no model) |
| length_ratio_capped | judge-free: min(1, len(candidate)/len(gold)), binned (no model) |
| seeded_random_uniform | judge-free: numpy default_rng(69) uniform(0,1) per item (sorted item_id order), binned (no model) |
| Kimi K3__P69_F1 | Stanford gateway OpenAI-compatible API, Kimi K3 |
| Kimi K3__PH4_F1 | Stanford gateway OpenAI-compatible API, Kimi K3 |
| Kimi K3__PH4_F2 | Stanford gateway OpenAI-compatible API, Kimi K3 |
| Kimi K3__PH4_F2_renorm | Stanford gateway OpenAI-compatible API, Kimi K3 |
| Kimi K3__PH4_F3_gauss075 | Stanford gateway OpenAI-compatible API, Kimi K3 |
| Kimi K3__PH4_F3_onehot | Stanford gateway OpenAI-compatible API, Kimi K3 |
| Qwen3-14B__P69_F1 | vLLM, Qwen/Qwen3-14B |
| Qwen3-14B__PH4_F1 | vLLM, Qwen/Qwen3-14B |
| Qwen3-14B__PH4_F2 | vLLM, Qwen/Qwen3-14B |
| Qwen3-14B__PH4_F2_renorm | vLLM, Qwen/Qwen3-14B |
| Qwen3-14B__PH4_F3_gauss075 | vLLM, Qwen/Qwen3-14B |
| Qwen3-14B__PH4_F3_onehot | vLLM, Qwen/Qwen3-14B |
| Qwen3-32B__P69_F1 | vLLM, Qwen/Qwen3-32B |
| Qwen3-32B__PH4_F1 | vLLM, Qwen/Qwen3-32B |
| Qwen3-32B__PH4_F2 | vLLM, Qwen/Qwen3-32B |
| Qwen3-32B__PH4_F2_renorm | vLLM, Qwen/Qwen3-32B |
| Qwen3-32B__PH4_F3_gauss075 | vLLM, Qwen/Qwen3-32B |
| Qwen3-32B__PH4_F3_onehot | vLLM, Qwen/Qwen3-32B |
| Qwen3-8B__PH4_F1 | vLLM, Qwen/Qwen3-8B |
| Qwen3-8B__PH4_F2_renorm | vLLM, Qwen/Qwen3-8B |
| Qwen3-8B__PH4_F3_gauss075 | vLLM, Qwen/Qwen3-8B |
| Qwen3-8B__PH4_F3_onehot | vLLM, Qwen/Qwen3-8B |
| Qwen3-Coder-30B-A3B-Instruct__P69_F1 | vLLM, Qwen/Qwen3-Coder-30B-A3B-Instruct |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F1 | vLLM, Qwen/Qwen3-Coder-30B-A3B-Instruct |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F2_renorm | vLLM, Qwen/Qwen3-Coder-30B-A3B-Instruct |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F3_gauss075 | vLLM, Qwen/Qwen3-Coder-30B-A3B-Instruct |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F3_onehot | vLLM, Qwen/Qwen3-Coder-30B-A3B-Instruct |
| h4_codex_astra__F3_onehot | OpenAI gpt-6-astra (high reasoning), Codex CLI one-turn, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities |
| h4_codex_astra__F3_gauss075 | OpenAI gpt-6-astra (high reasoning), Codex CLI one-turn, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities |
| h4_agy_opus__F3_onehot | Anthropic claude-opus-5-5-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities |
| h4_agy_opus__F3_gauss075 | Anthropic claude-opus-5-5-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities |
| h4_agy_argon__F3_onehot | Google gemini-4-argon-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities |
| h4_agy_argon__F3_gauss075 | Google gemini-4-argon-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities |
| shuffled_H4 | deterministic CPU, no model call |

## Native readout and format compliance

| Model / condition | Valid unique items | Native digit mass min / median / max | Digit support counts | Responses ending at token limit | Mean forecast entropy (nats) |
|---|---|---|---|---|---|
| DeepSeek V4.1 Flash 1017__P69_F1 | 78 / 100 | 0 / 0.987475 / 0.999443 | {'4': 30, '5': 48, '0': 3} | 81 | 1.1576991413933007 |
| DeepSeek V4.1 Flash 1017__PH4_F1 | 76 / 100 | 0 / 0.99926 / 0.999907 | {'0': 13, '4': 6, '5': 69, '3': 1} | 89 | 0.73013978367376 |
| DeepSeek V4.1 Flash 1017__PH4_F2 | 69 / 100 | not applicable | {} | 5 | 0.7564183241320253 |
| Kimi K3__P69_F1 | 100 / 100 | 0.742275 / 0.947322 / 0.983605 | {'4': 71, '5': 27, '2': 1, '3': 1} | 100 | 1.1659415637941934 |
| Kimi K3__PH4_F1 | 100 / 100 | 0.824132 / 0.957687 / 0.991665 | {'3': 41, '2': 48, '4': 11} | 100 | 0.37390206248446134 |
| Kimi K3__PH4_F2 | 100 / 100 | not applicable | {} | 0 | 1.0442858888310886 |
| Qwen/Qwen3-14B__P69_F1 | 100 / 100 | 1 / 1 / 1 | {'6': 100} | 100 | 0.5587188000557021 |
| Qwen/Qwen3-14B__PH4_F1 | 100 / 100 | 1 / 1 / 1 | {'6': 100} | 100 | 0.2899449965756327 |
| Qwen/Qwen3-14B__PH4_F2 | 100 / 100 | not applicable | {} | 0 | 0.6908333513618881 |
| Qwen/Qwen3-32B__P69_F1 | 100 / 100 | 0.999599 / 0.999971 / 0.999997 | {'6': 100} | 100 | 1.1444480208350798 |
| Qwen/Qwen3-32B__PH4_F1 | 100 / 100 | 0.999866 / 0.999995 / 1 | {'6': 100} | 100 | 0.6594991258838893 |
| Qwen/Qwen3-32B__PH4_F2 | 100 / 100 | not applicable | {} | 0 | 0.49776136664630644 |
| Qwen/Qwen3-8B__PH4_F1 | 100 / 100 | 1 / 1 / 1 | {'6': 100} | 100 | 0.8727073285361294 |
| Qwen/Qwen3-8B__PH4_F2 | 97 / 100 | not applicable | {} | 0 | 0.8637156089763953 |
| Qwen/Qwen3-Coder-30B-A3B-Instruct__P69_F1 | 100 / 100 | 0.998526 / 0.999998 / 1 | {'6': 100} | 100 | 0.49990979928964746 |
| Qwen/Qwen3-Coder-30B-A3B-Instruct__PH4_F1 | 100 / 100 | 0.903479 / 0.999994 / 1 | {'6': 100} | 100 | 0.6814900413999083 |
| Qwen/Qwen3-Coder-30B-A3B-Instruct__PH4_F2 | 92 / 100 | not applicable | {} | 0 | 1.349055505494493 |

These diagnostics use the final attempt per item; native digit mass includes failed zero-mass responses when recorded. Full status and modal-class counts are in summary.json. Tiny native mass values above one reflect floating-point rounding.

## Completeness, limitations and failures
| Forecast | Valid files / 100 | Complete |
|---|---|---|
| api_gpt_4_1 | 100 / 100 | True |
| api_gpt_4_1_mini | 100 / 100 | True |
| api_gpt_5_4 | 100 / 100 | True |
| api_gpt_5_4_mini | 100 / 100 | True |
| snap_qwen3_8b | 100 / 100 | True |
| api_gpt_4_1_cot | 100 / 100 | True |
| api_gpt_5_4_cot | 100 / 100 | True |
| H2_astra | 100 / 100 | True |
| H2_opus | 100 / 100 | True |
| H3_astra_native_probs | 100 / 100 | True |
| h4_codex_astra | 100 / 100 | True |
| h4_agy_opus | 100 / 100 | True |
| h4_agy_argon | 100 / 100 | True |
| edit_similarity_seqmatcher | 100 / 100 | True |
| edit_similarity_levenshtein | 100 / 100 | True |
| length_ratio_capped | 100 / 100 | True |
| seeded_random_uniform | 100 / 100 | True |
| DeepSeek V4.1 Flash 1017__P69_F1 | 78 / 100 | False |
| DeepSeek V4.1 Flash 1017__PH4_F1 | 76 / 100 | False |
| DeepSeek V4.1 Flash 1017__PH4_F2 | 69 / 100 | False |
| DeepSeek V4.1 Flash 1017__PH4_F2_renorm | 69 / 100 | False |
| DeepSeek V4.1 Flash 1017__PH4_F3_gauss075 | 69 / 100 | False |
| DeepSeek V4.1 Flash 1017__PH4_F3_onehot | 69 / 100 | False |
| Kimi K3__P69_F1 | 100 / 100 | True |
| Kimi K3__PH4_F1 | 100 / 100 | True |
| Kimi K3__PH4_F2 | 100 / 100 | True |
| Kimi K3__PH4_F2_renorm | 100 / 100 | True |
| Kimi K3__PH4_F3_gauss075 | 100 / 100 | True |
| Kimi K3__PH4_F3_onehot | 100 / 100 | True |
| Qwen3-14B__P69_F1 | 100 / 100 | True |
| Qwen3-14B__PH4_F1 | 100 / 100 | True |
| Qwen3-14B__PH4_F2 | 100 / 100 | True |
| Qwen3-14B__PH4_F2_renorm | 100 / 100 | True |
| Qwen3-14B__PH4_F3_gauss075 | 100 / 100 | True |
| Qwen3-14B__PH4_F3_onehot | 100 / 100 | True |
| Qwen3-32B__P69_F1 | 100 / 100 | True |
| Qwen3-32B__PH4_F1 | 100 / 100 | True |
| Qwen3-32B__PH4_F2 | 100 / 100 | True |
| Qwen3-32B__PH4_F2_renorm | 100 / 100 | True |
| Qwen3-32B__PH4_F3_gauss075 | 100 / 100 | True |
| Qwen3-32B__PH4_F3_onehot | 100 / 100 | True |
| Qwen3-8B__PH4_F1 | 100 / 100 | True |
| Qwen3-8B__PH4_F2 | 97 / 100 | False |
| Qwen3-8B__PH4_F2_renorm | 100 / 100 | True |
| Qwen3-8B__PH4_F3_gauss075 | 100 / 100 | True |
| Qwen3-8B__PH4_F3_onehot | 100 / 100 | True |
| Qwen3-Coder-30B-A3B-Instruct__P69_F1 | 100 / 100 | True |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F1 | 100 / 100 | True |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F2 | 92 / 100 | False |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F2_renorm | 100 / 100 | True |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F3_gauss075 | 100 / 100 | True |
| Qwen3-Coder-30B-A3B-Instruct__PH4_F3_onehot | 100 / 100 | True |

- Failed and missing predictions are not imputed. Incomplete conditions are excluded from primary all-file comparisons; failures stay in raw JSONL and coverage. This completeness rule makes model selection conditional on output validity and may induce selection bias; the separate normalization sensitivity does not remove all missingness. API top-k probabilities omit unreturned digit mass, so they are not full native six-class forecasts.
- Frontier forecasts were originally produced through Codex/Antigravity harnesses; new API calls use a gateway. There is no new frontier native-logprob comparison: one-token gateway probes for Astra and Opus returned no logprobs. Cached frontier F2 versus local F1 combines format and model differences, as specified by H1.
- Local initialization failed twice before a forecast: CUDA 12.4 could not compile FlashInfer sampling, then transformers 5 returned a tokenization dictionary. Both recovered without prompt or scientific-setting changes; logs retained. API top-20 probes failed HTTP 400; top-5 recovery is documented in AMENDMENTS.md.
- DeepSeek conditions remained incomplete after at most two attempts per item; retained responses and failures appear in the coverage and usage tables. gpt-oss-120b was downloaded by the prior setup but not run: it was supplemental, and its reasoning-channel native readout requires a separately specified format. This is an unrun arm, not a measured loading failure.
- H4 conventions were developed from earlier human-label work. LOTO refitting does not remove this prompt-development exposure. With ten test tasks, a +0.003 margin can be unresolved even when point estimates look close. No new tasks or ratings were collected.
- CE uses floor 1e-12; one-hot F3 can incur large CE. Zero probabilities and parser failures remain visible. Native logprobs measure next-token preference, not necessarily a calibrated random-rater distribution.
- CE-map scalar input is expected rating / 5 for new distributions, the original scalar convention for cached forecasts (P69 expected rating on 0–5; H4 final_score / 5). Because regularization is fixed, mapped cross-model contrasts also reflect that convention; raw primary comparisons do not.
- The gateway and local generation each use one run. No repeated-generation uncertainty or new Lean/DT validation is included. The cert-judge operational reference is ref_gpt41_cemap from Exp 71, not the paper certification index itself.

## Reproduction and independent QA handoff
Run scripts/test84.py, then scripts/score84.py --out results/scored and again --out results/reproduced; compare summary.json numerical leaves and per_task_losses.csv. Render with scripts/render84.py. See logs/, results/input_audit.json and HANDOFF.md. The independent post-Dec-7 review should attack prompt pairing, top-k mass, test reuse, CE-map scalar conventions, model-selection leakage, and the interpretation of noninferiority. No emails or outside-repository posts were sent.

![Sealed-test RPS with task-clustered intervals](results/scored/rps.png)

## 12-02-2026 — Comparison with Grok Bot’s Exp 77

Date: 12-02-2026. As of 23:07 PST. First read after E84 results.md had been generated. At fetched main commit `30fe0b6`, Exp 77 has a PREREG.md but no results.md, so agreement of verdicts and numerical differences cannot yet be evaluated. E84’s verdicts remain unchanged.

The designs differ: Exp 77 includes 75 old files as well as these 100 native files, uses a 0.05 probability-sum tolerance and 2,000 bootstrap draws, and compares different API/open-weight arms. E84 uses a 0.02 strict tolerance, 10,000 draws, validation-selected Qwen3-32B versus cached Opus, and a +0.003 noninferiority margin. Its separately labeled normalization sensitivity can help inspect parser effects. Exp 77’s proposed native-format hypothesis concerns API models; E84 H2 concerns a local model, so opposite directions would not alone be a direct contradiction.

## 12-02-2026 — Final verification

Date: 12-02-2026. Exact reproduction passed for both complete summaries, all prediction arrays, and the per-task loss CSV. Published CONST and cached-frontier point estimates reproduced; PREREG.md is unchanged from a433dbc. The plot and E84 PDF pages 6–7 were visually inspected. The credential scan passed; no individual rater metadata is exported. Repository-wide layout checking flags concurrent Exps 75–79 and 83; E84 itself is registered. See results/verification.json and logs/verification.log.
