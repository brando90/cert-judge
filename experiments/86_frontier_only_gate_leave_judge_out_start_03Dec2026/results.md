# 12-03-2026 — Exp 86 frontier-only gate and leave-judge-out results


Date: 12-03-2026. As of 2026-12-03T10:23:53.026271-08:00.


**Verdict: SUPPORTED** under PREREG.md plus the pre-scoring amendments. The evaluated panel contains **11 complete configurations from 5 frontier models**, not the requested 13 configurations. Sealed-ten-task aggregate-minus-CONST ranked probability score (RPS): **-0.02458 [-0.04459, -0.01249]**; 25-task leave-one-task-out (LOTO): **-0.03568 [-0.06019, -0.01482]**. Both-frame pass: True; single removals retaining it: 11/11; whole-model removals: 5/5; pair removals: 55/55.


**The requested 13-configuration gate is unmeasured:** C07 Carbon probability forecast has 60/100 valid files and C08 Carbon reasoning-then-forecast has 57/100. Neither is imputed or included. The amended reduced-panel robustness threshold permits at most one failed single removal and no failed model removal; this is not an observation of 12/13. Five distinct complete models meet the preregistered minimum.


**This does not certify the label-free proxy.** The historical gate correlates C_ms_gold with human alignment across configurations; this experiment primarily measures the pooled frontier forecasts against human rating distributions. The missing-specification ladders needed to compute that historical proxy for the new models were not collected. The original 13-model forecasts also do not exist on these 100 files, so a same-task paired old-gate comparison is NOT_COMPUTABLE. The explicitly labelled older seven-forecast pool is only a comparison baseline.


A frontier-only panel beats the constant forecast on proper scores on both the sealed 10 tasks and 25-task LOTO, and meets the amended removal-stability rule. This is evidence about agreement with these 316 ratings on these 25 tasks, not task-disjoint transfer or label-free proxy correctness.


A large panel was not necessary to pass this gate in the observed subset analysis: size-three subsets passed both frames in 1991/2000 draws; sizes five and eight each passed 2000/2000 and 2000/2000. These are conditional subset frequencies, not independent statistical replications. The full panel does not clearly beat the validation-selected single Opus configuration on sealed RPS: pool minus selected single +0.00283 [-0.00342, +0.01073].


## Scope, methods and execution

VeriBench VBV1 native_main human-rating packet: 316 non-A1 ratings, 100 candidate files, 25 tasks, four files per task; frozen Exp 72 item histogram. Sealed Exp 69C split: ten train / five validation / ten test tasks. Sealed scores use 40 test files; LOTO uses 100. Earlier outcomes on these tasks were public (E75/E77/E78/E84); fresh forecasts do not make these tasks a newly untouched test set.

RPS is normalized expected individual-rating ranked probability score; CE is cross-entropy in nats; TVD is total variation distance against the empirical item histogram. RPS and CE are proper individual-rating scores; TVD is a distributional discrepancy, not itself a strictly proper individual-rating score. Lower is better. Each file has equal weight within its task, and tasks have equal weight. All displayed score/correlation intervals use 10000 task-cluster percentile draws, seed 86; paired differences share draws. p-val=n/a for G86, which is an interval rule. Fits are fixed within the bootstrap; overlapping LOTO training sets and fit/selection uncertainty are not fully reflected in these intervals.

G86 requires dRPS upper 95% endpoint < 0, dCE point < 0 and dTVD point < 0 in BOTH frames. CE/TVD agreement is directional, not a requirement that their intervals exclude zero. Equal-weight linear pooling is primary; logit pooling and probability-forecast/reasoning-only pooling are sensitivities. CONST is the frame-training marginal with 0.5 smoothing. The simple baseline maps capped length ratio to rating probabilities using training ratings. The selected single configuration uses only validation RPS in the sealed frame and only the other 24 tasks in each LOTO fold. Scalar rubric/pairwise configurations use train-fit cumulative-logit maps. LOTO best-single selection refits scalar maps within its outer training tasks, preventing held-out-label leakage.

Orchestration: original Claude Code, claude-opus-5-5, Stanford lane; replacement Codex CLI, gpt-6-astra high, personal-codex lane, skampere1 user brando9. Forecasts: Codex CLI gpt-6-astra high (Stanford then personal), Claude Code claude-opus-5-5 high (Stanford cached outputs) plus Stanford gateway claude-opus-5-5 high recovery; Antigravity CLI gemini-4-neon-high and claude-sonnet-5-5-high; Grok CLI grok-4.7 high. Incomplete Carbon outputs came from Antigravity CLI gemini-4-carbon-high; Google API gemini-4-carbon recovery failed. Fable comparison uses Stanford gateway claude-fable-5-1 medium, 40 test files, excluded from gate and selection. No Llama 4. Statistics: deterministic CPU Python, no model call. These are model readings; no Lean replay and no differential testing (no DT).

Availability probes: Astra answered through Codex; Opus through the Stanford Claude subscription and Antigravity; Neon, Carbon and Sonnet through Antigravity; Grok through Grok CLI. Sol was unsupported by the Codex ChatGPT catalog but answered through the gateway; the original preregistration excluded it because no bounded price was available then. Fable required usage credits in Claude Code (not used there), answered on the gateway, and was restricted to a test-only comparison by the original budget rule. Argon was absent from the original Antigravity catalog, gateway-denied (403), and later returned 503 on the direct API. Initial gateway probes requested one digit but allowed up to 16 output tokens and returned 3–4 tokens, so they were not strict one-token caps; replacement API probes capped output at one token. Initial probe logs are committed under logs/initial_12-03-2026_*.log; those copied logs normalize trailing whitespace only.

Internet was not blocked at network level. Claude/Grok tools were disabled; Codex used an empty working directory and read-only sandbox (recovery explicitly disabled web search); historical Antigravity calls used default tools in an empty directory. Original CLI response records do not retain complete tool-event traces or independent returned model identifiers, so absence of tool use and requested-to-served model identity cannot be fully audited. Requested model/harness provenance is retained per row. Mixed subscription/API harnesses are a limitation.


## Results: frontier forecasts first

# 12-03-2026 — Exp 86 generated result tables

Decision: **SUPPORTED**. G86 full panel pass: True (sealed True, LOTO True). Single drops keeping the pass in both frames: 11/11; model drops: 5/5; pairs: 55/55 (sealed 55, LOTO 55). F1 fires: False.


### Sealed 10 test tasks (40 files): aggregate, baselines and comparison arms

| Method | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | dRPS vs CONST [95% CI] | dCE vs CONST | dTVD vs CONST | Spearman (secondary) | Pearson (secondary) |
|---|---|---|---|---|---|---|---|---|
| AGG (11-config linear pool) | 0.0312 [0.0169, 0.0504] | 0.499 [0.327, 0.724] | 0.2901 [0.2514, 0.3403] | -0.0246 [-0.0446, -0.0125] | -0.235 [-0.425, -0.125] | -0.0944 [-0.1124, -0.0745] | 0.459 [-0.078, 0.690] | 0.919 |
| AGG logit pool [sensitivity] | 0.0318 [0.0131, 0.0562] | 0.491 [0.283, 0.770] | 0.2676 [0.2234, 0.3236] | -0.0241 [-0.0370, -0.0150] | -0.243 [-0.371, -0.163] | -0.1169 [-0.1409, -0.0902] | 0.465 [-0.115, 0.705] | 0.913 |
| AGG PF/COT-only pool [sensitivity] | 0.0284 [0.0165, 0.0433] | 0.475 [0.320, 0.674] | 0.2781 [0.2385, 0.3228] | -0.0275 [-0.0530, -0.0120] | -0.259 [-0.489, -0.115] | -0.1065 [-0.1332, -0.0717] | 0.480 [-0.159, 0.720] | 0.918 |
| best single frontier config (selected) | 0.0284 [0.0185, 0.0414] | 0.478 [0.344, 0.658] | 0.2849 [0.2477, 0.3253] | -0.0274 [-0.0541, -0.0123] | -0.256 [-0.495, -0.112] | -0.0996 [-0.1247, -0.0730] | 0.461 [0.040, 0.723] | 0.916 |
| X_fable_PF [EXTRA, gateway, not in gate] | 0.0435 [0.0274, 0.0633] | 0.640 [0.448, 0.876] | 0.3509 [0.3101, 0.3904] | -0.0124 [-0.0291, +0.0002] | -0.094 [-0.237, +0.024] | -0.0336 [-0.0815, +0.0167] | 0.296 [-0.211, 0.584] | 0.797 |
| CONST | 0.0558 [0.0340, 0.0878] | 0.734 [0.477, 1.083] | 0.3846 [0.3542, 0.4259] | +0.0000 [+0.0000, +0.0000] | +0.000 [+0.000, +0.000] | +0.0000 [+0.0000, +0.0000] | undefined [undefined, undefined] | undefined |
| length_ratio_baseline | 0.0517 [0.0296, 0.0827] | 0.742 [0.443, 1.143] | 0.3687 [0.3327, 0.4140] | -0.0041 [-0.0059, -0.0020] | +0.008 [-0.034, +0.082] | -0.0159 [-0.0216, -0.0075] | 0.427 [0.271, 0.687] | 0.718 |
| ref_gpt41_cemap [EXTRA] | 0.0529 [0.0292, 0.0875] | 0.736 [0.431, 1.157] | 0.3621 [0.3087, 0.4112] | -0.0029 [-0.0091, +0.0016] | +0.002 [-0.083, +0.093] | -0.0225 [-0.0672, +0.0083] | 0.250 [-0.103, 0.452] | 0.194 |
| older_ensemble7 [EXTRA, E81 inputs] | 0.1766 [0.1396, 0.2180] | 1.624 [1.384, 1.874] | 0.6951 [0.6191, 0.7648] | +0.1208 [+0.0658, +0.1751] | +0.890 [+0.505, +1.258] | +0.3106 [+0.2058, +0.3981] | -0.359 [-0.558, -0.068] | -0.119 |
| old_frontier_H4_pool [old outputs] | 0.0230 [0.0096, 0.0407] | 0.404 [0.230, 0.633] | 0.2255 [0.1762, 0.2873] | -0.0328 [-0.0560, -0.0187] | -0.330 [-0.526, -0.215] | -0.1591 [-0.1870, -0.1306] | 0.496 [-0.056, 0.764] | 0.928 |
| ORACLE histogram [diagnostic] | 0.0090 [0.0009, 0.0184] | 0.128 [0.014, 0.261] | 0.0000 [0.0000, 0.0000] | -0.0469 [-0.0729, -0.0312] | -0.606 [-0.842, -0.441] | -0.3846 [-0.4259, -0.3542] | 1.000 [1.000, 1.000] | 1.000 |
| UNIFORM [diagnostic] | 0.2853 [0.2592, 0.3047] | 1.792 [1.792, 1.792] | 0.8000 [0.7667, 0.8292] | +0.2295 [+0.1735, +0.2707] | +1.058 [+0.709, +1.315] | +0.4154 [+0.3528, +0.4625] | undefined [undefined, undefined] | undefined |
| SHUFFLED aggregate [diagnostic] | 0.0886 [0.0419, 0.1430] | 1.026 [0.575, 1.520] | 0.4079 [0.3095, 0.5249] | +0.0328 [-0.0048, +0.0821] | +0.291 [-0.076, +0.760] | +0.0233 [-0.0585, +0.1367] | -0.027 [-0.313, 0.300] | -0.126 |

| Method | Mean judge score (0–5) | Mean human score (0–5) | Bias judge minus human [95% task interval] |
|---|---|---|---|
| AGG (11-config linear pool) | 4.5447 | 4.7667 | -0.2219 [-0.3717, -0.0235] |
| best single frontier config (selected) | 4.4765 | 4.7667 | -0.2902 [-0.4090, -0.1477] |
| CONST | 4.4356 | 4.7667 | -0.3311 [-0.5581, -0.0248] |
| length_ratio_baseline | 4.4832 | 4.7667 | -0.2835 [-0.4998, +0.0120] |

Selected best single configuration (sealed): C04_opus_PF

### Sealed 10 test tasks (40 files): paired differences, AGG minus comparator (negative favours AGG)

| Comparator | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |
|---|---|---|---|
| AGG logit pool [sensitivity] | -0.0005 [-0.0082, +0.0039] | +0.008 [-0.057, +0.044] | +0.0225 [+0.0077, +0.0329] |
| AGG PF/COT-only pool [sensitivity] | +0.0029 [-0.0015, +0.0088] | +0.024 [-0.012, +0.066] | +0.0121 [-0.0079, +0.0302] |
| best single frontier config (selected) | +0.0028 [-0.0034, +0.0107] | +0.021 [-0.034, +0.081] | +0.0052 [-0.0243, +0.0344] |
| X_fable_PF [EXTRA, gateway, not in gate] | -0.0122 [-0.0195, -0.0051] | -0.141 [-0.231, -0.056] | -0.0608 [-0.1054, -0.0118] |
| CONST | -0.0246 [-0.0446, -0.0125] | -0.235 [-0.425, -0.125] | -0.0944 [-0.1124, -0.0745] |
| length_ratio_baseline | -0.0205 [-0.0390, -0.0097] | -0.243 [-0.506, -0.095] | -0.0786 [-0.0949, -0.0589] |
| ref_gpt41_cemap [EXTRA] | -0.0217 [-0.0435, -0.0064] | -0.237 [-0.515, -0.055] | -0.0719 [-0.1155, -0.0191] |
| older_ensemble7 [EXTRA, E81 inputs] | -0.1453 [-0.1940, -0.0976] | -1.125 [-1.416, -0.796] | -0.4050 [-0.4924, -0.2953] |
| old_frontier_H4_pool [old outputs] | +0.0082 [+0.0051, +0.0119] | +0.095 [+0.070, +0.118] | +0.0646 [+0.0421, +0.0872] |
| ORACLE histogram [diagnostic] | +0.0223 [+0.0149, +0.0319] | +0.371 [+0.296, +0.469] | +0.2901 [+0.2514, +0.3403] |
| UNIFORM [diagnostic] | -0.2540 [-0.2873, -0.2096] | -1.293 [-1.464, -1.067] | -0.5099 [-0.5675, -0.4318] |
| SHUFFLED aggregate [diagnostic] | -0.0573 [-0.1090, -0.0160] | -0.526 [-0.995, -0.144] | -0.1177 [-0.2314, -0.0319] |

### Sealed 10 test tasks (40 files): each complete configuration

| Config | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | dRPS vs CONST [95% CI] | Spearman (secondary) |
|---|---|---|---|---|---|
| C01_astra_PF | 0.0239 [0.0049, 0.0486] | 0.394 [0.131, 0.734] | 0.1703 [0.0900, 0.2696] | -0.0319 [-0.0524, -0.0157] | 0.463 |
| C02_astra_RS | 0.0352 [0.0133, 0.0647] | 0.612 [0.289, 1.044] | 0.2789 [0.2268, 0.3483] | -0.0206 [-0.0299, -0.0119] | 0.564 |
| C03_astra_COT | 0.0333 [0.0099, 0.0604] | 0.500 [0.190, 0.863] | 0.2322 [0.1097, 0.3641] | -0.0225 [-0.0463, +0.0001] | 0.436 |
| C04_opus_PF | 0.0284 [0.0185, 0.0414] | 0.478 [0.344, 0.658] | 0.2849 [0.2477, 0.3253] | -0.0274 [-0.0541, -0.0123] | 0.461 |
| C05_opus_RS | 0.0341 [0.0114, 0.0644] | 0.601 [0.262, 1.058] | 0.2681 [0.2096, 0.3442] | -0.0218 [-0.0310, -0.0120] | 0.564 |
| C06_opus_PW | 0.0395 [0.0190, 0.0674] | 0.662 [0.350, 1.082] | 0.3155 [0.2681, 0.3763] | -0.0163 [-0.0261, -0.0083] | 0.369 |
| C09_neon_PF | 0.0321 [0.0201, 0.0452] | 0.509 [0.357, 0.684] | 0.2935 [0.2392, 0.3472] | -0.0238 [-0.0533, -0.0043] | 0.363 |
| C10_neon_PW | 0.0392 [0.0193, 0.0668] | 0.660 [0.354, 1.076] | 0.3162 [0.2711, 0.3756] | -0.0166 [-0.0262, -0.0092] | 0.212 |
| C11_sonnet_PF | 0.0446 [0.0372, 0.0531] | 0.645 [0.540, 0.780] | 0.3909 [0.3458, 0.4302] | -0.0112 [-0.0427, +0.0086] | 0.293 |
| C12_grok_PF | 0.0426 [0.0290, 0.0598] | 0.612 [0.442, 0.834] | 0.3584 [0.3112, 0.4101] | -0.0133 [-0.0396, +0.0038] | 0.462 |
| C13_sonnet_RS | 0.0476 [0.0273, 0.0737] | 0.735 [0.426, 1.155] | 0.3580 [0.3090, 0.4156] | -0.0082 [-0.0200, +0.0012] | 0.066 |
| CONST | 0.0558 [0.0340, 0.0878] | 0.734 [0.477, 1.083] | 0.3846 [0.3542, 0.4259] | +0.0000 [+0.0000, +0.0000] | undefined |
| length_ratio_baseline | 0.0517 [0.0296, 0.0827] | 0.742 [0.443, 1.143] | 0.3687 [0.3327, 0.4140] | -0.0041 [-0.0059, -0.0020] | 0.427 |

### 25-task leave-one-task-out (100 files): aggregate, baselines and comparison arms

| Method | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | dRPS vs CONST [95% CI] | dCE vs CONST | dTVD vs CONST | Spearman (secondary) | Pearson (secondary) |
|---|---|---|---|---|---|---|---|---|
| AGG (11-config linear pool) | 0.0384 [0.0280, 0.0492] | 0.605 [0.473, 0.741] | 0.2668 [0.2378, 0.2997] | -0.0357 [-0.0602, -0.0148] | -0.299 [-0.482, -0.139] | -0.0945 [-0.1429, -0.0527] | 0.584 [0.301, 0.768] | 0.930 |
| AGG logit pool [sensitivity] | 0.0359 [0.0253, 0.0469] | 0.575 [0.440, 0.713] | 0.2440 [0.2161, 0.2766] | -0.0382 [-0.0630, -0.0170] | -0.329 [-0.516, -0.170] | -0.1174 [-0.1681, -0.0743] | 0.591 [0.298, 0.778] | 0.936 |
| AGG PF/COT-only pool [sensitivity] | 0.0378 [0.0289, 0.0469] | 0.598 [0.483, 0.714] | 0.2625 [0.2349, 0.2908] | -0.0363 [-0.0626, -0.0138] | -0.306 [-0.512, -0.127] | -0.0988 [-0.1636, -0.0414] | 0.609 [0.329, 0.786] | 0.935 |
| best single frontier config (selected) | 0.0453 [0.0303, 0.0609] | 0.700 [0.489, 0.916] | 0.2631 [0.2037, 0.3243] | -0.0287 [-0.0494, -0.0106] | -0.204 [-0.350, -0.068] | -0.0982 [-0.1521, -0.0423] | 0.542 [0.220, 0.745] | 0.858 |
| CONST | 0.0740 [0.0463, 0.1058] | 0.904 [0.641, 1.189] | 0.3614 [0.3055, 0.4234] | +0.0000 [+0.0000, +0.0000] | +0.000 [+0.000, +0.000] | +0.0000 [+0.0000, +0.0000] | -0.819 [-0.864, -0.697] | -0.692 |
| length_ratio_baseline | 0.0694 [0.0425, 0.1006] | 0.873 [0.610, 1.161] | 0.3456 [0.2877, 0.4102] | -0.0046 [-0.0091, -0.0012] | -0.030 [-0.055, -0.008] | -0.0158 [-0.0219, -0.0099] | -0.381 [-0.644, -0.068] | 0.320 |
| ref_gpt41_cemap [EXTRA] | 0.0790 [0.0485, 0.1144] | 0.958 [0.664, 1.286] | 0.3713 [0.3080, 0.4397] | +0.0050 [+0.0004, +0.0110] | +0.054 [+0.004, +0.124] | +0.0099 [-0.0054, +0.0319] | -0.644 [-0.803, -0.316] | -0.407 |
| older_ensemble7 [EXTRA, E81 inputs] | 0.1624 [0.1395, 0.1869] | 1.704 [1.423, 2.036] | 0.6531 [0.6035, 0.7025] | +0.0884 [+0.0505, +0.1270] | +0.801 [+0.462, +1.151] | +0.2918 [+0.2027, +0.3771] | 0.025 [-0.312, 0.366] | 0.192 |
| old_frontier_H4_pool [old outputs] | 0.0337 [0.0237, 0.0443] | 0.540 [0.412, 0.671] | 0.2202 [0.1912, 0.2524] | -0.0403 [-0.0662, -0.0183] | -0.364 [-0.568, -0.187] | -0.1412 [-0.2057, -0.0841] | 0.672 [0.423, 0.825] | 0.943 |
| ORACLE histogram [diagnostic] | 0.0213 [0.0129, 0.0302] | 0.280 [0.171, 0.393] | 0.0000 [0.0000, 0.0000] | -0.0528 [-0.0784, -0.0310] | -0.624 [-0.824, -0.445] | -0.3614 [-0.4234, -0.3055] | 1.000 [1.000, 1.000] | 1.000 |
| UNIFORM [diagnostic] | 0.2634 [0.2436, 0.2821] | 1.792 [1.792, 1.792] | 0.7583 [0.7267, 0.7883] | +0.1893 [+0.1391, +0.2350] | +0.888 [+0.603, +1.151] | +0.3970 [+0.3120, +0.4731] | undefined [undefined, undefined] | undefined |
| SHUFFLED aggregate [diagnostic] | 0.0955 [0.0648, 0.1292] | 1.075 [0.800, 1.375] | 0.3787 [0.3149, 0.4460] | +0.0215 [+0.0009, +0.0477] | +0.172 [+0.002, +0.388] | +0.0173 [-0.0263, +0.0734] | -0.016 [-0.224, 0.192] | -0.092 |

| Method | Mean judge score (0–5) | Mean human score (0–5) | Bias judge minus human [95% task interval] |
|---|---|---|---|
| AGG (11-config linear pool) | 4.4483 | 4.5517 | -0.1034 [-0.2058, +0.0036] |
| best single frontier config (selected) | 4.4850 | 4.5517 | -0.0667 [-0.1870, +0.0507] |
| CONST | 4.5336 | 4.5517 | -0.0180 [-0.2423, +0.2320] |
| length_ratio_baseline | 4.5517 | 4.5517 | +0.0001 [-0.2019, +0.2323] |

Selected best single configuration (loto): C01_astra_PF, C04_opus_PF, C05_opus_RS (per held-out task, chosen on the other 24)

### 25-task leave-one-task-out (100 files): paired differences, AGG minus comparator (negative favours AGG)

| Comparator | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |
|---|---|---|---|
| AGG logit pool [sensitivity] | +0.0025 [+0.0017, +0.0034] | +0.031 [+0.018, +0.043] | +0.0228 [+0.0161, +0.0292] |
| AGG PF/COT-only pool [sensitivity] | +0.0006 [-0.0019, +0.0033] | +0.007 [-0.019, +0.037] | +0.0043 [-0.0134, +0.0228] |
| best single frontier config (selected) | -0.0070 [-0.0145, -0.0001] | -0.094 [-0.202, +0.006] | +0.0037 [-0.0506, +0.0555] |
| CONST | -0.0357 [-0.0602, -0.0148] | -0.299 [-0.482, -0.139] | -0.0945 [-0.1429, -0.0527] |
| length_ratio_baseline | -0.0311 [-0.0548, -0.0114] | -0.268 [-0.455, -0.111] | -0.0787 [-0.1289, -0.0351] |
| ref_gpt41_cemap [EXTRA] | -0.0406 [-0.0687, -0.0169] | -0.353 [-0.582, -0.157] | -0.1044 [-0.1610, -0.0548] |
| older_ensemble7 [EXTRA, E81 inputs] | -0.1240 [-0.1520, -0.0982] | -1.099 [-1.414, -0.822] | -0.3863 [-0.4477, -0.3234] |
| old_frontier_H4_pool [old outputs] | +0.0047 [+0.0018, +0.0078] | +0.065 [+0.032, +0.102] | +0.0467 [+0.0244, +0.0690] |
| ORACLE histogram [diagnostic] | +0.0171 [+0.0130, +0.0219] | +0.325 [+0.269, +0.389] | +0.2668 [+0.2378, +0.2997] |
| UNIFORM [diagnostic] | -0.2250 [-0.2533, -0.1955] | -1.187 [-1.318, -1.051] | -0.4915 [-0.5362, -0.4438] |
| SHUFFLED aggregate [diagnostic] | -0.0571 [-0.0882, -0.0287] | -0.470 [-0.723, -0.236] | -0.1119 [-0.1756, -0.0541] |

### 25-task leave-one-task-out (100 files): each complete configuration

| Config | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | dRPS vs CONST [95% CI] | Spearman (secondary) |
|---|---|---|---|---|---|
| C01_astra_PF | 0.0383 [0.0235, 0.0542] | 0.618 [0.405, 0.845] | 0.2112 [0.1562, 0.2705] | -0.0358 [-0.0574, -0.0175] | 0.622 |
| C02_astra_RS | 0.0431 [0.0274, 0.0595] | 0.659 [0.462, 0.868] | 0.2580 [0.2113, 0.3115] | -0.0310 [-0.0516, -0.0139] | 0.143 |
| C03_astra_COT | 0.0441 [0.0278, 0.0613] | 0.686 [0.456, 0.934] | 0.2436 [0.1781, 0.3128] | -0.0300 [-0.0517, -0.0111] | 0.605 |
| C04_opus_PF | 0.0392 [0.0302, 0.0489] | 0.616 [0.501, 0.735] | 0.2749 [0.2488, 0.3029] | -0.0348 [-0.0614, -0.0119] | 0.606 |
| C05_opus_RS | 0.0417 [0.0277, 0.0562] | 0.653 [0.472, 0.845] | 0.2675 [0.2260, 0.3149] | -0.0324 [-0.0538, -0.0144] | 0.136 |
| C06_opus_PW | 0.0439 [0.0292, 0.0597] | 0.677 [0.495, 0.873] | 0.2830 [0.2399, 0.3324] | -0.0301 [-0.0511, -0.0125] | 0.506 |
| C09_neon_PF | 0.0472 [0.0361, 0.0591] | 0.687 [0.557, 0.824] | 0.2946 [0.2511, 0.3397] | -0.0269 [-0.0539, -0.0024] | 0.427 |
| C10_neon_PW | 0.0461 [0.0311, 0.0623] | 0.706 [0.516, 0.911] | 0.3019 [0.2574, 0.3507] | -0.0279 [-0.0485, -0.0103] | 0.062 |
| C11_sonnet_PF | 0.0554 [0.0455, 0.0664] | 0.790 [0.663, 0.932] | 0.3735 [0.3332, 0.4132] | -0.0186 [-0.0433, +0.0025] | 0.179 |
| C12_grok_PF | 0.0550 [0.0446, 0.0662] | 0.769 [0.647, 0.897] | 0.3485 [0.3075, 0.3933] | -0.0190 [-0.0476, +0.0070] | 0.491 |
| C13_sonnet_RS | 0.0533 [0.0368, 0.0713] | 0.771 [0.564, 0.993] | 0.3265 [0.2781, 0.3798] | -0.0208 [-0.0390, -0.0051] | -0.303 |
| CONST | 0.0740 [0.0463, 0.1058] | 0.904 [0.641, 1.189] | 0.3614 [0.3055, 0.4234] | +0.0000 [+0.0000, +0.0000] | -0.819 |
| length_ratio_baseline | 0.0694 [0.0425, 0.1006] | 0.873 [0.610, 1.161] | 0.3456 [0.2877, 0.4102] | -0.0046 [-0.0091, -0.0012] | -0.381 |

### Gate under drops (G86 pass needs dRPS CI upper bound < 0 and dCE, dTVD point < 0; both frames)

| Dropped | sealed dRPS [95% CI] | sealed dCE | sealed dTVD | sealed pass | LOTO dRPS [95% CI] | LOTO dCE | LOTO dTVD | LOTO pass | both | sealed Spearman (secondary) |
|---|---|---|---|---|---|---|---|---|---|---|
| none (full panel) | -0.0246 [-0.0446, -0.0125] | -0.235 | -0.0944 | True | -0.0357 [-0.0602, -0.0148] | -0.299 | -0.0945 | True | True | 0.459 [-0.078, 0.690] |
| judge:C01_astra_PF | -0.0227 [-0.0426, -0.0108] | -0.216 | -0.0805 | True | -0.0340 [-0.0583, -0.0135] | -0.280 | -0.0816 | True | True | 0.444 [-0.078, 0.683] |
| judge:C02_astra_RS | -0.0247 [-0.0456, -0.0121] | -0.235 | -0.0930 | True | -0.0356 [-0.0604, -0.0145] | -0.297 | -0.0925 | True | True | 0.444 [-0.078, 0.683] |
| judge:C03_astra_COT | -0.0236 [-0.0433, -0.0121] | -0.225 | -0.0875 | True | -0.0345 [-0.0588, -0.0139] | -0.286 | -0.0850 | True | True | 0.459 [-0.174, 0.689] |
| judge:C04_opus_PF | -0.0239 [-0.0429, -0.0121] | -0.229 | -0.0929 | True | -0.0353 [-0.0596, -0.0146] | -0.295 | -0.0933 | True | True | 0.427 [-0.159, 0.655] |
| judge:C05_opus_RS | -0.0246 [-0.0455, -0.0120] | -0.233 | -0.0918 | True | -0.0356 [-0.0605, -0.0146] | -0.298 | -0.0939 | True | True | 0.459 [-0.078, 0.690] |
| judge:C06_opus_PW | -0.0252 [-0.0460, -0.0126] | -0.240 | -0.0967 | True | -0.0358 [-0.0607, -0.0148] | -0.300 | -0.0955 | True | True | 0.459 [-0.159, 0.692] |
| judge:C09_neon_PF | -0.0241 [-0.0430, -0.0124] | -0.229 | -0.0945 | True | -0.0357 [-0.0598, -0.0152] | -0.298 | -0.0954 | True | True | 0.461 [0.021, 0.691] |
| judge:C10_neon_PW | -0.0252 [-0.0460, -0.0126] | -0.240 | -0.0970 | True | -0.0360 [-0.0608, -0.0150] | -0.302 | -0.0970 | True | True | 0.459 [-0.078, 0.690] |
| judge:C11_sonnet_PF | -0.0251 [-0.0440, -0.0132] | -0.244 | -0.1040 | True | -0.0365 [-0.0609, -0.0156] | -0.309 | -0.1032 | True | True | 0.450 [-0.029, 0.677] |
| judge:C12_grok_PF | -0.0251 [-0.0446, -0.0130] | -0.243 | -0.0999 | True | -0.0361 [-0.0603, -0.0155] | -0.306 | -0.1004 | True | True | 0.438 [-0.173, 0.669] |
| judge:C13_sonnet_RS | -0.0257 [-0.0464, -0.0132] | -0.246 | -0.1011 | True | -0.0364 [-0.0614, -0.0153] | -0.306 | -0.0996 | True | True | 0.480 [-0.078, 0.719] |
| model:astra | -0.0209 [-0.0415, -0.0091] | -0.197 | -0.0659 | True | -0.0314 [-0.0553, -0.0109] | -0.249 | -0.0630 | True | True | 0.391 [-0.095, 0.665] |
| model:grok | -0.0251 [-0.0446, -0.0130] | -0.243 | -0.0999 | True | -0.0361 [-0.0603, -0.0155] | -0.306 | -0.1004 | True | True | 0.438 [-0.173, 0.669] |
| model:neon | -0.0247 [-0.0444, -0.0126] | -0.234 | -0.0973 | True | -0.0360 [-0.0604, -0.0154] | -0.301 | -0.0982 | True | True | 0.469 [0.037, 0.690] |
| model:opus | -0.0245 [-0.0454, -0.0116] | -0.232 | -0.0921 | True | -0.0353 [-0.0601, -0.0142] | -0.295 | -0.0933 | True | True | 0.418 [-0.202, 0.656] |
| model:sonnet | -0.0264 [-0.0459, -0.0140] | -0.257 | -0.1125 | True | -0.0373 [-0.0622, -0.0162] | -0.318 | -0.1097 | True | True | 0.467 [-0.036, 0.699] |

### Removal influence (positive change means the removed judge helped the pool)

| Removed configuration/model | Change in sealed dRPS vs full | Change in LOTO dRPS vs full | Both-frame gate retained |
|---|---|---|---|
| judge:C01_astra_PF | +0.001844 | +0.001632 | True |
| judge:C02_astra_RS | -0.000111 | +0.000107 | True |
| judge:C03_astra_COT | +0.000949 | +0.001159 | True |
| judge:C04_opus_PF | +0.000672 | +0.000359 | True |
| judge:C05_opus_RS | +0.000006 | +0.000034 | True |
| judge:C06_opus_PW | -0.000574 | -0.000169 | True |
| judge:C09_neon_PF | +0.000507 | +0.000026 | True |
| judge:C10_neon_PW | -0.000575 | -0.000357 | True |
| judge:C11_sonnet_PF | -0.000548 | -0.000776 | True |
| judge:C12_grok_PF | -0.000478 | -0.000393 | True |
| judge:C13_sonnet_RS | -0.001123 | -0.000772 | True |
| model:astra | +0.003651 | +0.004315 | True |
| model:grok | -0.000478 | -0.000393 | True |
| model:neon | -0.000111 | -0.000370 | True |
| model:opus | +0.000132 | +0.000339 | True |
| model:sonnet | -0.001807 | -0.001666 | True |
The preceding removal table gives paired task intervals versus CONST; influence changes here are descriptive points, not separate significance tests.

### Leave-two-out (all complete-configuration pairs) and random subsets

- sealed: 55/55 pairs pass; dRPS point range [-0.0264, -0.0213]; largest CI upper bound -0.0100.
- loto: 55/55 pairs pass; dRPS point range [-0.0373, -0.0322]; largest CI upper bound -0.0119.

| Subset size | frame | subsets | pass fraction | dRPS point 2.5/50/97.5% | dRPS CI-upper 2.5/50/97.5% |
|---|---|---|---|---|---|
| 3 | sealed | 2000 | 0.996 | -0.0305 / -0.0235 / -0.0155 | -0.0166 / -0.0106 / -0.0030 |
| 5 | sealed | 2000 | 1.000 | -0.0287 / -0.0240 / -0.0177 | -0.0153 / -0.0116 / -0.0064 |
| 8 | sealed | 2000 | 1.000 | -0.0273 / -0.0246 / -0.0214 | -0.0143 / -0.0123 / -0.0094 |
| 3 | loto | 2000 | 1.000 | -0.0393 / -0.0341 / -0.0268 | -0.0186 / -0.0137 / -0.0057 |
| 5 | loto | 2000 | 1.000 | -0.0386 / -0.0350 / -0.0294 | -0.0178 / -0.0142 / -0.0088 |
| 8 | loto | 2000 | 1.000 | -0.0376 / -0.0356 / -0.0321 | -0.0166 / -0.0147 / -0.0121 |

Joint G86 subset pass fractions (both frames): {"3": {"n_subsets": 2000, "pass_fraction_both_frames": 0.9955}, "5": {"n_subsets": 2000, "pass_fraction_both_frames": 1.0}, "8": {"n_subsets": 2000, "pass_fraction_both_frames": 1.0}}

Secondary, E58-shaped label-free meta-correlation across 11 configurations: Spearman(peer agreement, -sealed RPS) = 0.773, configuration-permutation one-sided p = 0.0048; passes the old 0.45 bar with p < 0.05: True.



## Coverage and provenance

| Configuration | Requested model | Valid files | Complete | Successful harness counts |
|---|---|---:|---|---|

| C01_astra_PF | gpt-6-astra | 100 | True | {"codex": 100} |

| C02_astra_RS | gpt-6-astra | 100 | True | {"codex": 100} |

| C03_astra_COT | gpt-6-astra | 100 | True | {"codex": 100} |

| C04_opus_PF | claude-opus-5-5 | 100 | True | {"Stanford gateway OpenAI-compatible API": 43, "claude": 57} |

| C05_opus_RS | claude-opus-5-5 | 100 | True | {"Stanford gateway OpenAI-compatible API": 22, "claude": 78} |

| C06_opus_PW | claude-opus-5-5 | 100 | True | {"Stanford gateway OpenAI-compatible API": 31, "claude": 69} |

| C07_carbon_PF | gemini-4-carbon-high | 60 | False | {"agy": 60} |

| C08_carbon_COT | gemini-4-carbon-high | 57 | False | {"agy": 57} |

| C09_neon_PF | gemini-4-neon-high | 100 | True | {"agy": 100} |

| C10_neon_PW | gemini-4-neon-high | 100 | True | {"agy": 100} |

| C11_sonnet_PF | claude-sonnet-5-5-high | 100 | True | {"agy": 100} |

| C12_grok_PF | grok-4.7 | 100 | True | {"grok": 100} |

| C13_sonnet_RS | claude-sonnet-5-5-high | 100 | True | {"agy": 100} |

| X_fable_PF | claude-fable-5-1 | 40 | False | {"gw": 40} |


Full missing item IDs, seed/prompt hashes and forecast SHA-256 values are in [frozen_forecasts.json](results/frozen_forecasts.json). Packet source/reference/candidate byte hashes for all 100 items and the TTJ checkout revision are in [input_provenance_12-03-2026.json](results/input_provenance_12-03-2026.json). Every accepted raw response reparses exactly to the stored forecast. One input-to-response trace was inspected on item062 (factorial): Astra rated 5 while Opus, Neon, Sonnet and Grok rated 4 because they treated the missing explicit growth theorem differently. This is a model-reading disagreement, not a Lean-checked resolution.


## Calls, tokens and money

Included plans were used first; no credit purchases, paid overflow, or top-ups. Historical Fable ledger uses a list-price estimate; new gateway calls use the greater of the response cost header and token-rate estimate. Carbon/Argon HTTP failures retain conservative maximum reservations rather than being assigned zero cost. [Google standard Carbon pricing](https://aistudio.google.com/docs/pricing#gemini-4-carbon) was checked: $4/million input and $20/million output including thoughts. Gateway catalog rates and original Fable assumptions are stored with the scripts/ledgers.


**Conservative paid total: USD 19.167625 / USD 25.** Fable: 41 calls including the train pilot, 764938 input and 36351 output tokens, estimated USD 9.466930.


| Paid recovery model | Attempts including probes | Returned input tokens | Returned output tokens | Conservative charge USD |
|---|---:|---:|---:|---:|

| claude-fable-5-1 | 1 | 19 | 3 | 0.000213 |

| claude-opus-5-5 | 98 | 2025072 | 56766 | 4.333987 |

| gemini-4-argon | 2 | 0 | 0 | 0.004000 |

| gemini-4-carbon | 25 | 0 | 0 | 5.362240 |

| gpt-6-astra | 1 | 14 | 4 | 0.000213 |

| gpt-6.1-sol | 1 | 14 | 4 | 0.000043 |


Failed Google requests returned no usage counters; the displayed zero returned tokens is not proof of zero processing. Subscription forecast records and available token totals follow (counts are retained records, not complete provider billing logs; initial CLI retries and terminated calls can lack token receipts):

| Config | Retained records | Recorded token/cost counters |
|---|---:|---|

| C01_astra_PF | 181 | {"cached_input_tokens": 1467264, "calls_without_token_counts": 81, "input_tokens": 3185680, "output_tokens": 32761} |

| C02_astra_RS | 182 | {"cached_input_tokens": 1534080, "calls_without_token_counts": 82, "input_tokens": 3181335, "output_tokens": 21080} |

| C03_astra_COT | 189 | {"cached_input_tokens": 3828096, "calls_without_token_counts": 89, "input_tokens": 5869625, "output_tokens": 114235} |

| C04_opus_PF | 178 | {"calls_without_token_counts": 78, "completion_tokens": 28025, "input_tokens": 114, "output_tokens": 33052, "prompt_tokens": 937649} |

| C05_opus_RS | 122 | {"calls_without_token_counts": 22, "completion_tokens": 12759, "input_tokens": 156, "output_tokens": 39539, "prompt_tokens": 477722} |

| C06_opus_PW | 131 | {"calls_without_token_counts": 31, "completion_tokens": 15978, "input_tokens": 138, "output_tokens": 31090, "prompt_tokens": 609666} |

| C07_carbon_PF | 124 | {"calls_without_token_counts": 124} |

| C08_carbon_COT | 100 | {"calls_without_token_counts": 100} |

| C09_neon_PF | 100 | {"calls_without_token_counts": 100} |

| C10_neon_PW | 100 | {"calls_without_token_counts": 100} |

| C11_sonnet_PF | 100 | {"calls_without_token_counts": 100} |

| C12_grok_PF | 100 | {"calls_without_token_counts": 100} |

| C13_sonnet_RS | 100 | {"calls_without_token_counts": 100} |

| X_fable_PF | 40 | {"completion_tokens": 35460, "cost_usd_est": 9.32888, "prompt_tokens": 755588} |


## Deterministic verification and caveats

Loss formulas match the reused Exp 68 implementation on 50 randomized distributions/label lists, including zero-probability forecasts. Parser tests cover malformed distributions, scalar bounds, monotone pair repair and nonfinite values. Oracle synthetic checks recover irreducible RPS, entropy CE and zero TVD. Forecast hashes were committed and pushed before outcome scoring. [reproduction.json](results/reproduction.json) records a fresh rerun of the committed scorer and exact artifact comparison. No inference was repeated for verification.

The oracle-histogram and uniform diagnostics test implementation, not model validity. The fixed shuffled forecast is one diagnostic permutation, not a powered shuffle falsification experiment. There are no fresh blank/vacuous model-call controls or repeated calls per configuration; the four prompt styles are not exchangeable repeats. Peer-agreement meta-correlation and its configuration-permutation p-value are exploratory: related model/prompt configurations are dependent, and the proxy is not C_ms_gold. Multiple drop intervals are marginal, not simultaneous guarantees. Five models and shared training corpora do not establish independent judge errors.

The historical split-jump rule is separate from E58: train/validation/test correlation range must shrink, test interval-width ratio <=0.85, and new test correlation >0. E81 reports it fails for its old seven-forecast pool. E86 does not claim the split-jump rule passes: fresh forecasts were not evaluated against two rating snapshots for that test.

Repository layout verification found unrelated unregistered sibling experiment folders E89–E92. E86 itself is registered; sibling rows were not changed. No Google Doc, email or external post was created, per this task’s explicit instructions. No shared manuscript or mega-report was edited because writes were restricted to this experiment and its registry rows.


## Comparison with E75–E84

E75/E77 found native_main frontier advantages but no clear task-disjoint transfer; E86 concerns the same native_main task population and cannot change that transfer conclusion. E76/E81 refuted historical C_ms_gold gate stability (4/13 single-model and 36/78 pair removals below 0.45). E86 tests a different, proper-score-first pooled-forecast gate; a different verdict does not repair the historical proxy. E78/E84 used validation-selected older H4 frontier outputs; E86 uses fresh seed-86 prompts, multiple styles, an equal pool and seed-86 intervals, so numerical differences are expected. E80’s weak GPT-4.1 reference is retained only as an EXTRA comparison. E82’s proxy search and E83’s task/rater power study are not rerun here. In particular, E83 qualifies E74’s variance statement: its earlier non-rater component combines between-task and between-file variation, so it should not all be called between-task variance.


## Figures

![Task-cluster intervals under configuration and model removals](figures/drops_drps.png)

![Random-subset RPS differences](figures/subsets_drps.png)


## What failed and what remains

Carbon/Argon direct API returned HTTP503; Antigravity was quota-blocked and not called by the replacement. Personal Claude returned its weekly limit and was stopped. Opus recovered through the authorized gateway, preserving model/style. Carbon exclusions leave the originally requested full 13-configuration result unmeasured. The first recovery batch had no exponential backoff and four requests in flight at the stop, resulting in 24 failed Carbon forecast attempts; this is recorded as a deviation. Independent model-reviewer QA is deferred until after December 7 as requested; [HANDOFF.md](HANDOFF.md) lists claims to attack.
