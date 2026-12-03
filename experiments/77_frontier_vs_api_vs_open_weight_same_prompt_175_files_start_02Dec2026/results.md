# 12-02-2026 — Experiment 77: frontier vs API vs open-weight judges, same H4 prompt, same 175 files

**Bottom line (RPS primary):** on the 25 development tasks (`native_main`), all four frontier CLI judges beat the leave-one-task-out constant (CONST). No API or open-weight judge does. On the 25 task-disjoint `old` tasks, no judge beats CONST with an interval excluding zero. Frontier judges beat the best open-weight extra on both sets. Format results are **mixed**:
- verbalized beats native for gpt-5.4, but the two arms also differ in reasoning effort;
- the two formats tie for gpt-4.1;
- native beats verbalized for Qwen3-8B.

All statements are about the ratings we have: 316 VB-team ratings on 100 files, and 195 expert ratings on 75 files, with 2 to 5 ratings per file.

Prompt and files:
- Prompt: TTJ Exp 28 H4 zero-demo. The requests file has sha256 `542bd9c42f45b3251d9a78e7732d55d33c4eec08c0221f87e9f620fa0b69ae77`; it was rebuilt from the artifacts and matches byte for byte.
- Files: 100 `native_main` files (25 tasks) and 75 `old` files (25 other tasks).
- Coverage: 175/175 valid probability vectors for every scored arm.

RPS vs CONST (native_main CONST 0.0740; old CONST 0.1825):

| arm (model, harness) | native RPS, dRPS [95% CI] | old RPS, dRPS [95% CI] |
|---|---|---|
| gemini-4-argon-high, Antigravity CLI (frozen TTJ Exp 28) | 0.0379, -0.0362 [-0.0618, -0.0142] | 0.1329, -0.0496 [-0.1050, +0.0075] |
| gpt-6-astra high, Codex CLI (frozen 11-26) | 0.0381, -0.0359 [-0.0573, -0.0180] | 0.1848, +0.0023 [-0.0650, +0.0668] |
| gpt-6-astra high, Codex CLI (rerun 12-02, same harness) | 0.0386, -0.0354 [-0.0566, -0.0174] | 0.1785, -0.0040 [-0.0735, +0.0635] |
| claude-opus-5-5-high, Antigravity CLI (165/175) + Claude CLI (10/175), frozen | 0.0417, -0.0323 [-0.0586, -0.0086] | 0.1307, -0.0517 [-0.1052, +0.0026] |
| gpt-5.4 reasoning medium, verbalized, OpenAI API | 0.0588, -0.0153 [-0.0438, +0.0109] | 0.1525, -0.0299 [-0.0845, +0.0255] |
| gpt-4.1 T=0, verbalized, OpenAI API | 0.0731, -0.0009 [-0.0128, +0.0107] | 0.3318, +0.1494 [+0.0574, +0.2366] |
| gpt-4.1 T=0, native digit logprobs top-20, OpenAI API | 0.0782, +0.0041 [-0.0091, +0.0181] | 0.3296, +0.1471 [+0.0746, +0.2151] |
| gpt-5.4 reasoning none, native digit logprobs top-5, OpenAI API | 0.1272, +0.0532 [+0.0147, +0.0935] | 0.1619, -0.0206 [-0.0699, +0.0295] |
| EXTRA: gpt-oss-20b verbalized, vLLM on SNAP mercury2 | 0.1468, +0.0727 [+0.0149, +0.1406] | 0.1818, -0.0007 [-0.0696, +0.0705] |
| EXTRA: Qwen3-8B thinking off, native logprobs, vLLM mercury2 | 0.1952, +0.1211 [+0.0814, +0.1607] | 0.2399, +0.0575 [+0.0169, +0.0989] |
| EXTRA: Qwen3-8B thinking off, verbalized, vLLM mercury2 | 0.2701, +0.1960 [+0.1401, +0.2605] | 0.4250, +0.2425 [+0.1845, +0.2957] |

Preregistered hypotheses:
- **H77a FALSIFIED.** Every frontier arm beats CONST on `native_main`, but none does on `old`; all four have hi >= 0 there.
- **H77b FALSIFIED on `native_main`, INCONCLUSIVE on `old`.** The best frontier arm minus API gpt-5.4 verbalized is -0.0209 [-0.0298, -0.0119] on `native_main`, so the frontier arm is better by more than 0.01 and the CI excludes 0. The frontier arm was selected on `native_main`, but all four frontier arms beat gpt-5.4 there, so the selection effect is small. On `old`, which was not used for selection, the difference is -0.0197 [-0.0577, +0.0101].
- **H77c SUPPORTED.**
  - Best frontier minus best open-weight extra (gpt-oss-20b): -0.1089 [-0.1648, -0.0624] on `native_main` and -0.0489 [-0.0976, -0.0042] on `old`.
  - Both Qwen3-8B arms are worse than CONST itself on both sets.
- **H77d MIXED.** The falsifier fires for one model.
  - gpt-5.4: verbalized minus native is -0.0685 [-0.0930, -0.0458] on `native_main` and -0.0094 [-0.0377, +0.0239] on `old`. This is confounded: the verbalized arm ran with reasoning effort medium and the native arm with reasoning none and top-5 logprobs. It compares two settings combinations, not format alone.
  - gpt-4.1 (matched T=0, no reasoning): the formats tie on RPS, -0.0050 [-0.0105, +0.0008] native and +0.0023 [-0.0569, +0.0557] old.
  - Qwen3-8B (matched): verbalized minus native is +0.0749 [+0.0327, +0.1232] on `native_main` and +0.1851 [+0.1097, +0.2585] on `old`. Native beats verbalized, which fires the H77d falsifier.
  - On CE, native is far worse for both API models (gpt-5.4 -12.7 nats [-15.3, -10.0]; gpt-4.1 -5.6 [-8.2, -3.2], verbalized minus native). The first digit token puts near-1 mass on one class, and the CE floor punishes that.
- **Test-retest** of the primary judge (same harness, 11-26 vs 12-02):
  - Paired dRPS -0.0005 [-0.0012, +0.0002] on `native_main` and +0.0063 [-0.0023, +0.0201] on `old`; mean TVD between the runs' forecasts 0.054.
  - Diagnostic: expected-score Pearson 0.976.

**Comparison with ub9sc's E84** (open vs frontier vs API, same items, different prompt and code):
- E84 finds native format better than verbalized for Qwen3-32B (-0.10912) and does not establish frontier non-inferiority for Qwen3-32B native (+0.00728 [-0.01424, +0.03539]).
- Our Qwen3-8B result agrees on format direction (native beats verbalized).
- Our open-weight extras are far behind the frontier arms under the H4 prompt, a larger gap than E84 reports for its 32B model. Model size and prompt differ, so the two are complementary rather than contradictory.

Spend:
- OpenAI API: $16.00 total, the sum of the four ledgers (6.746 + 2.845 + 3.433 + 2.976), 700 calls on the Koyejo-lab key, under the $25/lane and $60 caps.
- Codex CLI and Grok CLI ran on included plans. vLLM ran on idle SNAP mercury2 A4000 GPUs (tensor parallel 4).

## Full tables (rendered from the JSON)

### Coverage (gate: 175/175 = 100 native + 75 old, valid probability vectors)
| arm | model | harness | group | native | old | invalid rows | max abs(sum-1) | complete |
|---|---|---|---|---|---|---|---|---|
| h4_codex_astra | gpt-6-astra (reasoning high), verbalized | Codex CLI (Vals ChatGPT plan), TTJ Exp 28 | frontier | 100/100 | 75/75 | 0 | 2.220446049250313e-16 | True |
| h4_agy_argon | gemini-4-argon-high, verbalized | Antigravity CLI, TTJ Exp 28 | frontier | 100/100 | 75/75 | 0 | 2.220446049250313e-16 | True |
| h4_agy_opus | claude-opus-5-5-high, verbalized | mixed harness: 165/175 Antigravity CLI + 10/175 (item091-item100) Claude CLI `claude -p --model claude-opus-5-5 --effort high`, TTJ Exp 28 | frontier | 100/100 | 75/75 | 0 | 1.1102230246251565e-16 | True |
| h4_codex_astra_rerun_1202 | gpt-6-astra (reasoning high), verbalized, same-harness rerun 12-02-2026 | Codex CLI (Vals ChatGPT plan), TTJ Exp 28 run_h4_frontier.py unchanged | frontier | 100/100 | 75/75 | 0 | 0.0 | True |
| grok_47 | grok-4.7 (effort high) | Grok CLI, no tools, included plan | frontier | 0/100 | 19/75 | 0 | 0.0 | False |
| api_verbal_gpt_5_4 | gpt-5.4 (reasoning medium), verbalized | OpenAI chat completions API (Koyejo-lab key) | api | 100/100 | 75/75 | 0 | 1.1102230246251565e-16 | True |
| api_verbal_gpt_4_1 | gpt-4.1 (T=0), verbalized | OpenAI chat completions API (Koyejo-lab key) | api | 100/100 | 75/75 | 0 | 0.0 | True |
| api_native_gpt_5_4 | gpt-5.4 (reasoning none), native digit logprobs top-5 | OpenAI chat completions API (Koyejo-lab key) | api_native | 100/100 | 75/75 | 0 | 1.1102230246251565e-16 | True |
| api_native_gpt_4_1 | gpt-4.1 (T=0), native digit logprobs top-20 | OpenAI chat completions API (Koyejo-lab key) | api_native | 100/100 | 75/75 | 0 | 2.220446049250313e-16 | True |
| ow_verbal_qwen3_8b | Qwen/Qwen3-8B (thinking off), verbalized | vLLM 0.30 on SNAP mercury2, greedy | open_weight_extra | 100/100 | 75/75 | 0 | 2.220446049250313e-16 | True |
| ow_native_qwen3_8b | Qwen/Qwen3-8B (thinking off), native digit logprobs | vLLM 0.30 on SNAP mercury2, greedy | open_weight_extra | 100/100 | 75/75 | 0 | 2.220446049250313e-16 | True |
| ow_verbal_gpt_oss_20b | openai/gpt-oss-20b, verbalized | vLLM 0.30 on SNAP mercury2, greedy | open_weight_extra | 100/100 | 75/75 | 0 | 2.220446049250313e-16 | True |

### native_main, vs CONST_LOTO (25 tasks)
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_agy_argon (frontier) | 0.0379 | 0.0740 | 0.512 | -0.0362 [-0.0618, -0.0142] | -0.324 [-0.523, -0.145] | -0.129 [-0.194, -0.065] | 0.572 [0.301, 0.773] | 0.904 [0.757, 0.958] | 4.48 / 4.55 / -0.07 / 0.26 / 0.89 |
| h4_codex_astra (frontier) | 0.0381 | 0.0740 | 0.515 | -0.0359 [-0.0573, -0.0180] | -0.290 [-0.460, -0.149] | -0.156 [-0.211, -0.102] | 0.664 [0.371, 0.838] | 0.910 [0.831, 0.942] | 4.54 / 4.55 / -0.01 / 0.23 / 0.91 |
| h4_codex_astra_rerun_1202 (frontier) | 0.0386 | 0.0740 | 0.521 | -0.0354 [-0.0566, -0.0174] | -0.285 [-0.452, -0.148] | -0.149 [-0.204, -0.097] | 0.623 [0.343, 0.804] | 0.905 [0.820, 0.940] | 4.53 / 4.55 / -0.02 / 0.24 / 0.90 |
| h4_agy_opus (frontier) | 0.0417 | 0.0740 | 0.564 | -0.0323 [-0.0586, -0.0086] | -0.258 [-0.467, -0.076] | -0.066 [-0.130, -0.006] | 0.536 [0.275, 0.739] | 0.919 [0.786, 0.960] | 4.32 / 4.55 / -0.23 / 0.35 / 0.85 |
| api_verbal_gpt_5_4 (api) | 0.0588 | 0.0740 | 0.794 | -0.0153 [-0.0438, 0.0109] | -0.097 [-0.321, 0.120] | -0.011 [-0.085, 0.062] | 0.645 [0.424, 0.803] | 0.851 [0.715, 0.916] | 4.09 / 4.55 / -0.46 / 0.52 / 0.71 |
| api_verbal_gpt_4_1 (api) | 0.0731 | 0.0740 | 0.988 | -0.0009 [-0.0128, 0.0107] | 0.573 [0.012, 1.241] | -0.075 [-0.118, -0.030] | 0.200 [-0.036, 0.409] | 0.498 [-0.148, 0.770] | 4.86 / 4.55 / +0.31 / 0.42 / 0.28 |
| api_native_gpt_4_1 (api_native) | 0.0782 | 0.0740 | 1.055 | 0.0041 [-0.0091, 0.0181] | 6.134 [3.428, 9.061] | -0.092 [-0.162, -0.020] | 0.309 [0.004, 0.553] | 0.637 [0.242, 0.816] | 4.94 / 4.55 / +0.39 / 0.39 / 0.38 |
| api_native_gpt_5_4 (api_native) | 0.1272 | 0.0740 | 1.718 | 0.0532 [0.0147, 0.0935] | 12.642 [10.025, 15.255] | 0.234 [0.131, 0.347] | 0.330 [0.079, 0.545] | 0.583 [0.224, 0.776] | 4.10 / 4.55 / -0.45 / 0.65 / 0.49 |
| ow_verbal_gpt_oss_20b (open_weight_extra) | 0.1468 | 0.0740 | 1.982 | 0.0727 [0.0149, 0.1406] | 1.486 [0.561, 2.623] | 0.106 [-0.004, 0.222] | 0.290 [0.046, 0.521] | 0.430 [0.150, 0.667] | 3.73 / 4.55 / -0.82 / 0.94 / 0.30 |
| ow_native_qwen3_8b (open_weight_extra) | 0.1952 | 0.0740 | 2.636 | 0.1211 [0.0814, 0.1607] | 2.840 [2.181, 3.467] | 0.441 [0.314, 0.555] | 0.073 [-0.205, 0.340] | 0.190 [-0.088, 0.383] | 3.64 / 4.55 / -0.91 / 1.12 / 0.06 |
| ow_verbal_qwen3_8b (open_weight_extra) | 0.2701 | 0.0740 | 3.647 | 0.1960 [0.1401, 0.2605] | 4.743 [2.762, 6.995] | 0.384 [0.295, 0.463] | -0.192 [-0.442, 0.109] | -0.258 [-0.527, 0.062] | 3.38 / 4.55 / -1.17 / 1.62 / -0.14 |

### native_main sealed 69C test (10 tasks)
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_agy_argon (frontier) | 0.0220 | 0.0558 | 0.394 | -0.0338 [-0.0548, -0.0204] | -0.352 [-0.516, -0.239] | -0.182 [-0.234, -0.131] | 0.439 [0.000, 0.756] | 0.926 [-0.020, 0.980] | 4.68 / 4.77 / -0.08 / 0.22 / 0.88 |
| h4_codex_astra_rerun_1202 (frontier) | 0.0240 | 0.0558 | 0.430 | -0.0318 [-0.0519, -0.0165] | -0.343 [-0.485, -0.206] | -0.215 [-0.279, -0.142] | 0.511 [-0.008, 0.728] | 0.894 [-0.078, 0.981] | 4.77 / 4.77 / -0.00 / 0.19 / 0.85 |
| h4_codex_astra (frontier) | 0.0241 | 0.0558 | 0.431 | -0.0318 [-0.0506, -0.0169] | -0.334 [-0.440, -0.219] | -0.220 [-0.285, -0.144] | 0.540 [-0.127, 0.779] | 0.898 [-0.073, 0.985] | 4.77 / 4.77 / +0.01 / 0.18 / 0.85 |
| h4_agy_opus (frontier) | 0.0339 | 0.0558 | 0.608 | -0.0219 [-0.0500, -0.0057] | -0.195 [-0.446, -0.039] | -0.060 [-0.090, -0.031] | 0.259 [-0.128, 0.517] | 0.893 [-0.089, 0.971] | 4.43 / 4.77 / -0.33 / 0.42 / 0.75 |
| api_native_gpt_4_1 (api_native) | 0.0416 | 0.0558 | 0.746 | -0.0142 [-0.0318, 0.0152] | 3.295 [-0.138, 7.901] | -0.239 [-0.352, -0.086] | -0.105 [-0.342, 0.229] | 0.890 [-0.130, 0.987] | 4.98 / 4.77 / +0.21 / 0.21 / 0.35 |
| api_verbal_gpt_4_1 (api) | 0.0428 | 0.0558 | 0.766 | -0.0130 [-0.0305, 0.0121] | 0.368 [-0.355, 1.569] | -0.185 [-0.267, -0.078] | -0.083 [-0.491, 0.230] | 0.084 [-0.508, 0.230] | 4.90 / 4.77 / +0.13 / 0.29 / 0.00 |
| api_verbal_gpt_5_4 (api) | 0.0515 | 0.0558 | 0.922 | -0.0044 [-0.0342, 0.0184] | -0.042 [-0.315, 0.183] | -0.015 [-0.075, 0.046] | 0.503 [0.098, 0.692] | 0.729 [-0.032, 0.921] | 4.30 / 4.77 / -0.47 / 0.55 / 0.56 |
| api_native_gpt_5_4 (api_native) | 0.1476 | 0.0558 | 2.643 | 0.0917 [0.0397, 0.1435] | 12.192 [8.849, 15.683] | 0.271 [0.130, 0.383] | 0.274 [-0.251, 0.560] | 0.421 [-0.263, 0.774] | 4.03 / 4.77 / -0.73 / 0.82 / 0.27 |
| ow_verbal_gpt_oss_20b (open_weight_extra) | 0.1826 | 0.0558 | 3.271 | 0.1268 [0.0192, 0.2594] | 1.954 [0.065, 4.105] | 0.101 [-0.059, 0.270] | 0.157 [-0.265, 0.504] | 0.183 [-0.103, 0.564] | 3.70 / 4.77 / -1.07 / 1.17 / 0.10 |
| ow_native_qwen3_8b (open_weight_extra) | 0.2164 | 0.0558 | 3.876 | 0.1605 [0.1103, 0.2015] | 3.538 [2.568, 4.518] | 0.494 [0.327, 0.602] | -0.080 [-0.572, 0.510] | 0.131 [-0.501, 0.444] | 3.62 / 4.77 / -1.14 / 1.27 / 0.03 |
| ow_verbal_qwen3_8b (open_weight_extra) | 0.3032 | 0.0558 | 5.432 | 0.2474 [0.1666, 0.3494] | 3.678 [2.207, 5.344] | 0.376 [0.264, 0.487] | -0.192 [-0.388, 0.097] | -0.289 [-0.473, 0.064] | 3.20 / 4.77 / -1.57 / 1.83 / -0.11 |

### FRESH old set, vs CONST_LOTO_old (25 tasks)
| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |
|---|---|---|---|---|---|---|---|---|---|
| h4_agy_opus (frontier) | 0.1307 | 0.1825 | 0.716 | -0.0517 [-0.1052, 0.0026] | -0.329 [-0.670, 0.014] | -0.179 [-0.279, -0.076] | 0.654 [0.373, 0.826] | 0.726 [0.538, 0.842] | 2.93 / 2.63 / +0.30 / 0.84 / 0.71 |
| h4_agy_argon (frontier) | 0.1329 | 0.1825 | 0.728 | -0.0496 [-0.1050, 0.0075] | -0.222 [-0.634, 0.205] | -0.193 [-0.302, -0.083] | 0.752 [0.528, 0.896] | 0.751 [0.540, 0.876] | 3.02 / 2.63 / +0.40 / 0.79 / 0.73 |
| api_verbal_gpt_5_4 (api) | 0.1525 | 0.1825 | 0.836 | -0.0299 [-0.0845, 0.0255] | 0.171 [-0.425, 0.886] | -0.158 [-0.260, -0.053] | 0.634 [0.342, 0.814] | 0.683 [0.473, 0.827] | 3.20 / 2.63 / +0.58 / 0.89 / 0.63 |
| api_native_gpt_5_4 (api_native) | 0.1619 | 0.1825 | 0.887 | -0.0206 [-0.0699, 0.0295] | 10.856 [8.430, 13.312] | -0.089 [-0.210, 0.029] | 0.713 [0.472, 0.886] | 0.753 [0.538, 0.898] | 3.12 / 2.63 / +0.49 / 0.83 / 0.69 |
| h4_codex_astra_rerun_1202 (frontier) | 0.1785 | 0.1825 | 0.978 | -0.0040 [-0.0735, 0.0635] | 0.565 [-0.038, 1.174] | -0.105 [-0.234, 0.015] | 0.666 [0.371, 0.870] | 0.677 [0.371, 0.867] | 3.02 / 2.63 / +0.39 / 0.93 / 0.65 |
| ow_verbal_gpt_oss_20b (open_weight_extra) | 0.1818 | 0.1825 | 0.996 | -0.0007 [-0.0696, 0.0705] | 2.202 [0.382, 4.365] | -0.098 [-0.200, 0.008] | 0.555 [0.287, 0.736] | 0.616 [0.404, 0.772] | 2.81 / 2.63 / +0.18 / 1.01 / 0.61 |
| h4_codex_astra (frontier) | 0.1848 | 0.1825 | 1.013 | 0.0023 [-0.0650, 0.0668] | 0.505 [-0.078, 1.075] | -0.099 [-0.223, 0.020] | 0.625 [0.323, 0.840] | 0.637 [0.328, 0.841] | 2.95 / 2.63 / +0.32 / 0.97 / 0.62 |
| ow_native_qwen3_8b (open_weight_extra) | 0.2399 | 0.1825 | 1.315 | 0.0575 [0.0169, 0.0989] | 2.858 [1.763, 3.998] | 0.057 [-0.024, 0.136] | 0.137 [-0.144, 0.372] | 0.139 [-0.159, 0.393] | 3.28 / 2.63 / +0.65 / 1.31 / 0.03 |
| api_native_gpt_4_1 (api_native) | 0.3296 | 0.1825 | 1.806 | 0.1471 [0.0746, 0.2151] | 15.713 [12.310, 18.694] | 0.130 [-0.001, 0.239] | 0.285 [-0.023, 0.575] | 0.167 [-0.152, 0.534] | 3.77 / 2.63 / +1.15 / 1.68 / 0.12 |
| api_verbal_gpt_4_1 (api) | 0.3318 | 0.1825 | 1.819 | 0.1494 [0.0574, 0.2366] | 11.521 [7.840, 15.305] | 0.125 [-0.009, 0.246] | 0.649 [0.412, 0.803] | 0.584 [0.387, 0.715] | 4.33 / 2.63 / +1.70 / 1.78 / 0.26 |
| ow_verbal_qwen3_8b (open_weight_extra) | 0.4250 | 0.1825 | 2.329 | 0.2425 [0.1845, 0.2957] | 12.762 [9.363, 16.090] | 0.179 [0.105, 0.249] | -0.172 [-0.391, 0.078] | -0.214 [-0.430, 0.037] | 2.55 / 2.63 / -0.07 / 2.27 / -0.21 |

### Paired comparisons (A minus B, task bootstrap; best per group selected on native LOTO RPS: {"frontier": "h4_agy_argon", "api": "api_verbal_gpt_5_4", "api_native": "api_native_gpt_4_1", "open_weight_extra": "ow_verbal_gpt_oss_20b"})
| pair | set | dRPS [CI] | dCE [CI] | dTVD [CI] |
|---|---|---|---|---|
| h4_agy_argon_minus_api_verbal_gpt_5_4 | native_main | -0.0209 [-0.0298, -0.0119] | -0.227 [-0.316, -0.141] | -0.118 [-0.163, -0.076] |
| h4_agy_argon_minus_api_verbal_gpt_5_4 | old_fresh | -0.0197 [-0.0577, 0.0101] | -0.392 [-1.181, 0.123] | -0.035 [-0.099, 0.015] |
| h4_agy_argon_minus_ow_verbal_gpt_oss_20b | native_main | -0.1089 [-0.1648, -0.0624] | -1.810 [-2.876, -0.894] | -0.235 [-0.327, -0.151] |
| h4_agy_argon_minus_ow_verbal_gpt_oss_20b | old_fresh | -0.0489 [-0.0976, -0.0042] | -2.424 [-4.512, -0.775] | -0.096 [-0.160, -0.026] |
| api_verbal_gpt_5_4_minus_ow_verbal_gpt_oss_20b | native_main | -0.0880 [-0.1380, -0.0482] | -1.583 [-2.631, -0.692] | -0.117 [-0.195, -0.044] |
| api_verbal_gpt_5_4_minus_ow_verbal_gpt_oss_20b | old_fresh | -0.0293 [-0.0725, 0.0194] | -2.032 [-4.173, -0.203] | -0.060 [-0.122, 0.006] |
| api_verbal_gpt_5_4_minus_api_native_gpt_4_1 | native_main | -0.0194 [-0.0542, 0.0118] | -6.231 [-9.318, -3.429] | 0.081 [-0.058, 0.201] |
| api_verbal_gpt_5_4_minus_api_native_gpt_4_1 | old_fresh | -0.1770 [-0.2353, -0.1225] | -15.542 [-18.700, -12.179] | -0.288 [-0.387, -0.189] |
| api_verbal_gpt_4_1_minus_api_native_gpt_4_1 | native_main | -0.0050 [-0.0105, 0.0008] | -5.561 [-8.216, -3.171] | 0.017 [-0.012, 0.044] |
| api_verbal_gpt_4_1_minus_api_native_gpt_4_1 | old_fresh | 0.0023 [-0.0569, 0.0557] | -4.192 [-6.638, -1.980] | -0.005 [-0.074, 0.065] |
| api_verbal_gpt_5_4_minus_api_native_gpt_5_4 | native_main | -0.0685 [-0.0930, -0.0458] | -12.739 [-15.326, -9.995] | -0.245 [-0.320, -0.162] |
| api_verbal_gpt_5_4_minus_api_native_gpt_5_4 | old_fresh | -0.0094 [-0.0377, 0.0239] | -10.686 [-13.145, -8.188] | -0.069 [-0.156, 0.010] |
| ow_verbal_qwen3_8b_minus_ow_native_qwen3_8b | native_main | 0.0749 [0.0327, 0.1232] | 1.903 [-0.296, 4.635] | -0.057 [-0.147, 0.036] |
| ow_verbal_qwen3_8b_minus_ow_native_qwen3_8b | old_fresh | 0.1851 [0.1097, 0.2585] | 9.903 [6.572, 13.366] | 0.122 [0.004, 0.237] |
| h4_codex_astra_minus_h4_codex_astra_rerun_1202 | native_main | -0.0005 [-0.0012, 0.0002] | -0.005 [-0.029, 0.020] | -0.007 [-0.014, 0.000] |
| h4_codex_astra_minus_h4_codex_astra_rerun_1202 | old_fresh | 0.0063 [-0.0023, 0.0201] | -0.060 [-0.272, 0.087] | 0.006 [-0.002, 0.017] |

### Test-retest, gpt-6-astra via Codex CLI (11-26 run vs 12-02 rerun, same prompt, 175 items)
mean TVD between the two runs' forecasts 0.054; paired dRPS/dCE/dTVD in the table above (`h4_codex_astra_minus_h4_codex_astra_rerun_1202`); expected-score Pearson 0.976, Spearman 0.970 (secondary).

## Caveats, incompletes and deviations
- **grok-4.7 (Grok CLI, frontier) INCOMPLETE, 19/175.** The CLI returned "free Grok Build usage limit" / xAI "resource-exhausted". It was retried once with 2 workers and blocked again. Not scored. PREREG Amendment 1 adds the same-harness gpt-6-astra rerun as the replacement frontier arm.
- **Amendment 2 (QA, Gemini; applied to every arm).** The shared TTJ acceptance rule |sum-1| <= 0.05 now has a 1e-9 float tolerance, as in `metrics.py`. This only changes one Qwen3-8B verbalized file (`native-heavy-11-11-2026__item048`, which summed to 0.95 on all three attempts), so the arm is scored at 175/175.
- gpt-oss-20b native format was not run: its first generated token is a reasoning-channel token, not the answer digit.
- gpt-5.4 accepts at most top_logprobs 5; the other native arms used 20. Digit mass outside the top-k is lost and renormalized.
- Retries:
  - 7 gpt-oss-20b prompts exceeded 32k tokens and were rerun with max-len 65,536.
  - 12 gpt-oss-20b and 2 Qwen3-8B unparsable outputs were retried, greedy with a larger budget first, then T=0.6 with seeds 1 and 2.
  - The last valid row per id is scored, so a few open-weight forecasts come from sampled retries rather than greedy decoding.
- Seeds differ from the PREREG text: 7700-7712 instead of 77. B = 2000 as preregistered.
- `old` uses a different rater pool: 11.3% of its ratings are 5, against 73.1% on `native_main`. Task shift and rater shift are confounded there.
- QA: Codex CLI (gpt-6-astra xhigh) and Antigravity (gemini-4-carbon-high), read-only; reviews in `qa/`. Consensus fixes applied: H77d relabelled mixed, with the confound and the scope of the comparison stated; H77b reported on both sets; harness provenance; float tolerance; the test-retest paragraph now leads with proper scores.
- Reproduce:
  - `scripts/build_requests_h4_all175.py` rebuilds the requests; it needs TTJ Exp 28 `artifacts_all175.jsonl`, which is not committed because it holds full source texts.
  - `scripts/run77.py --lane ...` produces forecasts. The API key is read from a file into memory and never written.
  - `python3 scripts/exp77_eval.py results/` scores them.

Number check: `scripts/check_numbers.py` passes except for five numbers quoted from outside this folder's JSON: the E84 values (from `experiments/84_*/results.md`) and the $16.00 ledger sum (from `forecasts/*_spend.json`).
