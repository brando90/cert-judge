# 12-02-2026 — Experiment 75: falsification suite (fresh-task test, shuffled-label and permuted-rating controls, oracle task marginal, task-clustered bootstrap)

**Bottom line: preregistered primary verdict NEGATIVE; file-level signal SUPPORTED.**
- Primary judge gpt-6-astra (reasoning high, verbalized zero-demo H4 prompt, Codex CLI `--sandbox read-only`, TTJ Exp 28 harness), vs the leave-one-task-out constant (CONST):
  - `native_main` (100 files, 25 tasks, 316 ratings): RPS 0.0381 vs 0.0740, dRPS -0.0359 [-0.0567, -0.0180], dCE -0.290 nats [-0.456, -0.155], dTVD -0.156 [-0.211, -0.104]. Sealed 10-task test: dRPS -0.0318 [-0.0505, -0.0162]. Secondary: Spearman 0.664, signed bias -0.014 on the 0-5 scale, MAE 0.227.
  - `old` (75 files on 25 task-disjoint tasks, 195 expert ratings): RPS 0.1848 vs 0.1825, dRPS +0.0023 [-0.0618, +0.0663], dCE +0.505 [-0.063, +1.090], dTVD -0.099 [-0.220, +0.017]. Falsifier F_a (fresh-task hi >= 0) FIRES, so the preregistered verdict is NEGATIVE: transfer of calibrated forecasts to new tasks is **not demonstrated** (the interval is wide; this is not a demonstrated loss).
- No frontier arm beats CONST_LOTO_old with hi < 0: claude-opus-5-5-high dRPS -0.0517 [-0.1059, +0.0015], gemini-4-argon-high -0.0496 [-0.1070, +0.0076]; both beat CONST on dTVD (CIs exclude 0) but not on RPS or CE.
- Shuffle controls (P = 2000): every frontier arm has global-shuffle p = 0.0005 (the minimum) on both sets, and within-task shuffle p <= 0.0065 on both sets (primary: 0.0005 native, 0.0065 old). The judges rank files within a task; the preregistered file-level claim is SUPPORTED.
- Oracle task marginal (leave-one-file-out within task): on `native_main` frontier arms beat it; on `old` all lose to it (oracle RPS 0.0959). The fresh-task gap is task-level calibration, consistent with a rater-pool shift: 73.1% of `native_main` ratings are 5 (human mean 4.552) vs 11.3% on `old` (human mean 2.627), and frontier judges are lenient on `old` (signed bias +0.30 to +0.40).
- Prior reference does not survive: gpt-4.1 native 6-class logprobs + LOTO ce_map (Exp 69B prompt, OpenAI API, committed forecasts) loses to CONST on `native_main` (RPS 0.0790 vs 0.0740, dRPS +0.0050 [+0.0005, +0.0112]) and fails the global shuffle (p = 1.0). Its -0.645 Spearman after the LOTO map is a fold artifact (each held-out task gets its own intercept), not a signal.

**Independent replication of ub9sc's E80.** E80 (personal-codex lane, 10,000 shuffles) tests only the gpt-4.1 ce_map reference on the previously opened 10-task sealed split and finds it INCONCLUSIVE (dRPS CI contains 0), and states that a fresh-task test was not testable with its inputs. Exp 75 is a separate code path (`scripts/cj_lib.py`, vectorized scorer checked against `metrics.py`) that agrees on the reference (no win over CONST; here it loses under 25-task LOTO) and adds what E80 lacked: frontier judges as primary, a task-disjoint 25-task `old` set, a rating-pool redeal control and an oracle task-marginal ceiling.

Status: real full run, CPU only, $0 (committed forecasts plus the Exp 77 forecasts; no model calls in this experiment). Coverage 175/175 for all 11 scored arms; grok-4.7 (19/175, Grok free-tier limit) is excluded. Tables below are rendered by `scripts/render.py` from `results/exp75_falsification.json`; `scripts/check_numbers.py` passes on this prose.

## Answer to "is the cert judge correct?"
Frontier verbalized judges carry real, shuffle-proof file-level information (Spearman 0.54 to 0.75 across frontier arms and both sets). As calibrated probability forecasts of expert ratings they beat a constant on the 25 tasks they were developed on, but that is not shown on 25 task-disjoint tasks. The defensible claim is "ranks files within a task"; "calibrated forecasts that transfer to new tasks and raters" is not supported at this sample size.

## Full tables (rendered from the JSON)

### Arms (model and harness)
| arm | model | harness | group |
|---|---|---|---|
| h4_codex_astra | gpt-6-astra (reasoning high), verbalized | Codex CLI (Vals ChatGPT plan), TTJ Exp 28 | frontier |
| h4_agy_argon | gemini-4-argon-high, verbalized | Antigravity CLI, TTJ Exp 28 | frontier |
| h4_agy_opus | claude-opus-5-5-high, verbalized | mixed harness: 165/175 Antigravity CLI + 10/175 (item091-item100) Claude CLI `claude -p --model claude-opus-5-5 --effort high`, TTJ Exp 28 | frontier |
| h4_codex_astra_rerun_1202 | gpt-6-astra (reasoning high), verbalized, same-harness rerun 12-02-2026 | Codex CLI (Vals ChatGPT plan), TTJ Exp 28 run_h4_frontier.py unchanged | frontier |
| api_verbal_gpt_5_4 | gpt-5.4 (reasoning medium), verbalized | OpenAI chat completions API (Koyejo-lab key) | api |
| api_verbal_gpt_4_1 | gpt-4.1 (T=0), verbalized | OpenAI chat completions API (Koyejo-lab key) | api |
| api_native_gpt_5_4 | gpt-5.4 (reasoning none), native digit logprobs top-5 | OpenAI chat completions API (Koyejo-lab key) | api_native |
| api_native_gpt_4_1 | gpt-4.1 (T=0), native digit logprobs top-20 | OpenAI chat completions API (Koyejo-lab key) | api_native |
| ow_verbal_qwen3_8b | Qwen/Qwen3-8B (thinking off), verbalized | vLLM 0.30 on SNAP mercury2, greedy | open_weight_extra |
| ow_native_qwen3_8b | Qwen/Qwen3-8B (thinking off), native digit logprobs | vLLM 0.30 on SNAP mercury2, greedy | open_weight_extra |
| ow_verbal_gpt_oss_20b | openai/gpt-oss-20b, verbalized | vLLM 0.30 on SNAP mercury2, greedy | open_weight_extra |

### T1 native_main (100 files, 25 tasks, 316 ratings), vs CONST_LOTO
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_codex_astra | 0.0381 | 0.0740 | 0.515 | -0.0359 [-0.0567, -0.0180] | -0.290 [-0.456, -0.155] | -0.156 [-0.211, -0.104] | 0.664 [0.379, 0.838] | 0.910 [0.828, 0.945] | 4.54 / 4.55 / -0.01 / 0.23 / 0.91 |
| h4_agy_argon | 0.0379 | 0.0740 | 0.512 | -0.0362 [-0.0608, -0.0142] | -0.324 [-0.533, -0.145] | -0.129 [-0.194, -0.064] | 0.572 [0.303, 0.765] | 0.904 [0.749, 0.960] | 4.48 / 4.55 / -0.07 / 0.26 / 0.89 |
| h4_agy_opus | 0.0417 | 0.0740 | 0.564 | -0.0323 [-0.0589, -0.0094] | -0.258 [-0.474, -0.073] | -0.066 [-0.130, -0.007] | 0.536 [0.275, 0.739] | 0.919 [0.786, 0.959] | 4.32 / 4.55 / -0.23 / 0.35 / 0.85 |
| h4_codex_astra_rerun_1202 | 0.0386 | 0.0740 | 0.521 | -0.0354 [-0.0561, -0.0175] | -0.285 [-0.444, -0.148] | -0.149 [-0.203, -0.098] | 0.623 [0.335, 0.804] | 0.905 [0.815, 0.942] | 4.53 / 4.55 / -0.02 / 0.24 / 0.90 |
| api_verbal_gpt_5_4 | 0.0588 | 0.0740 | 0.794 | -0.0153 [-0.0423, 0.0100] | -0.097 [-0.332, 0.115] | -0.011 [-0.085, 0.061] | 0.645 [0.422, 0.801] | 0.851 [0.699, 0.914] | 4.09 / 4.55 / -0.46 / 0.52 / 0.71 |
| api_verbal_gpt_4_1 | 0.0731 | 0.0740 | 0.988 | -0.0009 [-0.0135, 0.0111] | 0.573 [0.019, 1.349] | -0.075 [-0.119, -0.028] | 0.200 [-0.048, 0.418] | 0.498 [-0.193, 0.772] | 4.86 / 4.55 / +0.31 / 0.42 / 0.28 |
| api_native_gpt_5_4 | 0.1272 | 0.0740 | 1.718 | 0.0532 [0.0130, 0.0913] | 12.642 [10.069, 15.380] | 0.234 [0.125, 0.339] | 0.330 [0.093, 0.552] | 0.583 [0.228, 0.781] | 4.10 / 4.55 / -0.45 / 0.65 / 0.49 |
| api_native_gpt_4_1 | 0.0782 | 0.0740 | 1.055 | 0.0041 [-0.0098, 0.0186] | 6.134 [3.330, 9.188] | -0.092 [-0.162, -0.017] | 0.309 [0.004, 0.550] | 0.637 [0.252, 0.813] | 4.94 / 4.55 / +0.39 / 0.39 / 0.38 |
| ow_verbal_qwen3_8b | 0.2701 | 0.0740 | 3.647 | 0.1960 [0.1389, 0.2574] | 4.743 [2.817, 7.123] | 0.384 [0.295, 0.465] | -0.192 [-0.446, 0.109] | -0.258 [-0.509, 0.068] | 3.38 / 4.55 / -1.17 / 1.62 / -0.14 |
| ow_native_qwen3_8b | 0.1952 | 0.0740 | 2.636 | 0.1211 [0.0809, 0.1581] | 2.840 [2.183, 3.497] | 0.441 [0.313, 0.547] | 0.073 [-0.196, 0.331] | 0.190 [-0.104, 0.390] | 3.64 / 4.55 / -0.91 / 1.12 / 0.06 |
| ow_verbal_gpt_oss_20b | 0.1468 | 0.0740 | 1.982 | 0.0727 [0.0172, 0.1367] | 1.486 [0.582, 2.624] | 0.106 [-0.001, 0.216] | 0.290 [0.047, 0.514] | 0.430 [0.124, 0.669] | 3.73 / 4.55 / -0.82 / 0.94 / 0.30 |

### T1 native_main sealed 69C test split (10 tasks), vs CONST fit on train
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_codex_astra | 0.0241 | 0.0558 | 0.431 | -0.0318 [-0.0505, -0.0162] | -0.334 [-0.442, -0.216] | -0.220 [-0.287, -0.141] | 0.540 [-0.077, 0.782] | 0.898 [-0.042, 0.985] | 4.77 / 4.77 / +0.01 / 0.18 / 0.85 |
| h4_agy_argon | 0.0220 | 0.0558 | 0.394 | -0.0338 [-0.0548, -0.0205] | -0.352 [-0.516, -0.236] | -0.182 [-0.235, -0.125] | 0.439 [0.014, 0.755] | 0.926 [-0.018, 0.980] | 4.68 / 4.77 / -0.08 / 0.22 / 0.88 |
| h4_agy_opus | 0.0339 | 0.0558 | 0.608 | -0.0219 [-0.0501, -0.0056] | -0.195 [-0.453, -0.040] | -0.060 [-0.090, -0.029] | 0.259 [-0.115, 0.519] | 0.893 [-0.069, 0.972] | 4.43 / 4.77 / -0.33 / 0.42 / 0.75 |
| h4_codex_astra_rerun_1202 | 0.0240 | 0.0558 | 0.430 | -0.0318 [-0.0518, -0.0161] | -0.343 [-0.495, -0.204] | -0.215 [-0.280, -0.141] | 0.511 [-0.004, 0.747] | 0.894 [-0.072, 0.981] | 4.77 / 4.77 / -0.00 / 0.19 / 0.85 |
| api_verbal_gpt_5_4 | 0.0515 | 0.0558 | 0.922 | -0.0044 [-0.0347, 0.0191] | -0.042 [-0.314, 0.179] | -0.015 [-0.073, 0.049] | 0.503 [0.111, 0.696] | 0.729 [0.123, 0.915] | 4.30 / 4.77 / -0.47 / 0.55 / 0.56 |
| api_verbal_gpt_4_1 | 0.0428 | 0.0558 | 0.766 | -0.0130 [-0.0310, 0.0120] | 0.368 [-0.355, 1.575] | -0.185 [-0.271, -0.079] | -0.083 [-0.466, 0.239] | 0.084 [-0.539, 0.220] | 4.90 / 4.77 / +0.13 / 0.29 / 0.00 |
| api_native_gpt_5_4 | 0.1476 | 0.0558 | 2.643 | 0.0917 [0.0370, 0.1441] | 12.192 [8.879, 15.851] | 0.271 [0.145, 0.389] | 0.274 [-0.230, 0.551] | 0.421 [-0.232, 0.767] | 4.03 / 4.77 / -0.73 / 0.82 / 0.27 |
| api_native_gpt_4_1 | 0.0416 | 0.0558 | 0.746 | -0.0142 [-0.0328, 0.0122] | 3.295 [-0.138, 7.900] | -0.239 [-0.364, -0.086] | -0.105 [-0.348, 0.192] | 0.890 [-0.123, 0.987] | 4.98 / 4.77 / +0.21 / 0.21 / 0.35 |
| ow_verbal_qwen3_8b | 0.3032 | 0.0558 | 5.432 | 0.2474 [0.1657, 0.3454] | 3.678 [2.249, 5.314] | 0.376 [0.264, 0.480] | -0.192 [-0.395, 0.078] | -0.289 [-0.471, 0.050] | 3.20 / 4.77 / -1.57 / 1.83 / -0.11 |
| ow_native_qwen3_8b | 0.2164 | 0.0558 | 3.876 | 0.1605 [0.1106, 0.2007] | 3.538 [2.543, 4.433] | 0.494 [0.331, 0.603] | -0.080 [-0.569, 0.496] | 0.131 [-0.498, 0.449] | 3.62 / 4.77 / -1.14 / 1.27 / 0.03 |
| ow_verbal_gpt_oss_20b | 0.1826 | 0.0558 | 3.271 | 0.1268 [0.0194, 0.2600] | 1.954 [0.070, 4.251] | 0.101 [-0.065, 0.281] | 0.157 [-0.258, 0.504] | 0.183 [-0.066, 0.539] | 3.70 / 4.77 / -1.07 / 1.17 / 0.10 |

### T5 FRESH old set (75 files, 25 disjoint tasks, 195 expert ratings), vs CONST_LOTO_old
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_codex_astra | 0.1848 | 0.1825 | 1.013 | 0.0023 [-0.0618, 0.0663] | 0.505 [-0.063, 1.090] | -0.099 [-0.220, 0.017] | 0.625 [0.322, 0.841] | 0.637 [0.324, 0.837] | 2.95 / 2.63 / +0.32 / 0.97 / 0.62 |
| h4_agy_argon | 0.1329 | 0.1825 | 0.728 | -0.0496 [-0.1070, 0.0076] | -0.222 [-0.647, 0.203] | -0.193 [-0.299, -0.087] | 0.752 [0.527, 0.896] | 0.751 [0.532, 0.874] | 3.02 / 2.63 / +0.40 / 0.79 / 0.73 |
| h4_agy_opus | 0.1307 | 0.1825 | 0.716 | -0.0517 [-0.1059, 0.0015] | -0.329 [-0.689, 0.007] | -0.179 [-0.279, -0.082] | 0.654 [0.381, 0.831] | 0.726 [0.539, 0.836] | 2.93 / 2.63 / +0.30 / 0.84 / 0.71 |
| h4_codex_astra_rerun_1202 | 0.1785 | 0.1825 | 0.978 | -0.0040 [-0.0694, 0.0616] | 0.565 [-0.060, 1.160] | -0.105 [-0.230, 0.012] | 0.666 [0.361, 0.874] | 0.677 [0.358, 0.869] | 3.02 / 2.63 / +0.39 / 0.93 / 0.65 |
| api_verbal_gpt_5_4 | 0.1525 | 0.1825 | 0.836 | -0.0299 [-0.0862, 0.0264] | 0.171 [-0.429, 0.960] | -0.158 [-0.263, -0.056] | 0.634 [0.352, 0.819] | 0.683 [0.463, 0.828] | 3.20 / 2.63 / +0.58 / 0.89 / 0.63 |
| api_verbal_gpt_4_1 | 0.3318 | 0.1825 | 1.819 | 0.1494 [0.0537, 0.2398] | 11.521 [7.838, 15.375] | 0.125 [-0.010, 0.244] | 0.649 [0.418, 0.811] | 0.584 [0.365, 0.721] | 4.33 / 2.63 / +1.70 / 1.78 / 0.26 |
| api_native_gpt_5_4 | 0.1619 | 0.1825 | 0.887 | -0.0206 [-0.0735, 0.0284] | 10.856 [8.275, 13.364] | -0.089 [-0.207, 0.027] | 0.713 [0.462, 0.894] | 0.753 [0.518, 0.900] | 3.12 / 2.63 / +0.49 / 0.83 / 0.69 |
| api_native_gpt_4_1 | 0.3296 | 0.1825 | 1.806 | 0.1471 [0.0701, 0.2165] | 15.713 [12.511, 18.863] | 0.130 [-0.001, 0.238] | 0.285 [-0.016, 0.565] | 0.167 [-0.150, 0.551] | 3.77 / 2.63 / +1.15 / 1.68 / 0.12 |
| ow_verbal_qwen3_8b | 0.4250 | 0.1825 | 2.329 | 0.2425 [0.1852, 0.2963] | 12.762 [9.233, 16.077] | 0.179 [0.102, 0.249] | -0.172 [-0.388, 0.094] | -0.214 [-0.446, 0.033] | 2.55 / 2.63 / -0.07 / 2.27 / -0.21 |
| ow_native_qwen3_8b | 0.2399 | 0.1825 | 1.315 | 0.0575 [0.0144, 0.1003] | 2.858 [1.780, 4.030] | 0.057 [-0.023, 0.134] | 0.137 [-0.163, 0.372] | 0.139 [-0.145, 0.389] | 3.28 / 2.63 / +0.65 / 1.31 / 0.03 |
| ow_verbal_gpt_oss_20b | 0.1818 | 0.1825 | 0.996 | -0.0007 [-0.0714, 0.0717] | 2.202 [0.336, 4.381] | -0.098 [-0.204, 0.004] | 0.555 [0.273, 0.741] | 0.616 [0.385, 0.772] | 2.81 / 2.63 / +0.18 / 1.01 / 0.61 |

### T5 old set vs CONST transferred from native_main
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_codex_astra | 0.1848 | 0.3567 | 0.518 | -0.1719 [-0.2672, -0.0716] | -0.838 [-1.402, -0.306] | -0.207 [-0.316, -0.097] | n/a | n/a | 2.95 / 2.63 / +0.32 / 0.97 / 0.62 |
| h4_agy_argon | 0.1329 | 0.3567 | 0.373 | -0.2238 [-0.3126, -0.1418] | -1.565 [-2.089, -1.054] | -0.301 [-0.411, -0.201] | n/a | n/a | 3.02 / 2.63 / +0.40 / 0.79 / 0.73 |
| h4_agy_opus | 0.1307 | 0.3567 | 0.367 | -0.2260 [-0.3124, -0.1451] | -1.672 [-2.167, -1.189] | -0.288 [-0.395, -0.189] | n/a | n/a | 2.93 / 2.63 / +0.30 / 0.84 / 0.71 |
| h4_codex_astra_rerun_1202 | 0.1785 | 0.3567 | 0.500 | -0.1782 [-0.2715, -0.0807] | -0.778 [-1.339, -0.262] | -0.213 [-0.322, -0.106] | n/a | n/a | 3.02 / 2.63 / +0.39 / 0.93 / 0.65 |
| api_verbal_gpt_5_4 | 0.1525 | 0.3567 | 0.428 | -0.2042 [-0.2849, -0.1276] | -1.172 [-1.896, -0.136] | -0.266 [-0.361, -0.178] | n/a | n/a | 3.20 / 2.63 / +0.58 / 0.89 / 0.63 |
| api_verbal_gpt_4_1 | 0.3318 | 0.3567 | 0.930 | -0.0249 [-0.0866, 0.0235] | 10.178 [6.969, 13.538] | 0.016 [-0.031, 0.060] | n/a | n/a | 4.33 / 2.63 / +1.70 / 1.78 / 0.26 |
| api_native_gpt_5_4 | 0.1619 | 0.3567 | 0.454 | -0.1948 [-0.2705, -0.1219] | 9.514 [7.443, 11.526] | -0.197 [-0.278, -0.120] | n/a | n/a | 3.12 / 2.63 / +0.49 / 0.83 / 0.69 |
| api_native_gpt_4_1 | 0.3296 | 0.3567 | 0.924 | -0.0271 [-0.1011, 0.0436] | 14.370 [11.550, 17.049] | 0.022 [-0.060, 0.105] | n/a | n/a | 3.77 / 2.63 / +1.15 / 1.68 / 0.12 |
| ow_verbal_qwen3_8b | 0.4250 | 0.3567 | 1.191 | 0.0683 [-0.0554, 0.1973] | 11.419 [8.064, 14.844] | 0.071 [-0.054, 0.202] | n/a | n/a | 2.55 / 2.63 / -0.07 / 2.27 / -0.21 |
| ow_native_qwen3_8b | 0.2399 | 0.3567 | 0.673 | -0.1168 [-0.1767, -0.0496] | 1.515 [0.622, 2.468] | -0.052 [-0.182, 0.088] | n/a | n/a | 3.28 / 2.63 / +0.65 / 1.31 / 0.03 |
| ow_verbal_gpt_oss_20b | 0.1818 | 0.3567 | 0.510 | -0.1749 [-0.2626, -0.0954] | 0.859 [-0.755, 2.771] | -0.206 [-0.281, -0.133] | n/a | n/a | 2.81 / 2.63 / +0.18 / 1.01 / 0.61 |

### T5 old set, ce_map fitted on native_main then frozen, vs CONST_LOTO_old
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_codex_astra | 0.1842 | 0.1825 | 1.009 | 0.0017 [-0.0638, 0.0654] | 0.659 [-0.025, 1.315] | -0.120 [-0.247, -0.007] | n/a | n/a | 3.06 / 2.63 / +0.43 / 1.05 / 0.58 |
| h4_agy_argon | 0.1397 | 0.1825 | 0.766 | -0.0428 [-0.1003, 0.0158] | 0.284 [-0.336, 0.936] | -0.179 [-0.290, -0.073] | n/a | n/a | 3.09 / 2.63 / +0.47 / 0.82 / 0.71 |
| h4_agy_opus | 0.1454 | 0.1825 | 0.797 | -0.0371 [-0.0931, 0.0195] | 0.555 [-0.107, 1.225] | -0.149 [-0.256, -0.045] | n/a | n/a | 2.99 / 2.63 / +0.36 / 0.84 / 0.71 |
| h4_codex_astra_rerun_1202 | 0.1769 | 0.1825 | 0.970 | -0.0055 [-0.0739, 0.0615] | 0.596 [-0.098, 1.258] | -0.130 [-0.263, -0.012] | n/a | n/a | 3.13 / 2.63 / +0.51 / 1.01 / 0.61 |
| api_verbal_gpt_5_4 | 0.2120 | 0.1825 | 1.162 | 0.0295 [-0.0461, 0.1024] | 0.832 [0.126, 1.515] | -0.093 [-0.234, 0.029] | n/a | n/a | 3.65 / 2.63 / +1.03 / 1.22 / 0.50 |
| api_verbal_gpt_4_1 | 0.2372 | 0.1825 | 1.300 | 0.0548 [-0.0223, 0.1306] | 0.806 [0.178, 1.388] | 0.006 [-0.126, 0.119] | n/a | n/a | 3.87 / 2.63 / +1.24 / 1.41 / 0.40 |
| api_native_gpt_5_4 | 0.2035 | 0.1825 | 1.115 | 0.0210 [-0.0406, 0.0828] | 0.519 [0.021, 0.987] | -0.029 [-0.144, 0.072] | n/a | n/a | 3.78 / 2.63 / +1.15 / 1.30 / 0.44 |
| api_native_gpt_4_1 | 0.2321 | 0.1825 | 1.272 | 0.0496 [-0.0166, 0.1112] | 0.928 [0.399, 1.419] | -0.012 [-0.111, 0.072] | n/a | n/a | 2.72 / 2.63 / +0.09 / 1.30 / 0.27 |
| ow_verbal_qwen3_8b | 0.3721 | 0.1825 | 2.039 | 0.1896 [0.0852, 0.2923] | 1.791 [1.022, 2.514] | 0.100 [-0.047, 0.229] | n/a | n/a | 4.61 / 2.63 / +1.99 / 2.03 / 0.02 |
| ow_native_qwen3_8b | 0.3364 | 0.1825 | 1.844 | 0.1539 [0.0616, 0.2400] | 1.284 [0.633, 1.883] | 0.093 [-0.031, 0.204] | n/a | n/a | 4.44 / 2.63 / +1.82 / 1.93 / 0.00 |
| ow_verbal_gpt_oss_20b | 0.2856 | 0.1825 | 1.565 | 0.1032 [0.0233, 0.1800] | 1.035 [0.389, 1.607] | 0.054 [-0.073, 0.167] | n/a | n/a | 4.26 / 2.63 / +1.63 / 1.71 / 0.17 |

### T6 native_main vs ORACLE task marginal (leave-one-file-out within task; 'baseline' column = oracle)
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_codex_astra | 0.0381 | 0.0704 | 0.541 | -0.0323 [-0.0503, -0.0171] | -0.177 [-0.278, -0.084] | -0.121 [-0.160, -0.079] | n/a | n/a | 4.54 / 4.55 / -0.01 / 0.23 / 0.91 |
| h4_agy_argon | 0.0379 | 0.0704 | 0.538 | -0.0325 [-0.0552, -0.0137] | -0.211 [-0.357, -0.078] | -0.094 [-0.147, -0.037] | n/a | n/a | 4.48 / 4.55 / -0.07 / 0.26 / 0.89 |
| h4_agy_opus | 0.0417 | 0.0704 | 0.593 | -0.0287 [-0.0540, -0.0079] | -0.145 [-0.296, -0.000] | -0.031 [-0.097, 0.035] | n/a | n/a | 4.32 / 4.55 / -0.23 / 0.35 / 0.85 |
| h4_codex_astra_rerun_1202 | 0.0386 | 0.0704 | 0.548 | -0.0318 [-0.0497, -0.0169] | -0.172 [-0.278, -0.077] | -0.114 [-0.152, -0.074] | n/a | n/a | 4.53 / 4.55 / -0.02 / 0.24 / 0.90 |
| api_verbal_gpt_5_4 | 0.0588 | 0.0704 | 0.835 | -0.0116 [-0.0368, 0.0111] | 0.016 [-0.154, 0.181] | 0.024 [-0.045, 0.095] | n/a | n/a | 4.09 / 4.55 / -0.46 / 0.52 / 0.71 |
| api_verbal_gpt_4_1 | 0.0731 | 0.0704 | 1.039 | 0.0027 [-0.0119, 0.0212] | 0.686 [0.101, 1.415] | -0.040 [-0.086, 0.016] | n/a | n/a | 4.86 / 4.55 / +0.31 / 0.42 / 0.28 |
| api_native_gpt_5_4 | 0.1272 | 0.0704 | 1.807 | 0.0568 [0.0184, 0.0926] | 12.755 [10.061, 15.374] | 0.269 [0.171, 0.369] | n/a | n/a | 4.10 / 4.55 / -0.45 / 0.65 / 0.49 |
| api_native_gpt_4_1 | 0.0782 | 0.0704 | 1.110 | 0.0078 [-0.0102, 0.0307] | 6.247 [3.542, 9.063] | -0.057 [-0.126, 0.021] | n/a | n/a | 4.94 / 4.55 / +0.39 / 0.39 / 0.38 |
| ow_verbal_qwen3_8b | 0.2701 | 0.0704 | 3.836 | 0.1997 [0.1435, 0.2586] | 4.856 [2.843, 7.271] | 0.419 [0.329, 0.512] | n/a | n/a | 3.38 / 4.55 / -1.17 / 1.62 / -0.14 |
| ow_native_qwen3_8b | 0.1952 | 0.0704 | 2.772 | 0.1248 [0.0878, 0.1587] | 2.953 [2.351, 3.543] | 0.476 [0.361, 0.587] | n/a | n/a | 3.64 / 4.55 / -0.91 / 1.12 / 0.06 |
| ow_verbal_gpt_oss_20b | 0.1468 | 0.0704 | 2.085 | 0.0764 [0.0201, 0.1402] | 1.599 [0.667, 2.721] | 0.141 [0.044, 0.248] | n/a | n/a | 3.73 / 4.55 / -0.82 / 0.94 / 0.30 |

### T6 old vs ORACLE task marginal
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_codex_astra | 0.1848 | 0.0959 | 1.927 | 0.0889 [0.0430, 0.1470] | 1.087 [0.617, 1.572] | 0.145 [0.048, 0.238] | n/a | n/a | 2.95 / 2.63 / +0.32 / 0.97 / 0.62 |
| h4_agy_argon | 0.1329 | 0.0959 | 1.385 | 0.0370 [0.0014, 0.0763] | 0.360 [0.047, 0.688] | 0.050 [-0.025, 0.131] | n/a | n/a | 3.02 / 2.63 / +0.40 / 0.79 / 0.73 |
| h4_agy_opus | 0.1307 | 0.0959 | 1.363 | 0.0348 [0.0029, 0.0679] | 0.253 [0.012, 0.502] | 0.064 [-0.005, 0.139] | n/a | n/a | 2.93 / 2.63 / +0.30 / 0.84 / 0.71 |
| h4_codex_astra_rerun_1202 | 0.1785 | 0.0959 | 1.860 | 0.0825 [0.0353, 0.1404] | 1.147 [0.648, 1.657] | 0.138 [0.042, 0.232] | n/a | n/a | 3.02 / 2.63 / +0.39 / 0.93 / 0.65 |
| api_verbal_gpt_5_4 | 0.1525 | 0.0959 | 1.590 | 0.0566 [0.0194, 0.0980] | 0.753 [0.178, 1.509] | 0.085 [0.005, 0.166] | n/a | n/a | 3.20 / 2.63 / +0.58 / 0.89 / 0.63 |
| api_verbal_gpt_4_1 | 0.3318 | 0.0959 | 3.460 | 0.2359 [0.1628, 0.3032] | 12.103 [8.430, 15.944] | 0.368 [0.261, 0.462] | n/a | n/a | 4.33 / 2.63 / +1.70 / 1.78 / 0.26 |
| api_native_gpt_5_4 | 0.1619 | 0.0959 | 1.688 | 0.0660 [0.0316, 0.1044] | 11.439 [8.902, 13.829] | 0.155 [0.039, 0.260] | n/a | n/a | 3.12 / 2.63 / +0.49 / 0.83 / 0.69 |
| api_native_gpt_4_1 | 0.3296 | 0.0959 | 3.436 | 0.2336 [0.1641, 0.2954] | 16.295 [13.243, 19.508] | 0.373 [0.264, 0.469] | n/a | n/a | 3.77 / 2.63 / +1.15 / 1.68 / 0.12 |
| ow_verbal_qwen3_8b | 0.4250 | 0.0959 | 4.431 | 0.3291 [0.2557, 0.4001] | 13.344 [9.909, 16.676] | 0.422 [0.337, 0.510] | n/a | n/a | 2.55 / 2.63 / -0.07 / 2.27 / -0.21 |
| ow_native_qwen3_8b | 0.2399 | 0.0959 | 2.501 | 0.1440 [0.0907, 0.2005] | 3.440 [2.369, 4.734] | 0.300 [0.188, 0.410] | n/a | n/a | 3.28 / 2.63 / +0.65 / 1.31 / 0.03 |
| ow_verbal_gpt_oss_20b | 0.1818 | 0.0959 | 1.895 | 0.0859 [0.0468, 0.1281] | 2.785 [1.015, 4.988] | 0.146 [0.074, 0.217] | n/a | n/a | 2.81 / 2.63 / +0.18 / 1.01 / 0.61 |

### T2-T4 permutation controls (P=2000; p = (1+#perm<=real)/(1+P); statistic task-mean RPS, CE, TVD)
| arm | set | control | real RPS | perm mean RPS | p RPS | p CE | p TVD |
|---|---|---|---|---|---|---|---|
| h4_codex_astra | native | global | 0.0381 | 0.1215 | 0.0005 | 0.0005 | 0.0005 |
| h4_codex_astra | native | within_task | 0.0381 | 0.0698 | 0.0005 | 0.0005 | 0.0005 |
| h4_codex_astra | native | rating_pool_within_task | 0.0381 | 0.0705 | 0.0005 | 0.0005 | 0.0005 |
| h4_codex_astra | old | global | 0.1848 | 0.3426 | 0.0005 | 0.0005 | 0.0005 |
| h4_codex_astra | old | within_task | 0.1848 | 0.2014 | 0.0065 | 0.0085 | 0.0895 |
| h4_codex_astra | old | rating_pool_within_task | 0.1848 | 0.2014 | 0.0015 | 0.0020 | 0.0190 |
| h4_agy_argon | native | global | 0.0379 | 0.1047 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_argon | native | within_task | 0.0379 | 0.0709 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_argon | native | rating_pool_within_task | 0.0379 | 0.0721 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_argon | old | global | 0.1329 | 0.2890 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_argon | old | within_task | 0.1329 | 0.1507 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_argon | old | rating_pool_within_task | 0.1329 | 0.1506 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_opus | native | global | 0.0417 | 0.1009 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_opus | native | within_task | 0.0417 | 0.0724 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_opus | native | rating_pool_within_task | 0.0417 | 0.0731 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_opus | old | global | 0.1307 | 0.2688 | 0.0005 | 0.0005 | 0.0005 |
| h4_agy_opus | old | within_task | 0.1307 | 0.1474 | 0.0005 | 0.0005 | 0.0025 |
| h4_agy_opus | old | rating_pool_within_task | 0.1307 | 0.1474 | 0.0005 | 0.0005 | 0.0005 |
| h4_codex_astra_rerun_1202 | native | global | 0.0386 | 0.1214 | 0.0005 | 0.0005 | 0.0005 |
| h4_codex_astra_rerun_1202 | native | within_task | 0.0386 | 0.0697 | 0.0005 | 0.0005 | 0.0005 |
| h4_codex_astra_rerun_1202 | native | rating_pool_within_task | 0.0386 | 0.0703 | 0.0005 | 0.0005 | 0.0005 |
| h4_codex_astra_rerun_1202 | old | global | 0.1785 | 0.3418 | 0.0005 | 0.0005 | 0.0005 |
| h4_codex_astra_rerun_1202 | old | within_task | 0.1785 | 0.1949 | 0.0080 | 0.0545 | 0.0665 |
| h4_codex_astra_rerun_1202 | old | rating_pool_within_task | 0.1785 | 0.1948 | 0.0015 | 0.0115 | 0.0145 |
| api_verbal_gpt_5_4 | native | global | 0.0588 | 0.1235 | 0.0005 | 0.0005 | 0.0005 |
| api_verbal_gpt_5_4 | native | within_task | 0.0588 | 0.0870 | 0.0005 | 0.0005 | 0.0005 |
| api_verbal_gpt_5_4 | native | rating_pool_within_task | 0.0588 | 0.0871 | 0.0005 | 0.0005 | 0.0005 |
| api_verbal_gpt_5_4 | old | global | 0.1525 | 0.2820 | 0.0005 | 0.0005 | 0.0005 |
| api_verbal_gpt_5_4 | old | within_task | 0.1525 | 0.1649 | 0.0060 | 0.3363 | 0.0095 |
| api_verbal_gpt_5_4 | old | rating_pool_within_task | 0.1525 | 0.1649 | 0.0010 | 0.3603 | 0.0010 |
| api_verbal_gpt_4_1 | native | global | 0.0731 | 0.0852 | 0.0015 | 0.0035 | 0.0085 |
| api_verbal_gpt_4_1 | native | within_task | 0.0731 | 0.0791 | 0.1119 | 0.0630 | 0.1254 |
| api_verbal_gpt_4_1 | native | rating_pool_within_task | 0.0731 | 0.0821 | 0.0005 | 0.0005 | 0.0160 |
| api_verbal_gpt_4_1 | old | global | 0.3318 | 0.3787 | 0.0005 | 0.0155 | 0.5652 |
| api_verbal_gpt_4_1 | old | within_task | 0.3318 | 0.3330 | 0.2819 | 0.7931 | 0.9420 |
| api_verbal_gpt_4_1 | old | rating_pool_within_task | 0.3318 | 0.3330 | 0.2359 | 0.7421 | 0.8156 |
| api_native_gpt_5_4 | native | global | 0.1272 | 0.1730 | 0.0005 | 0.0005 | 0.0005 |
| api_native_gpt_5_4 | native | within_task | 0.1272 | 0.1490 | 0.0050 | 0.0605 | 0.0360 |
| api_native_gpt_5_4 | native | rating_pool_within_task | 0.1272 | 0.1499 | 0.0005 | 0.0365 | 0.0240 |
| api_native_gpt_5_4 | old | global | 0.1619 | 0.3070 | 0.0005 | 0.0005 | 0.0005 |
| api_native_gpt_5_4 | old | within_task | 0.1619 | 0.1737 | 0.0065 | 0.0395 | 0.1809 |
| api_native_gpt_5_4 | old | rating_pool_within_task | 0.1619 | 0.1736 | 0.0035 | 0.0855 | 0.1494 |
| api_native_gpt_4_1 | native | global | 0.0782 | 0.0956 | 0.0005 | 0.0340 | 0.0055 |
| api_native_gpt_4_1 | native | within_task | 0.0782 | 0.0869 | 0.0085 | 0.5557 | 0.1444 |
| api_native_gpt_4_1 | native | rating_pool_within_task | 0.0782 | 0.0900 | 0.0005 | 0.1344 | 0.0915 |
| api_native_gpt_4_1 | old | global | 0.3296 | 0.3451 | 0.1979 | 0.9035 | 0.3888 |
| api_native_gpt_4_1 | old | within_task | 0.3296 | 0.3308 | 0.3473 | 0.4958 | 0.6097 |
| api_native_gpt_4_1 | old | rating_pool_within_task | 0.3296 | 0.3306 | 0.3813 | 0.4788 | 0.6082 |
| ow_verbal_qwen3_8b | native | global | 0.2701 | 0.2405 | 0.9990 | 0.9975 | 0.9925 |
| ow_verbal_qwen3_8b | native | within_task | 0.2701 | 0.2621 | 0.9115 | 0.8536 | 0.8981 |
| ow_verbal_qwen3_8b | native | rating_pool_within_task | 0.2701 | 0.2637 | 0.9490 | 0.8011 | 0.8786 |
| ow_verbal_qwen3_8b | old | global | 0.4250 | 0.3692 | 0.9810 | 1.0000 | 0.9850 |
| ow_verbal_qwen3_8b | old | within_task | 0.4250 | 0.4157 | 0.8706 | 0.9395 | 0.4008 |
| ow_verbal_qwen3_8b | old | rating_pool_within_task | 0.4250 | 0.4155 | 0.9015 | 0.9135 | 0.3443 |
| ow_native_qwen3_8b | native | global | 0.1952 | 0.1989 | 0.1204 | 0.0010 | 0.8946 |
| ow_native_qwen3_8b | native | within_task | 0.1952 | 0.1961 | 0.3158 | 0.0190 | 0.7916 |
| ow_native_qwen3_8b | native | rating_pool_within_task | 0.1952 | 0.1963 | 0.2354 | 0.0055 | 0.7086 |
| ow_native_qwen3_8b | old | global | 0.2399 | 0.2453 | 0.0325 | 0.1069 | 0.0960 |
| ow_native_qwen3_8b | old | within_task | 0.2399 | 0.2390 | 0.8146 | 0.3013 | 0.5402 |
| ow_native_qwen3_8b | old | rating_pool_within_task | 0.2399 | 0.2389 | 0.8756 | 0.3013 | 0.4463 |
| ow_verbal_gpt_oss_20b | native | global | 0.1468 | 0.1997 | 0.0005 | 0.0025 | 0.0005 |
| ow_verbal_gpt_oss_20b | native | within_task | 0.1468 | 0.1731 | 0.0005 | 0.0110 | 0.0020 |
| ow_verbal_gpt_oss_20b | native | rating_pool_within_task | 0.1468 | 0.1735 | 0.0005 | 0.0010 | 0.0005 |
| ow_verbal_gpt_oss_20b | old | global | 0.1818 | 0.3252 | 0.0005 | 0.0010 | 0.0005 |
| ow_verbal_gpt_oss_20b | old | within_task | 0.1818 | 0.1911 | 0.1564 | 0.0865 | 0.4523 |
| ow_verbal_gpt_oss_20b | old | rating_pool_within_task | 0.1818 | 0.1910 | 0.1139 | 0.0635 | 0.2929 |

### Reference: gpt-4.1 69B native 6-class logprobs + LOTO ce_map (Exp 69B prompt) (OpenAI API, committed Exp 69B forecasts)
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| ref_api_gpt_4_1_ce_map | 0.0790 | 0.0740 | 1.067 | 0.0050 [0.0005, 0.0112] | 0.054 [0.004, 0.122] | 0.010 [-0.006, 0.033] | -0.645 [-0.806, -0.295] | -0.407 [-0.634, -0.237] | 4.56 / 4.55 / +0.00 / 0.58 / -0.12 |
| control | p RPS | p CE | p TVD |
|---|---|---|---|
| global | 1.0000 | 1.0000 | 1.0000 |
| within_task | 0.8961 | 0.9045 | 0.4513 |
| rating_pool_within_task | 0.0095 | 0.0175 | 0.0240 |

### Baselines
- oracle task marginal on native_main: RPS 0.0704 (CONST_LOTO 0.0740)
- oracle task marginal on old_fresh: RPS 0.0959 (CONST_LOTO 0.1825)
- CONST transferred native->old: RPS 0.3567

### Coverage
- h4_codex_astra: native 100/100, old 75/75, invalid rows 0, complete=True
- h4_agy_argon: native 100/100, old 75/75, invalid rows 0, complete=True
- h4_agy_opus: native 100/100, old 75/75, invalid rows 0, complete=True
- h4_codex_astra_rerun_1202: native 100/100, old 75/75, invalid rows 0, complete=True
- grok_47: native 0/100, old 19/75, invalid rows 0, complete=False
- api_verbal_gpt_5_4: native 100/100, old 75/75, invalid rows 0, complete=True
- api_verbal_gpt_4_1: native 100/100, old 75/75, invalid rows 0, complete=True
- api_native_gpt_5_4: native 100/100, old 75/75, invalid rows 0, complete=True
- api_native_gpt_4_1: native 100/100, old 75/75, invalid rows 0, complete=True
- ow_verbal_qwen3_8b: native 100/100, old 75/75, invalid rows 0, complete=True
- ow_native_qwen3_8b: native 100/100, old 75/75, invalid rows 0, complete=True
- ow_verbal_gpt_oss_20b: native 100/100, old 75/75, invalid rows 0, complete=True

### Decision (preregistered, primary h4_codex_astra)
```
{
 "F_a_fresh_task_fails": true,
 "F_b_global_shuffle_fails": false,
 "verdict": "NEGATIVE",
 "file_level_claim_supported": true
}
```

## Caveats and deviations
- "Fresh" means task-disjoint from `native_main` and unused by any cert-judge proper-score selection (Exps 68-79). The `old` tasks were seen in earlier TTJ analyses (TTJ Exp 28 PREREG), and they come from a different rater pool (2-3 expert ratings per file: 30 files with 2, 45 with 3), so a rater/rubric shift and a task shift are confounded.
- claude-opus-5-5 forecasts are mixed-harness: 165/175 via Antigravity CLI and 10/175 (item091-item100) via `claude -p --model claude-opus-5-5 --effort high` (TTJ Exp 28 provenance; frozen, not rerun here).
- Seeds: PREREG names seed 75; the script uses fixed seeds 753-775 per report. B = 2000 and P = 2000 as preregistered.
- T4 is a rating-level redeal within task, not a by-rater-ID permutation (rater IDs are not in the committed data).
- QA (Codex CLI gpt-6-astra xhigh; Antigravity gemini-4-carbon-high; consensus fixes in `AMENDMENTS.md`): added signed bias, means, MAE and ICC(A,1); corrected "fresh" wording and the ratings-per-file count; added mixed-harness provenance; Qwen3-8B verbalized scored at 175/175 after the shared parse-tolerance fix (Exp 77 Amendment 2). Reviews in `qa/`.
- Reproduce: from `scripts/`, `python3 exp75.py ../results` (needs the TTJ checkout via `TTJ_ROOT`; forecasts from `experiments/77_*/forecasts/`).
