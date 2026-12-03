# 12-02-2026 — Experiment 76: leave-one-judge-out over the 13-judge gate, and the same fragility check on proper scores

**Bottom line: F76-1 FIRED, so the 13-judge correlation gate is fragile. F76-2 did NOT fire: the VeriBench proper-score selection is robust to dropping any judge arm or any underlying model.**

**Part A, the E58 gate** (Spearman of `C_ms_gold` with the held-out criterion; pass needs rho >= 0.45 and permutation p < 0.05; judges are 13 open-weight models, single-call vLLM prompts, frozen E58 harvest):
- We reproduce the committed full-panel value exactly: rho 0.460 over 114 units, p 0.0001. The unit CI is [0.299, 0.602] and the model-cluster CI is [0.158, 0.649].
- Dropping any one of four judges makes the gate fail:
  - Qwen3.6-27B: 0.393 (p 0.0003)
  - Gemma 3 27B: 0.417
  - Qwen3 32B: 0.417
  - Qwen3 14B: 0.437
- The other 9 single drops pass, at 0.460 to 0.560.
- Leave-two-out: 42 of 78 pairs pass. A full permutation test and CIs were run for every pair; every pair has p < 0.001, so the 36 pairs that fail all fail on rho < 0.45. Rho ranges from 0.335 to 0.586.
- No panel (full, single drop or pair drop) has a unit-CI lower bound at or above 0.45.

**Part B1, the same gate statistic against E60 proper-score targets** (Exp 70 study3 units; exploratory, with only 3 models in seed 0 and 4 Qwen-family models in seed 1):
- `C_ms_gold` fails outright on seed-1 units: rho 0.334 against the raw RPS target and 0.307 against ce_cal RPS. On seed-0 raw RPS (0.461) it fails under 2 of 3 drops. Only seed-0 ce_cal (0.709) survives every drop.
- The label-free index `P_e39_fullcov_brier` loses the gate under 0 single drops in 3 of the 4 cells and under 1 of 3 drops in the fourth. With 2 to 4 models per cell this is weak evidence, not a robustness result.

**Part B2, the VeriBench proper-score panel on `native_main`** (21 complete judge arms on 9 underlying models; selection by lowest validation RPS on the 69C 10/5/10 split; 10 sealed test tasks):
- Selected judge: `h4_agy_opus:raw` (claude-opus-5-5-high, verbalized H4 prompt, Antigravity CLI plus 10/175 via Claude CLI). Its test scores vs CONST: dRPS -0.0219 [-0.0507, -0.0055], dCE -0.196 [-0.456, -0.039], dTVD -0.060 [-0.091, -0.027].
- The logit-average ce_map ensemble scores -0.0191 [-0.0276, -0.0124].
- Under every single arm drop and every whole-model drop, the "beats CONST" verdict holds for both the selected judge and the ce_map ensemble. The selection only ever switches to gemini-4-argon-high, at -0.0338 [-0.0549, -0.0204].
- The raw logit-average ensemble never beats CONST (full panel +0.0064 [-0.0162, +0.0308]), so it has no verdict to flip.

**Interpretation:** the old correlation gate should not be cited as evidence that the cert judge is correct, because whether it passes depends on which open-weight judges were in the panel. The proper-score result on `native_main` does not have that weakness. Exp 75 shows, however, that it does not carry over to 25 task-disjoint tasks.

**Independent replication of ub9sc's E81.** E81 (vals-codex lane, its own code) reports the same historical result: 0.460 reproduced, 4/13 single drops and 36/78 pair drops below 0.45, robustness REFUTED. Exp 76 reaches identical counts from a separate implementation. The four failing single drops and the 42/78 passing pairs agree, and the full statistics were rerun on SNAP mercury2 with numpy 2.3.5 and match the Mac run (numpy 2.2.6) bit for bit on all single drops. Exp 76 adds what E81 does not cover: the E60 proper-score targets (B1) and leave-one-judge/model-out on the frontier VeriBench proper-score selection (B2). E81's new 316-rating gate is NOT COMPUTABLE because the E58 forecasts are missing, and the same holds here.

Status: real full run, CPU only, $0, no model calls. Part A and B1 use 10,000 permutations and 10,000 bootstrap draws, and B2 uses 2,000 task-bootstrap draws. Tables are rendered from `results/exp76_gate_lojo.json` and `results/exp76_b2_proper_score_lojo.json`.

## Full tables (rendered from the JSON)

### Part A: E58 13-judge gate (C_ms_gold vs held-out criterion Spearman; gate rho>=0.45 and perm p<0.05)
Reproduction: committed 0.4599, ours 0.4599, units 114, match=True.

Full panel: rho 0.460, p 0.0001, unit CI [0.299, 0.602], model-cluster CI [0.158, 0.649], PASS=True.

| dropped judge | units | rho | perm p | unit CI | model CI | PASS |
|---|---|---|---|---|---|---|
| qwen36_27b | 105 | 0.393 | 0.0003 | [0.211, 0.544] | [0.085, 0.584] | False |
| gemma3_27b | 105 | 0.417 | 0.0001 | [0.233, 0.573] | [0.097, 0.627] | False |
| qwen3_32b | 105 | 0.417 | 0.0001 | [0.236, 0.575] | [0.088, 0.621] | False |
| qwen3_14b | 105 | 0.437 | 0.0001 | [0.254, 0.589] | [0.107, 0.646] | False |
| gemma3_12b | 105 | 0.460 | 0.0001 | [0.283, 0.610] | [0.124, 0.666] | True |
| qwen3_4b | 105 | 0.462 | 0.0001 | [0.287, 0.611] | [0.142, 0.664] | True |
| llama33_70b_awq | 106 | 0.464 | 0.0001 | [0.289, 0.611] | [0.149, 0.660] | True |
| llama31_8b | 106 | 0.464 | 0.0001 | [0.289, 0.611] | [0.140, 0.661] | True |
| qwen3_8b | 105 | 0.467 | 0.0001 | [0.289, 0.618] | [0.148, 0.668] | True |
| gpt_oss_20b | 105 | 0.472 | 0.0001 | [0.295, 0.622] | [0.134, 0.673] | True |
| gemma3_4b | 106 | 0.474 | 0.0001 | [0.301, 0.619] | [0.165, 0.666] | True |
| olmo3_32b | 105 | 0.478 | 0.0001 | [0.302, 0.622] | [0.165, 0.670] | True |
| olmo3_7b | 105 | 0.560 | 0.0001 | [0.411, 0.682] | [0.403, 0.679] | True |


Single drops failing: 4 of 13. F76-1 fired: True. Leave-two-out (full permutation test and CIs per pair): 42/78 pairs pass the full gate, 42 have rho >= 0.45 (rho range 0.335 to 0.586). Any unit-CI lower bound >= 0.45: full False, single drops False, pair drops False.

#### Leave-two-out pairs failing the gate
| dropped pair | units | rho | perm p | unit CI | model CI |
|---|---|---|---|---|---|
| qwen36_27b+qwen3_32b | 96 | 0.335 | 0.0004 | [0.145, 0.499] | [0.016, 0.539] |
| gemma3_27b+qwen36_27b | 96 | 0.337 | 0.0008 | [0.139, 0.505] | [0.010, 0.551] |
| qwen36_27b+qwen3_14b | 96 | 0.357 | 0.0004 | [0.170, 0.521] | [0.023, 0.574] |
| gemma3_27b+qwen3_32b | 96 | 0.366 | 0.0002 | [0.169, 0.540] | [0.025, 0.599] |
| qwen3_14b+qwen3_32b | 96 | 0.386 | 0.0001 | [0.187, 0.553] | [0.027, 0.615] |
| qwen36_27b+qwen3_4b | 96 | 0.386 | 0.0002 | [0.200, 0.548] | [0.058, 0.596] |
| gemma3_12b+qwen36_27b | 96 | 0.388 | 0.0001 | [0.197, 0.551] | [0.038, 0.605] |
| gemma3_27b+qwen3_14b | 96 | 0.391 | 0.0001 | [0.196, 0.563] | [0.037, 0.627] |
| llama31_8b+qwen36_27b | 97 | 0.392 | 0.0001 | [0.207, 0.549] | [0.053, 0.595] |
| qwen36_27b+qwen3_8b | 96 | 0.392 | 0.0002 | [0.200, 0.555] | [0.068, 0.602] |
| llama33_70b_awq+qwen36_27b | 97 | 0.393 | 0.0001 | [0.199, 0.551] | [0.079, 0.599] |
| gpt_oss_20b+qwen36_27b | 96 | 0.402 | 0.0001 | [0.215, 0.565] | [0.043, 0.611] |
| gemma3_12b+gemma3_27b | 96 | 0.402 | 0.0001 | [0.197, 0.570] | [0.041, 0.628] |
| gemma3_4b+qwen36_27b | 97 | 0.406 | 0.0001 | [0.229, 0.559] | [0.092, 0.602] |
| olmo3_32b+qwen36_27b | 96 | 0.406 | 0.0001 | [0.222, 0.563] | [0.089, 0.607] |
| gemma3_27b+llama33_70b_awq | 97 | 0.412 | 0.0001 | [0.217, 0.577] | [0.080, 0.635] |
| qwen3_32b+qwen3_4b | 96 | 0.414 | 0.0001 | [0.217, 0.579] | [0.072, 0.639] |
| gemma3_12b+qwen3_32b | 96 | 0.415 | 0.0001 | [0.217, 0.582] | [0.037, 0.641] |
| llama31_8b+qwen3_32b | 97 | 0.417 | 0.0002 | [0.225, 0.578] | [0.079, 0.635] |
| gemma3_27b+llama31_8b | 97 | 0.418 | 0.0001 | [0.224, 0.579] | [0.087, 0.638] |
| llama33_70b_awq+qwen3_32b | 97 | 0.418 | 0.0002 | [0.228, 0.582] | [0.077, 0.634] |
| gemma3_27b+qwen3_4b | 96 | 0.420 | 0.0001 | [0.221, 0.585] | [0.075, 0.643] |
| qwen3_32b+qwen3_8b | 96 | 0.421 | 0.0001 | [0.224, 0.589] | [0.067, 0.641] |
| gpt_oss_20b+qwen3_32b | 96 | 0.423 | 0.0001 | [0.230, 0.587] | [0.068, 0.641] |
| gemma3_27b+qwen3_8b | 96 | 0.423 | 0.0001 | [0.223, 0.585] | [0.083, 0.648] |
| gemma3_27b+gemma3_4b | 97 | 0.428 | 0.0001 | [0.239, 0.588] | [0.097, 0.640] |
| gemma3_27b+gpt_oss_20b | 96 | 0.429 | 0.0001 | [0.233, 0.593] | [0.073, 0.655] |
| olmo3_32b+qwen3_32b | 96 | 0.432 | 0.0001 | [0.240, 0.593] | [0.095, 0.641] |
| gemma3_4b+qwen3_32b | 97 | 0.432 | 0.0001 | [0.244, 0.587] | [0.104, 0.642] |
| qwen3_14b+qwen3_4b | 96 | 0.434 | 0.0001 | [0.240, 0.596] | [0.077, 0.663] |
| gemma3_12b+qwen3_14b | 96 | 0.438 | 0.0001 | [0.248, 0.597] | [0.069, 0.664] |
| llama31_8b+qwen3_14b | 97 | 0.439 | 0.0001 | [0.257, 0.596] | [0.086, 0.660] |
| llama33_70b_awq+qwen3_14b | 97 | 0.440 | 0.0001 | [0.245, 0.597] | [0.101, 0.656] |
| qwen3_14b+qwen3_8b | 96 | 0.441 | 0.0001 | [0.249, 0.604] | [0.088, 0.663] |
| gemma3_27b+olmo3_32b | 96 | 0.441 | 0.0001 | [0.254, 0.597] | [0.108, 0.654] |
| gpt_oss_20b+qwen3_14b | 96 | 0.448 | 0.0001 | [0.253, 0.608] | [0.087, 0.671] |

### Part B1: same gate statistic against E60 proper-score targets (Exp 70 study3 units)
| units / index / target | full rho | full p | full PASS | drops failing | min LOO rho | max LOO rho |
|---|---|---|---|---|---|---|
| e60_seed0_units|C_ms_gold|-raw_all5_rps | 0.461 | 0.0077 | True | 2 of 3 | 0.255 | 0.652 |
| e60_seed0_units|C_ms_gold|-ce_cal_all5_rps | 0.709 | 0.0002 | True | 0 of 3 | 0.615 | 0.715 |
| e60_seed0_units|P_e39_fullcov_brier|-raw_all5_rps | 0.604 | 0.0007 | True | 0 of 3 | 0.488 | 0.781 |
| e60_seed0_units|P_e39_fullcov_brier|-ce_cal_all5_rps | 0.581 | 0.0008 | True | 1 of 3 | 0.418 | 0.610 |
| e60_seed1_units|C_ms_gold|-raw_all5_rps | 0.334 | 0.0276 | False | 3 of 4 | 0.123 | 0.481 |
| e60_seed1_units|C_ms_gold|-ce_cal_all5_rps | 0.307 | 0.0332 | False | 4 of 4 | 0.153 | 0.415 |
| e60_seed1_units|P_e39_fullcov_brier|-raw_all5_rps | 0.697 | 0.0001 | True | 0 of 4 | 0.685 | 0.695 |
| e60_seed1_units|P_e39_fullcov_brier|-ce_cal_all5_rps | 0.527 | 0.0004 | True | 0 of 4 | 0.486 | 0.604 |

### Part B2: VeriBench proper-score selection and ensembles under leave-one-judge-out (21 judge arms, 9 underlying models, native_main sealed test, 10 tasks)
Full panel: selected `h4_agy_opus:raw`, test dRPS -0.0219 [-0.0507, -0.0055], dCE -0.195 [-0.456, -0.039], dTVD -0.060 [-0.091, -0.027]; logit-average ce_map ensemble dRPS -0.0191 [-0.0276, -0.0124]; logit-average raw ensemble dRPS 0.0064 [-0.0162, 0.0308].

#### drop one judge ARM (preregistered)
| dropped | selected | sel dRPS [CI] | sel dCE [CI] | sel dTVD [CI] | ce_map ensemble dRPS [CI] | raw ensemble dRPS [CI] |
|---|---|---|---|---|---|---|
| h4_codex_astra | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0182 [-0.0265, -0.0118] | 0.0125 [-0.0122, 0.0407] |
| h4_agy_argon | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0182 [-0.0267, -0.0117] | 0.0114 [-0.0127, 0.0391] |
| h4_agy_opus | h4_agy_argon:raw | -0.0338 [-0.0549, -0.0204] | -0.352 [-0.517, -0.238] | -0.182 [-0.235, -0.128] | -0.0185 [-0.0268, -0.0121] | 0.0087 [-0.0143, 0.0348] |
| h4_codex_astra_rerun_1202 | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0183 [-0.0266, -0.0119] | 0.0120 [-0.0125, 0.0395] |
| api_verbal_gpt_5_4 | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0181 [-0.0268, -0.0116] | 0.0083 [-0.0148, 0.0342] |
| api_verbal_gpt_4_1 | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0281, -0.0127] | 0.0132 [-0.0143, 0.0443] |
| api_native_gpt_5_4 | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0281, -0.0126] | 0.0029 [-0.0170, 0.0224] |
| api_native_gpt_4_1 | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0280, -0.0127] | 0.0285 [-0.0021, 0.0621] |
| ow_verbal_qwen3_8b | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0191 [-0.0278, -0.0124] | 0.0065 [-0.0152, 0.0299] |
| ow_native_qwen3_8b | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0196 [-0.0281, -0.0128] | 0.0015 [-0.0205, 0.0252] |
| ow_verbal_gpt_oss_20b | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0282, -0.0124] | 0.0058 [-0.0154, 0.0273] |
| 69b71b_snap_qwen3_8b | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0194 [-0.0280, -0.0126] | -0.0021 [-0.0220, 0.0180] |
| 69b71b_api_gpt_4_1_mini | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0194 [-0.0281, -0.0126] | -0.0024 [-0.0208, 0.0143] |
| 69b71b_api_gpt_4_1 | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0194 [-0.0280, -0.0126] | 0.0100 [-0.0112, 0.0292] |
| 69b71b_api_gpt_5_4_mini | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0281, -0.0127] | -0.0031 [-0.0231, 0.0190] |
| 69b71b_api_gpt_5_4 | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0282, -0.0126] | -0.0003 [-0.0202, 0.0210] |
| 69b71b_api_gpt_4_1_cot | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0281, -0.0127] | 0.0203 [-0.0091, 0.0548] |
| 69b71b_api_gpt_5_4_cot | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0281, -0.0128] | -0.0029 [-0.0236, 0.0155] |
| H2_astra | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0187 [-0.0270, -0.0123] | 0.0084 [-0.0148, 0.0339] |
| H2_opus | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0186 [-0.0270, -0.0122] | 0.0085 [-0.0145, 0.0338] |
| H3_astra_native_probs | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0184 [-0.0267, -0.0121] | 0.0144 [-0.0114, 0.0456] |

#### drop one underlying MODEL, all its arms (QA addition)
| dropped | selected | sel dRPS [CI] | sel dCE [CI] | sel dTVD [CI] | ce_map ensemble dRPS [CI] | raw ensemble dRPS [CI] |
|---|---|---|---|---|---|---|
| claude-opus-5-5 | h4_agy_argon:raw | -0.0338 [-0.0549, -0.0204] | -0.352 [-0.517, -0.238] | -0.182 [-0.235, -0.128] | -0.0179 [-0.0259, -0.0119] | 0.0111 [-0.0125, 0.0380] |
| gemini-4-argon | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0182 [-0.0267, -0.0117] | 0.0114 [-0.0127, 0.0391] |
| gpt-4.1 | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0208 [-0.0295, -0.0136] | 0.0745 [0.0338, 0.1141] |
| gpt-4.1-mini | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0194 [-0.0281, -0.0126] | -0.0024 [-0.0208, 0.0143] |
| gpt-5.4 | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0196 [-0.0285, -0.0126] | -0.0083 [-0.0217, 0.0047] |
| gpt-5.4-mini | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0281, -0.0127] | -0.0031 [-0.0231, 0.0190] |
| gpt-6-astra | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0151 [-0.0220, -0.0099] | 0.0337 [0.0004, 0.0767] |
| gpt-oss-20b | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0195 [-0.0282, -0.0124] | 0.0058 [-0.0154, 0.0273] |
| qwen3-8b | h4_agy_opus:raw | -0.0219 [-0.0507, -0.0055] | -0.195 [-0.456, -0.039] | -0.060 [-0.091, -0.027] | -0.0199 [-0.0288, -0.0131] | -0.0072 [-0.0265, 0.0114] |


Verdict flips by arm: {"selected_test": [], "ensemble_ce_map_logit_avg_test": [], "ensemble_raw_logit_avg_test": []}; by model: {"selected_test": [], "ensemble_ce_map_logit_avg_test": [], "ensemble_raw_logit_avg_test": []}. F76-2 fired (preregistered arm drops): False; any variant incl. model drops: False.

## Caveats and deviations
- E58's per-item forecasts live on FarmShare, which this run may not use, so RPS/CE/TVD for the 13-judge E58 panel itself are NOT COMPUTABLE. B1 and B2 are the proper-score fragility checks we could compute.
- B1 permutations are over units without clustering by model, and the cells have 2-4 models per drop, so B1 p-values are optimistic and B1 is exploratory.
- B2's selection rule (top-1 by validation RPS) means F76-2 only tests whether the top frontier arms are redundant. The model-drop variant (all arms of gpt-6-astra, claude-opus-5-5, ... dropped together) was added after QA.
- B2 panel = TTJ Exp 28 frozen H4 arms, Exp 72 Panel B frozen H2/H3 arms (added after QA, they were preregistered), Exp 77 arms with 175/175 coverage, and Exp 69B/71B native forecasts. claude-opus-5-5 H4 is mixed-harness (165 Antigravity + 10 Claude CLI). H2_opus came from Claude Code (frozen; no Claude lane was run tonight).
- Seeds: Part A/B1 use E58's seed 58 family (580+, 5800+ for pairs); B2 uses 7600/7601. Draw counts are as preregistered.
- QA (Codex CLI gpt-6-astra xhigh; Antigravity gemini-4-carbon-high; reviews in `qa/`, fixes in `AMENDMENTS.md`).
- Reproduce: from `scripts/`, `python3 exp76_gate.py ../results` and `python3 exp76_b2.py ../results`.
