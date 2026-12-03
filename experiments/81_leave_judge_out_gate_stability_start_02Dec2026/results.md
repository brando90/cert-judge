# 12-02-2026 — Experiment 81: leave-one-judge-out and leave-two-out gate stability

Date: 12-02-2026, America/Los_Angeles. Lane: vals-codex. Authoring harness: Codex CLI, GPT-6 Astra (launcher identity; session effort not exposed). Analysis harness: deterministic CPU Python code, no model call; skampere1, brando9. Historical VeriBench VBV1 cached panels; no DT (differential testing), no Lean replay. Cost $0.00; 0 inference calls, 0 input tokens, 0 output tokens.

**Historical robustness verdict: REFUTED.** F1 fires: 4/13 single-model removals fall below the pre-set 0.45 gate. **New 251/316-rating gate verdict: INCONCLUSIVE (NOT_COMPUTABLE).** The required E58 model–prompt forecasts on those 100 files are absent from the available inputs. This does not establish that the cert judge is correct. It establishes that the historical gate depends on model composition, and the new panel cannot validate that gate with these caches.

## Proper scores first: auxiliary forecasts, not the gate

The historical gate is a correlation across judge configurations and defines no aggregate probability forecast. The following equally weighted ensemble is an explicit E81 auxiliary analysis: average smoothed repeat histograms across prompts within a model, then across models. Ranked probability score (RPS), cross-entropy (CE), and total variation distance (TVD) are lower-is-better; TVD is a distributional discrepancy, not a strictly proper individual-rating score. Every bracket below is a 95% task-cluster bootstrap interval (10,000 draws, seed 81), unless explicitly labeled configuration or subset distribution. Equal weight files within each task, then tasks. p-val=n/a for interval comparisons.

Historical forecasts share 67/75 files across 25/25 tasks; support by original split: {'train': 27, 'val': 13, 'test': 27}. All removal versions keep that support fixed. Authentic three-expert label means reproduce the historical criterion with maximum difference 0. CONST uses all original training-task ratings with alpha=0.5 smoothing; the fixed strong simple comparator is the H2 prompt ensemble. Fixed support may exclude difficult missing-output files.

| Panel / forecast | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman [95% CI], secondary | Pearson [95% CI], secondary |
|---|---|---|---|---|---|
| historical test: CONST | 0.1829 [0.1406, 0.2267] | 1.8067 [1.6940, 1.9274] | 0.6622 [0.6023, 0.7130] | undefined [undefined, undefined] | undefined [undefined, undefined] |
| historical test: H2_mean | 0.1672 [0.1299, 0.2086] | 1.6901 [1.5026, 1.8688] | 0.6116 [0.5435, 0.6807] | 0.5993 [0.1237, 0.9012] | 0.6429 [0.1790, 0.8881] |
| historical test: ensemble | 0.1616 [0.1328, 0.1897] | 1.6836 [1.5637, 1.7926] | 0.6331 [0.5922, 0.6769] | 0.5142 [-0.0446, 0.9071] | 0.5499 [-0.0313, 0.8978] |
| historical val_test: CONST | 0.1777 [0.1424, 0.2148] | 1.7998 [1.7017, 1.9037] | 0.6714 [0.6204, 0.7219] | undefined [undefined, undefined] | undefined [undefined, undefined] |
| historical val_test: H2_mean | 0.1599 [0.1306, 0.1921] | 1.6680 [1.4477, 1.8635] | 0.6189 [0.5575, 0.6799] | 0.6349 [0.1907, 0.8918] | 0.7056 [0.3228, 0.8901] |
| historical val_test: ensemble | 0.1582 [0.1369, 0.1791] | 1.6769 [1.5390, 1.7986] | 0.6465 [0.6118, 0.6826] | 0.5233 [0.0482, 0.8274] | 0.5777 [0.1521, 0.8222] |

Historical test is the primary proper-score scope; validation+test is descriptive, matching the gate criterion scope. The expert ratings and task identities are historical, distinct from native_main.

### Native_main auxiliary seven-forecast ensemble

This panel averages the five E69B native forecasts and two E71 reasoning-first forecasts. It is NOT the historical 13-model gate. CONST and the fixed GPT-4.1 CE map use the exact E69C ten training tasks; the ten test tasks are evaluated without selection, and five validation tasks remain separate. The map is refit separately for each rating snapshot, as pre-registered. Full pooled descriptive results and deletion tables are in the JSON artifacts.

| Panel / forecast | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman [95% CI], secondary | Pearson [95% CI], secondary |
|---|---|---|---|---|---|
| N251 sealed test: CONST | 0.0520 [0.0283, 0.0858] | 0.6904 [0.4323, 1.0337] | 0.3686 [0.3401, 0.4129] | undefined [undefined, undefined] | undefined [undefined, undefined] |
| N251 sealed test: ref_gpt41_cemap | 0.0495 [0.0245, 0.0852] | 0.7018 [0.4012, 1.1096] | 0.3509 [0.3125, 0.3993] | 0.1767 [-0.2187, 0.4115] | 0.1822 [-0.1418, 0.3450] |
| N251 sealed test: ensemble7 | 0.1763 [0.1401, 0.2169] | 1.6116 [1.3691, 1.8474] | 0.6993 [0.6282, 0.7652] | -0.2813 [-0.5379, 0.0625] | -0.1038 [-0.3722, 0.1302] |
| N_live sealed test: CONST | 0.0558 [0.0340, 0.0878] | 0.7341 [0.4769, 1.0751] | 0.3846 [0.3542, 0.4259] | undefined [undefined, undefined] | undefined [undefined, undefined] |
| N_live sealed test: ref_gpt41_cemap | 0.0529 [0.0291, 0.0875] | 0.7356 [0.4305, 1.1579] | 0.3621 [0.3105, 0.4120] | 0.2496 [-0.0879, 0.4471] | 0.1936 [-0.0751, 0.3553] |
| N_live sealed test: ensemble7 | 0.1766 [0.1399, 0.2173] | 1.6245 [1.3746, 1.8763] | 0.6951 [0.6173, 0.7672] | -0.3589 [-0.5570, -0.0618] | -0.1188 [-0.3923, 0.1028] |

### Paired ensemble-minus-baseline differences

| Panel | Baseline | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |
|---|---|---|---|---|
| historical test | CONST | -0.0213 [-0.0503, 0.0044] | -0.1231 [-0.3109, 0.0470] | -0.0291 [-0.0894, 0.0261] |
| historical test | H2_mean | -0.0056 [-0.0278, 0.0158] | -0.0066 [-0.1189, 0.0896] | 0.0215 [-0.0182, 0.0592] |
| N251 test | CONST | 0.1243 [0.0665, 0.1792] | 0.9212 [0.5470, 1.2635] | 0.3307 [0.2214, 0.4206] |
| N251 test | ref_gpt41_cemap | 0.1269 [0.0676, 0.1845] | 0.9098 [0.4770, 1.2929] | 0.3484 [0.2328, 0.4498] |
| N_live test | CONST | 0.1208 [0.0650, 0.1748] | 0.8904 [0.5036, 1.2503] | 0.3106 [0.2049, 0.4003] |
| N_live test | ref_gpt41_cemap | 0.1237 [0.0662, 0.1815] | 0.8889 [0.4432, 1.2971] | 0.3331 [0.2148, 0.4472] |

A negative difference favors the ensemble. Full method and removal differences against both baselines are retained in `results/historical_proper.json`, `results/native_proper.json`, and pair JSONs.

## G0: original gate reproduction

G0 **PASS**: Spearman 0.459906 over 114 configurations / 13 models. Configuration-bootstrap interval [0.291617, 0.602842] reproduces 0.460 [0.292, 0.603] within registered tolerances. Maximum reconstructed criterion difference: 0; identical finite masks: True. Original one-sided configuration-permutation p-val=0.00009999; original gate pass=True (rho >= 0.45 and p < 0.05). This p-value treats configurations as permutation units; it is not a task-clustered significance test.

New paired task-bootstrap interval for the full historical meta-correlation: 0.4599 [0.2626, 0.5737]; 10000/10,000 finite draws. This resamples 15 criterion tasks while holding the proxy values and originally eligible configuration set fixed. It differs from the original interval's resampling unit. E58 uses 45 validation+test files; ten training tasks cannot change this gate. E06–10 and the active paper's historical certification definitions do not define the reported 13-model gate: E58's `analyze58.py` and E39 `analysis_lib.py` do.

## Literal preregistered rule

H1: the gate is robust: at least 12 of 13 leave-one-judge-out versions keep the point estimate at or above the 0.45 bar AND no leave-one-out CI lower bound is below 0.25 AND the aggregate still beats CONST on RPS with CI below 0.

F1 (the gate is NOT robust): two or more leave-one-out versions fall below the bar, or any single judge's removal moves the dRPS CI to include 0 when the full-gate CI excluded it.

Observed: 9/13 removals retain rho >= 0.45; minimum lower task-CI endpoint 0.1645; historical auxiliary ensemble test dRPS versus CONST -0.0213 [-0.0503, 0.0044]; qualifying CI crossings: []. Verdict under the literal rule: **REFUTED**. The first F1 clause alone suffices. An auxiliary ensemble does not turn the proxy association into a distributional correctness claim.

## Influence: all 13 single-model removals

Proper scores use the historical auxiliary test ensemble; the gate column uses proxy–criterion meta-correlation on validation+test. These are deliberately different estimands. Removing one model removes all nine of its prompt configurations. Negative gate change identifies a model supporting the full-panel association.

| Removed model | RPS | CE | TVD | dRPS vs CONST | dRPS vs H2 | Gate Spearman [task CI] | Gate Pearson | Gate change | Point >=0.45 |
|---|---|---|---|---|---|---|---|---|---|
| FULL | 0.1616 [0.1328, 0.1897] | 1.6836 [1.5637, 1.7926] | 0.6331 [0.5922, 0.6769] | -0.0213 [-0.0503, 0.0044] | -0.0056 [-0.0278, 0.0158] | 0.4599 [0.2626, 0.5737] | 0.4168 | 0.0000 | True |
| gemma3_12b | 0.1596 [0.1317, 0.1868] | 1.6755 [1.5603, 1.7804] | 0.6302 [0.5906, 0.6729] | -0.0232 [-0.0526, 0.0029] | -0.0076 [-0.0316, 0.0154] | 0.4601 [0.2971, 0.5397] | 0.4189 | 0.0002 | True |
| gemma3_27b | 0.1597 [0.1318, 0.1866] | 1.6767 [1.5556, 1.7859] | 0.6301 [0.5886, 0.6744] | -0.0232 [-0.0521, 0.0023] | -0.0075 [-0.0302, 0.0138] | 0.4168 [0.2042, 0.5632] | 0.3600 | -0.0431 | False |
| gemma3_4b | 0.1591 [0.1305, 0.1875] | 1.6758 [1.5575, 1.7824] | 0.6296 [0.5888, 0.6725] | -0.0238 [-0.0548, 0.0037] | -0.0081 [-0.0329, 0.0162] | 0.4744 [0.2853, 0.5900] | 0.4200 | 0.0145 | True |
| gpt_oss_20b | 0.1633 [0.1337, 0.1927] | 1.6912 [1.5632, 1.8083] | 0.6345 [0.5917, 0.6807] | -0.0195 [-0.0479, 0.0057] | -0.0038 [-0.0229, 0.0141] | 0.4723 [0.2641, 0.5702] | 0.4372 | 0.0124 | True |
| llama31_8b | 0.1602 [0.1313, 0.1887] | 1.6768 [1.5584, 1.7850] | 0.6313 [0.5915, 0.6736] | -0.0227 [-0.0529, 0.0039] | -0.0070 [-0.0312, 0.0170] | 0.4638 [0.2779, 0.5764] | 0.4085 | 0.0039 | True |
| llama33_70b_awq | 0.1596 [0.1304, 0.1885] | 1.6709 [1.5528, 1.7810] | 0.6293 [0.5890, 0.6727] | -0.0232 [-0.0527, 0.0024] | -0.0075 [-0.0304, 0.0151] | 0.4635 [0.2690, 0.5778] | 0.4062 | 0.0036 | True |
| olmo3_32b | 0.1631 [0.1338, 0.1920] | 1.6946 [1.5665, 1.8089] | 0.6359 [0.5928, 0.6816] | -0.0197 [-0.0474, 0.0046] | -0.0040 [-0.0234, 0.0149] | 0.4779 [0.2768, 0.5936] | 0.4332 | 0.0180 | True |
| olmo3_7b | 0.1620 [0.1327, 0.1907] | 1.6828 [1.5643, 1.7904] | 0.6330 [0.5908, 0.6772] | -0.0209 [-0.0503, 0.0049] | -0.0052 [-0.0275, 0.0169] | 0.5600 [0.3430, 0.6601] | 0.5193 | 0.1001 | True |
| qwen36_27b | 0.1651 [0.1348, 0.1947] | 1.6947 [1.5749, 1.8051] | 0.6383 [0.5986, 0.6816] | -0.0177 [-0.0453, 0.0069] | -0.0021 [-0.0234, 0.0189] | 0.3926 [0.1645, 0.5336] | 0.3650 | -0.0673 | False |
| qwen3_14b | 0.1627 [0.1340, 0.1904] | 1.6911 [1.5733, 1.7983] | 0.6353 [0.5941, 0.6791] | -0.0202 [-0.0488, 0.0053] | -0.0045 [-0.0276, 0.0176] | 0.4372 [0.2411, 0.5648] | 0.4105 | -0.0227 | False |
| qwen3_32b | 0.1629 [0.1339, 0.1912] | 1.6889 [1.5663, 1.7999] | 0.6357 [0.5937, 0.6806] | -0.0200 [-0.0495, 0.0064] | -0.0043 [-0.0275, 0.0179] | 0.4169 [0.2151, 0.5416] | 0.3850 | -0.0430 | False |
| qwen3_4b | 0.1617 [0.1334, 0.1893] | 1.6860 [1.5668, 1.7920] | 0.6337 [0.5924, 0.6777] | -0.0211 [-0.0498, 0.0040] | -0.0054 [-0.0276, 0.0162] | 0.4623 [0.2671, 0.5763] | 0.4130 | 0.0024 | True |
| qwen3_8b | 0.1626 [0.1335, 0.1910] | 1.6878 [1.5630, 1.8011] | 0.6341 [0.5920, 0.6794] | -0.0203 [-0.0490, 0.0055] | -0.0046 [-0.0257, 0.0148] | 0.4669 [0.2647, 0.5764] | 0.4317 | 0.0070 | True |

The gate-carrying removals are: gemma3_27b, qwen36_27b, qwen3_14b, qwen3_32b. Two-model removal falls below 0.45 in **36/78** pairs. Minimum: qwen36_27b, qwen3_32b, 0.3347 [0.0960, 0.4891]; maximum: gpt_oss_20b, olmo3_7b, 0.5855 [0.3536, 0.6654]. All 78 pairs with task intervals and proper-score comparisons are saved in `results/pair_influence.csv` and the machine-readable JSONs. These are sensitivity analyses, not 78 independent confirmatory tests.

## Task deletion and random subsets

Historical leave-one-task-out: 5/25 fall below the bar; 15/25 deletions affect the gate and ten training deletions are structurally unchanged. Range 0.4050 to 0.5066. See `results/historical_task_deletions.json`; native_main auxiliary 25-task deletions are in `results/native_task_deletions.json` and keep training fits fixed (not a refit experiment).

| Subset size | All subsets passing point bar | Pass fraction | Fixed-data range | Subset + task 95% distribution | Joint pass fraction |
|---|---|---|---|---|---|
| 4 | 391/715 | 0.5469 | [-0.2037, 0.7951] | [-0.0981, 0.7284] | 0.4610 |
| 7 | 897/1716 | 0.5227 | [0.1153, 0.6900] | [0.1004, 0.6649] | 0.4310 |
| 10 | 139/286 | 0.4860 | [0.2672, 0.6145] | [0.1877, 0.6238] | 0.3973 |

Subset distributions combine uniformly sampled model subsets with task resampling; they are not confidence intervals for one fixed model set. Some smaller subsets may pass while the full set fails a robustness rule: this cannot establish that 13 judges are necessary.

## New-data gate and split-jump rule

The native_main forecasts have zero E58 configuration-ID matches; historical and native_main task-ID sets are disjoint. These checks establish no authorized cache join, not a proof that task content could never overlap. No valid 13-model gate on N251 or N316 can be computed without new forecasts and a verified item mapping. Its single, pair and 25-task gate deletions remain NOT_COMPUTABLE. Its strict pre-set verdict is INCONCLUSIVE; no pass is asserted.

The separate E72 split-jump rule on the seven-forecast ensemble: old train/validation/test range 0.9765; new range 1.0927; test CI-width ratio 0.8248; passes=False. Rule: range shrinks AND width ratio <=0.85 AND new test rho >0. This is not part of E58's gate.

| Snapshot | Train Spearman [CI] | Validation Spearman [CI] | Test Spearman [CI] |
|---|---|---|---|
| N251 | -0.1583 [-0.5984, 0.3523] | 0.6952 [0.1336, 0.8836] | -0.2813 [-0.5379, 0.0625] |
| N_live | -0.1055 [-0.5627, 0.4044] | 0.7337 [0.1130, 0.9106] | -0.3589 [-0.5570, -0.0618] |

## Controls, provenance, and verification

Shuffled-proxy negative-control Spearman=-0.0647; failure to clear the gate is expected, not proof of original validity. Nine unit tests verify rank ties/missing values/constants, Pearson, expected individual-rating RPS versus independent one-hot calculation and E68, point-mass extremes, equal-task weighting/identical paired differences, cluster integrity, vectorized/scalar bootstrap parity, canonical label-target parity, and scalar serialization. Frozen proxy scores are reused rather than reconstructed from probes.

Raw historical successful repeat lists and anonymous authentic rating lists were extracted to `data/historical.json`; SHA256 of every source is in `data/input_pins.json`. Histograms and native forecasts are portable committed inputs. `run_metadata.json` pins those input bytes, versions, seed and cost. Reproduction command: `../venv/bin/python experiments/81_leave_judge_out_gate_stability_start_02Dec2026/scripts/run81.py --out results_recheck`; compare generated numeric artifacts with `results/`. Reproduction receipt is `results/reproduction.json` when complete.

Historical judge harness: vLLM offline, cached E58 pinned checkpoints/settings recorded per unit in `data/historical.json` and E58 `scripts/e58.py`; Qwen3 4B/8B/14B/32B, Qwen3.6 27B, Gemma3 4B/12B/27B, Llama3.1 8B, Llama3.3 70B AWQ, OLMo3 7B/32B Think, gpt-oss-20b. No historical job was relaunched and no other host was accessed. Native cached models: OpenAI API gpt-4.1/gpt-4.1-mini/gpt-5.4/gpt-5.4-mini, vLLM Qwen3-8B, plus OpenAI API gpt-4.1 and gpt-5.4 reasoning-first variants. Cached historical costs are not E81 costs.

## Comparison with Grok Bot’s Exp 76

As of the fetched main revision 738ab3f, Exp 76 has PREREG.md but no results.md, so an independent verdict comparison is unavailable. It was read only after E81 results.md was generated. Exp 76 plans configuration/model bootstrap intervals; E81 additionally reconstructs criteria from raw cached repeats and uses task-clustered intervals. Its preregistration says the historical harvests are unavailable on SNAP; E81 found all 117 E39 harvests already extracted in this continuation workspace under ../e58_merged/main, with source hashes recorded. This provenance difference permits E81 historical proper scores without contacting FarmShare. Future numeric disagreements must distinguish resampling units, proxy targets, forecast pooling, and common support. E81’s verdict is unchanged.

## Caveats and failed steps

Only 15 criterion tasks underlie the gate. Model/prompt configurations are dependent, proxy-estimation uncertainty is not resampled, and intervals are not simultaneous. The original panel and its published fragility were known before preregistration. This is an independent-code replication and extension, not prospective validation of a new proxy. Rating counts are not independent task counts. The full original gate passed its registered point/permutation rule; the newly pre-set robustness rule can still refute robustness.

An aggregate forecast is newly defined here because the original gate has none. Its binning/smoothing, strict common support and inclusion of weak prompts can materially affect proper scores. Fixed H2 is a comparator, not a certification claim. Native pooled results reuse train and validation outcomes descriptively; sealed-test results are the relevant forecast comparison. No model-specific semantic validity or Lean proof correctness was checked.

The initial input extraction failed on a blank TSV field and was fixed without filling a rating. The initial analysis failed when JSON conversion encountered a zero-dimensional NumPy scalar; fixed serialization, unchanged statistics. The subsequent label-parity assertion also failed on the loose TSV inputs; the verified canonical E58/E68 manifest fixed the source mismatch. Superseded proper-score outputs are not reported. Logs for all failures are retained. Refreshing the separate local agents-config checkout failed with “No space left on device”; the existing local rules were read, and this experiment checkout remained writable. No email, messages, or external publication occurred. Independent multi-model review is deferred until after Dec 7 as requested; attack claims are listed in HANDOFF.md.

The repository-wide layout check still flags pre-existing unregistered E75–79 and E83 folders. E81 itself is registered; other agents’ files and registrations were not changed.

Figure: `figures/stability.png` (matplotlib, grid enabled on every axis).

**TLDR-end:** [cert-judge: E81] Historical 13-model gate robustness is refuted under the registered deletion rule. The 316-rating replication is unavailable without matching forecasts; the auxiliary ensemble is not a substitute.
