# Experiment 82 results — 12-02-2026

As of 12-02-2026 22:27 PST. Lane: personal-codex; host: skampere1; deterministic CPU scoring, no model call.

**SUPPORTED** under the preregistered good-proxy rule: nested task-level selection beats CONST and the visible-test baseline on ranked probability score (RPS), with cross-entropy (CE) and total variation distance (TVD) agreeing, both across 25 tasks and on the historical 10-task sealed split. **This does not rescue the certified-property index:** its language-model-only pick fails H2's noninferiority requirement, and the deterministic-control falsifier F2 holds.

Selected-minus-CONST RPS is **-0.03710 [-0.06099, -0.01641]** in nested cross-validation and **-0.03224 [-0.05708, -0.01660]** on the sealed split (95% task-bootstrap intervals; p-val=n/a under the registered interval rule). The sealed choice is `h4_agy_opus|temp_map`: Claude Opus 5.5 high via Antigravity, followed by temperature/marginal-mixture calibration fitted only on the 15 non-test tasks. No new inference was performed.

The certified-property index picks `H2_opus|ce_map` among bridged language-model judges, which is worse than nested selection by RPS **0.00928 [0.00256, 0.01684]**, beyond the registered 0.003 upper-bound margin. When deterministic controls are allowed, it picks edit similarity; its RPS difference versus CONST is **-0.00015 [-0.00063, 0.00035]**, which does not establish improvement. **F1 does not hold; F2 holds.** These conclusions follow the frozen rules, not correlations.

## What Brando can claim in the paper today

“On a historical 25-task human-rating packet, a preregistered search with nested task-level selection found automatic forecasts that outperform constant and visible-test baselines on rating-distribution losses. The result also holds on the historical held-out task split. This supports useful rating prediction within this packet; it does not validate the certified-property index as a general correctness certificate.”

Use the selected calibrated forecast as a candidate for fresh-task validation. Do not call the certified-property index correct or robust: its bridged language-model pick is worse in RPS than nested selection and a deterministic control attains its maximum. Cheapness at deployment was not measured; zero expenditure here comes from reusing cached forecasts. The historical test set has already appeared in earlier work, and prompt conventions contain prior human knowledge.

## Primary comparisons

Ranked probability score (RPS), cross-entropy (CE, natural-log units), and total variation distance (TVD) are lower-is-better. RPS is the normalized individual-rating score used in Exp 68, including empirical rater disagreement. TVD is a distribution distance, not a strictly proper scoring rule. Every interval below resamples tasks, not files or raters: 10,000 draws, seed 82. Decision intervals are unadjusted paired intervals for the nested procedure; p-val=n/a (registered interval rule).

| Clause | Comparison | RPS difference [95% interval] | CE difference [95% interval] | TVD difference [95% interval] | Pass |
|---|---|---|---|---|---|
| N1 | Nested selected − CONST | -0.03710 [-0.06099, -0.01641] | -0.30461 [-0.48188, -0.15213] | -0.13761 [-0.18794, -0.08983] | True |
| N2 | Nested selected − STRONG_TESTS | -0.03299 [-0.05373, -0.01456] | -0.27245 [-0.42981, -0.13151] | -0.12197 [-0.17130, -0.07429] | True |
| S1 | Sealed selected − CONST | -0.03224 [-0.05708, -0.01660] | -0.27369 [-0.39245, -0.19042] | -0.15618 [-0.18142, -0.12777] | True |
| S2 | Sealed selected − STRONG_TESTS | -0.02773 [-0.05289, -0.01157] | -0.24084 [-0.37717, -0.14118] | -0.12831 [-0.16109, -0.09553] | True |

## Nested cross-validation: 25 tasks, 100 files

| Procedure | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman (secondary) | Pearson (secondary) |
|---|---|---|---|---|---|
| P*[primary] | 0.03664 [0.02362, 0.05032] | 0.59942 [0.41868, 0.79183] | 0.22272 [0.18335, 0.26701] | 0.411 [0.055, 0.670] | 0.923 [0.785, 0.967] |
| P*[leak_risk] | 0.03664 [0.02362, 0.05032] | 0.59942 [0.41868, 0.79183] | 0.22272 [0.18335, 0.26701] | 0.411 [0.055, 0.670] | 0.923 [0.785, 0.967] |
| P*[no_h4] | 0.04410 [0.02866, 0.06055] | 0.70217 [0.48580, 0.93096] | 0.25798 [0.21205, 0.30910] | 0.338 [-0.021, 0.627] | 0.873 [0.700, 0.942] |
| P*[ce_map_only] | 0.03447 [0.02194, 0.04793] | 0.57868 [0.40104, 0.76858] | 0.20984 [0.17237, 0.25413] | 0.353 [-0.024, 0.640] | 0.928 [0.792, 0.971] |
| STRONG_HEUR | 0.08354 [0.05006, 0.12148] | 1.00089 [0.67419, 1.35954] | 0.35199 [0.28691, 0.42112] | 0.569 [0.307, 0.728] | 0.372 [0.253, 0.553] |
| test_pass_frac\|ce_map | 0.06963 [0.04418, 0.09776] | 0.87187 [0.61947, 1.14302] | 0.34469 [0.28798, 0.40668] | -0.411 [-0.637, -0.153] | 0.307 [-0.037, 0.581] |
| H2_opus\|ce_map | 0.04592 [0.03036, 0.06278] | 0.69294 [0.49259, 0.90644] | 0.27291 [0.22563, 0.32411] | 0.050 [-0.292, 0.349] | 0.837 [0.569, 0.921] |
| edit_similarity_seqmatcher\|ce_map | 0.07359 [0.04601, 0.10490] | 0.90482 [0.64369, 1.18979] | 0.35648 [0.30055, 0.41789] | -0.626 [-0.768, -0.381] | -0.570 [-0.684, -0.390] |
| AGG_FRONTIER5\|ce_map | 0.03447 [0.02194, 0.04793] | 0.57868 [0.40104, 0.76858] | 0.20984 [0.17237, 0.25413] | 0.353 [-0.024, 0.640] | 0.928 [0.792, 0.971] |
| UNIFORM | 0.26339 [0.24350, 0.28194] | 1.79176 [1.79176, 1.79176] | 0.75833 [0.72667, 0.78833] | undefined | undefined |
| CONST | 0.07374 [0.04658, 0.10459] | 0.90403 [0.64779, 1.18194] | 0.36033 [0.30540, 0.42068] | undefined | undefined |

## Historical sealed split: 10 test tasks, 40 files

| Procedure | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman (secondary) | Pearson (secondary) |
|---|---|---|---|---|---|
| P*[primary] | 0.02371 [0.01065, 0.04174] | 0.41379 [0.24256, 0.64368] | 0.22811 [0.17807, 0.28817] | 0.273 [-0.116, 0.551] | 0.901 [-0.103, 0.977] |
| P*[leak_risk] | 0.02371 [0.01065, 0.04174] | 0.41379 [0.24256, 0.64368] | 0.22811 [0.17807, 0.28817] | 0.273 [-0.116, 0.551] | 0.901 [-0.103, 0.977] |
| P*[no_h4] | 0.02742 [0.00888, 0.05067] | 0.43591 [0.22136, 0.72729] | 0.23392 [0.16857, 0.31895] | 0.453 [-0.053, 0.713] | 0.877 [-0.053, 0.983] |
| P*[ce_map_only] | 0.02143 [0.00615, 0.04364] | 0.38484 [0.17994, 0.68281] | 0.20036 [0.14225, 0.29013] | 0.475 [-0.076, 0.683] | 0.914 [-0.073, 0.991] |
| STRONG_HEUR | 0.05172 [0.02139, 0.08486] | 0.65178 [0.38276, 0.95414] | 0.35520 [0.27993, 0.43745] | 0.214 [-0.190, 0.628] | 0.418 [-0.162, 0.737] |
| test_pass_frac\|ce_map | 0.05143 [0.02724, 0.08506] | 0.65463 [0.42277, 0.96642] | 0.35642 [0.31339, 0.41147] | 0.181 [-0.131, 0.517] | 0.144 [-0.112, 0.986] |
| H2_opus\|ce_map | 0.02411 [0.01074, 0.04408] | 0.43296 [0.25297, 0.69176] | 0.24577 [0.19859, 0.32432] | 0.564 [0.409, 0.620] | 0.912 [0.421, 0.987] |
| edit_similarity_seqmatcher\|ce_map | 0.05473 [0.03296, 0.08633] | 0.67868 [0.46364, 0.97782] | 0.37752 [0.34436, 0.42365] | -0.029 [-0.454, 0.394] | 0.035 [-0.242, 0.236] |
| AGG_FRONTIER5\|ce_map | 0.02143 [0.00615, 0.04364] | 0.38484 [0.17994, 0.68281] | 0.20036 [0.14225, 0.29013] | 0.475 [-0.076, 0.683] | 0.914 [-0.073, 0.991] |
| UNIFORM | 0.28528 [0.25944, 0.30391] | 1.79176 [1.79176, 1.79176] | 0.80000 [0.76667, 0.82510] | undefined | undefined |
| CONST | 0.05594 [0.03501, 0.08674] | 0.68748 [0.47918, 0.98515] | 0.38429 [0.35205, 0.42872] | undefined | undefined |
| CONST_10train | 0.05582 [0.03434, 0.08784] | 0.73407 [0.48356, 1.08192] | 0.38456 [0.35417, 0.42585] | undefined | undefined |

## Selection and multiplicity

Tried 139 proxy/calibration candidates: 131 primary and 8 additional leak-risk candidates. Baselines CONST and UNIFORM are separate references. Max-|t| simultaneous 95% intervals correct the fixed-candidate ranking across all 131 primary candidates; critical value 3.34774. Holm-adjusted one-sided centered-bootstrap p-values are also in the full ranking. Candidate/calibration selection is repeated within training tasks for every outer fold.

Sealed chosen candidate: `h4_agy_opus|temp_map`, selected exclusively using the 15 non-test tasks. Its test rank is 5 of 139 (includes leak-risk rows).

Nested selection counts: `{"AGG_FRONTIER5|ce_map": 72, "AGG_FRONTIER5|pearson_map": 2, "MULTI_JUDGE5|ce_multi": 4, "h4_agy_argon|raw": 2, "h4_agy_opus|temp_map": 11, "h4_codex_astra|temp_map": 9}`.

Nested RPS selection regret versus best fixed candidate in hindsight (`AGG_FRONTIER5|ce_map`): 0.00217 [0.00079, 0.00384]. Sealed RPS regret versus best primary candidate in hindsight (`AGG_FRONTIER5|ce_map`): 0.00227 [-0.00346, 0.00733]. Hindsight winners are held fixed for these intervals; intervals do not correct winner selection.

## Certified-property index as selector

H2 holds: **False**. Its language-model-only pick is `H2_opus|ce_map`; RPS difference versus CONST -0.02782 [-0.05016, -0.00787], versus nested selection 0.00928 [0.00256, 0.01684]. Registered noninferiority margin: 0.003 RPS.

F2 holds: **True**. With deterministic controls allowed, the index picks `edit_similarity_seqmatcher|ce_map`; RPS difference versus CONST -0.00015 [-0.00063, 0.00035]. These index values are inherited judge-family proxies from Exp 70, not newly measured certificates for the current model versions.

| Index / pool | Pick | RPS difference versus CONST | CE difference | TVD difference |
|---|---|---|---|---|
| C_ms_gold\|llm_only | H2_opus\|ce_map | -0.02782 [-0.05016, -0.00787] | -0.21109 [-0.35651, -0.07452] | -0.08742 [-0.13024, -0.03890] |
| C_ms_gold\|with_controls | edit_similarity_seqmatcher\|ce_map | -0.00015 [-0.00063, 0.00035] | 0.00079 [-0.00624, 0.00955] | -0.00385 [-0.00535, -0.00247] |
| P_e42_fullcov_brier\|llm_only | H2_opus\|ce_map | -0.02782 [-0.05016, -0.00787] | -0.21109 [-0.35651, -0.07452] | -0.08742 [-0.13024, -0.03890] |
| P_e42_fullcov_brier\|with_controls | H2_opus\|ce_map | -0.02782 [-0.05016, -0.00787] | -0.21109 [-0.35651, -0.07452] | -0.08742 [-0.13024, -0.03890] |
| P_dsti_proper\|llm_only | H2_opus\|ce_map | -0.02782 [-0.05016, -0.00787] | -0.21109 [-0.35651, -0.07452] | -0.08742 [-0.13024, -0.03890] |
| P_dsti_proper\|with_controls | H2_opus\|ce_map | -0.02782 [-0.05016, -0.00787] | -0.21109 [-0.35651, -0.07452] | -0.08742 [-0.13024, -0.03890] |

## Controls and sensitivities

Permutation control: 0/20 shuffled-input runs were as good as the real fixed candidate `AGG_FRONTIER5|ce_map` by RPS improvement over CONST. This is a diagnostic, not a selection-adjusted permutation test; all 20 differences are saved in e82_results.json.

| Sensitivity | RPS difference [95% interval] | CE difference [95% interval] | TVD difference [95% interval] |
|---|---|---|---|
| N2_with_STRONG_HEUR | -0.04689 [-0.07837, -0.02023] | -0.40147 [-0.65198, -0.18505] | -0.12928 [-0.18684, -0.07412] |
| S2_with_STRONG_HEUR | -0.02801 [-0.05648, -0.00729] | -0.23799 [-0.41738, -0.09873] | -0.12709 [-0.19616, -0.07213] |
| S1_with_CONST_10train | -0.03212 [-0.05824, -0.01576] | -0.32028 [-0.53861, -0.18558] | -0.15645 [-0.18319, -0.12714] |
| N1[leak_risk] | -0.03710 [-0.06099, -0.01641] | -0.30461 [-0.48188, -0.15213] | -0.13761 [-0.18794, -0.08983] |
| N1[no_h4] | -0.02963 [-0.05107, -0.01139] | -0.20186 [-0.35187, -0.07441] | -0.10236 [-0.14106, -0.06711] |
| N1[ce_map_only] | -0.03927 [-0.06415, -0.01788] | -0.32535 [-0.50624, -0.16857] | -0.15049 [-0.20291, -0.10203] |
| S1[leak_risk] | -0.03224 [-0.05708, -0.01660] | -0.27369 [-0.39245, -0.19042] | -0.15618 [-0.18142, -0.12777] |
| S1[no_h4] | -0.02853 [-0.04839, -0.01288] | -0.25157 [-0.36299, -0.14668] | -0.15037 [-0.18679, -0.10510] |
| S1[ce_map_only] | -0.03451 [-0.06091, -0.01476] | -0.30264 [-0.44959, -0.16987] | -0.18393 [-0.21896, -0.13578] |

## Ranked candidates

Three of 131 primary candidates have simultaneous RPS intervals strictly below zero: `h4_codex_astra|temp_map`, `h4_codex_astra|raw`, and `h4_codex_astra|ce_map`. These are three calibrations of one judge, not three independent replications. The best mean-ranked aggregate does not pass this simultaneous bound. The nested procedure passes its separate registered selection-aware comparison.

The complete [expanded ranking](results/ranked_candidates_full.csv) additionally includes absolute score intervals, differences versus the visible-test baseline, task-bootstrap Spearman and Pearson intervals, and mean-bias/absolute-error diagnostics. [Selection diagnostics](results/selection_diagnostics.json) report variability across all 20 repeats.

Full 139-row ranking with paired intervals, simultaneous primary-pool RPS intervals, Holm p-values and sealed results: [ranked_candidates.csv](results/ranked_candidates.csv). All absolute score intervals are in [e82_results.json](results/e82_results.json). First 20 rows below are descriptive, selected in hindsight; primary verdict uses the nested procedure.

| Candidate | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Simultaneous RPS difference vs CONST | Leak risk |
|---|---|---|---|---|---|
| AGG_FRONTIER5\|ce_map | 0.03447 [0.02194, 0.04793] | 0.57868 [0.40104, 0.76858] | 0.20984 [0.17237, 0.25413] | [-0.07876, 0.00022] | False |
| MULTI_JUDGE5\|ce_multi | 0.03527 [0.02233, 0.04900] | 0.58699 [0.40839, 0.77882] | 0.21533 [0.17657, 0.26017] | [-0.07777, 0.00083] | False |
| h4_agy_opus\|temp_map | 0.03564 [0.02393, 0.04797] | 0.56992 [0.41486, 0.73200] | 0.22202 [0.18748, 0.25976] | [-0.07758, 0.00137] | False |
| AGG_FRONTIER5\|pearson_map | 0.03633 [0.02509, 0.04816] | 0.62056 [0.45068, 0.81068] | 0.23198 [0.20510, 0.26331] | [-0.07795, 0.00313] | False |
| ENS_UNIFORM_F5\|ce_map | 0.03660 [0.02410, 0.04983] | 0.60605 [0.43151, 0.78758] | 0.23469 [0.19516, 0.27985] | [-0.07539, 0.00111] | False |
| h4_codex_astra\|temp_map | 0.03702 [0.02374, 0.05076] | 0.59275 [0.41476, 0.77606] | 0.22615 [0.18296, 0.27200] | [-0.07074, -0.00270] | False |
| ENS_SIMPLEX_F5\|ce_map | 0.03756 [0.02460, 0.05122] | 0.61216 [0.43285, 0.79936] | 0.23597 [0.19474, 0.28273] | [-0.07398, 0.00163] | False |
| h4_agy_argon\|raw | 0.03788 [0.02528, 0.05133] | 0.57985 [0.42032, 0.74625] | 0.23190 [0.18623, 0.28060] | [-0.07615, 0.00443] | False |
| h4_codex_astra\|raw | 0.03812 [0.02342, 0.05343] | 0.61404 [0.39985, 0.83584] | 0.20535 [0.14890, 0.26457] | [-0.06863, -0.00261] | False |
| h4_agy_argon\|temp_map | 0.03815 [0.02462, 0.05284] | 0.58669 [0.40687, 0.77822] | 0.22054 [0.17077, 0.27328] | [-0.07497, 0.00379] | False |
| AGG_FRONTIER5\|iso_map | 0.03900 [0.02648, 0.05246] | 0.67361 [0.47917, 0.89327] | 0.24938 [0.21695, 0.28797] | [-0.07584, 0.00637] | False |
| H3_astra_native_probs\|temp_map | 0.03908 [0.02617, 0.05245] | 0.61513 [0.43900, 0.80272] | 0.23618 [0.19306, 0.28266] | excluded from primary | True |
| h4_agy_opus\|ce_map | 0.03933 [0.02564, 0.05401] | 0.62950 [0.44283, 0.83019] | 0.24027 [0.19355, 0.29273] | [-0.07435, 0.00554] | False |
| h4_codex_astra\|ce_map | 0.03946 [0.02525, 0.05456] | 0.62980 [0.43370, 0.83378] | 0.23118 [0.18709, 0.28129] | [-0.06807, -0.00049] | False |
| H3_astra_native_probs\|raw | 0.04039 [0.02572, 0.05563] | 0.75314 [0.44368, 1.16196] | 0.21120 [0.15230, 0.27220] | excluded from primary | True |
| h4_codex_astra\|iso_map | 0.04055 [0.02855, 0.05349] | 0.69117 [0.50065, 0.90832] | 0.25592 [0.22469, 0.29068] | [-0.06840, 0.00202] | False |
| h4_agy_opus\|pearson_map | 0.04125 [0.02897, 0.05471] | 0.68052 [0.50666, 0.87146] | 0.27029 [0.23384, 0.31345] | [-0.07384, 0.00886] | False |
| H2_astra\|ce_map | 0.04143 [0.02605, 0.05781] | 0.65320 [0.44420, 0.87383] | 0.24086 [0.19246, 0.29521] | [-0.06643, 0.00182] | False |
| h4_agy_opus\|raw | 0.04173 [0.03404, 0.04996] | 0.64596 [0.54527, 0.75129] | 0.29547 [0.26677, 0.32340] | [-0.07448, 0.01045] | False |
| H3_astra_native_probs\|ce_map | 0.04193 [0.02733, 0.05739] | 0.65595 [0.45463, 0.86505] | 0.24314 [0.19336, 0.29767] | excluded from primary | True |

## Scope and provenance

This is `82_proxy_metric_search_nested_task_cv_start_02Dec2026`, continued from a previously pushed preregistration and unfinished Claude Code implementation. It is not wholly independent code written by a different agent family: the personal-codex continuation audited, corrected, tested and completed the inherited implementation, reusing Exp 68 metrics and Exp 72 loaders. No other experiment was run or edited.

The evaluation population is the historical VeriBench `native_main` human-rating packet: 100 files, 25 tasks, 316 non-A1 ratings from the frozen Exp 72 snapshot. This is not a new evaluation over the current full public VeriBench release. The original 69C split is retained; selection uses 15 non-test tasks and evaluation uses 10 test tasks, as registered. All current calibration and selection is inside training tasks. However, this historical test set has appeared in earlier published analyses; it is not a newly collected untouched confirmation set.

Compute: deterministic Python CPU code on skampere1, lane personal-codex. No new inference, no GPU use, no differential testing (DT). Prior Lean extraction actually compiled all 100 candidate files using Lean v4.22.0 and Mathlib revision 79e94a093aff4a60fb1b1f92d9681e407124c2ca; all 100 runs returned diagnostics, and aggregate compile flags agree with the packet. That extraction is reused. Statistical analysis performs no new Lean calls. Analysis reads local data only; historic inference internet isolation was not independently reverified here. All new model calls, input tokens, output tokens and charges are zero; per-model ledger is `results/model_ledger.json`. The $60 experiment cap is unused. Cached source inference cost is not this experiment's expenditure.

## Limitations that change interpretation

- The primary pool and verdict remain those of PREREG.md. H2 has four rated demonstrations from old training tasks (TTJ Exp 25); H4 has four rater-derived conventions (TTJ Exp 28). These are automatic at prediction time, but not human-independent development histories. H3 and AGG13 remain excluded from the primary pool because H3 uses current-study training examples/base rates. The registered no_h4 sensitivity does not remove H2's historical demonstrations or all shared prompt conventions.
- A good rating forecast is not evidence of semantic correctness, proof integrity, or resistance to adversarial specifications. The certified-property indices in Exp 70 are judge-level, and some are bridged by family from earlier versions. They are not fresh measurements of a certificate for each of these 100 files.
- The 25-task bootstrap resamples repeat-averaged task losses with already-fitted models. It does not rerun selection/fitting inside each bootstrap draw; overlapping training folds can make its uncertainty optimistic. Twenty repeats are not 500 independent tasks. The sealed split has only 10 tasks.
- The candidate ranking uses a simultaneous max-|t| interval across the 131 primary candidates. Nested selection is evaluated separately without an extra candidate correction. The 8 leak-risk additions are a sensitivity, not alternative confirmatory winners. H2/F2 and other sensitivities are secondary; their nominal intervals are not an additional globally corrected hypothesis family.
- STRONG_TESTS is the registered name for a visible-example elaboration fraction followed by a training-fit CE map. It is not an externally validated strong correctness test suite: Lean can elaborate examples using `sorry`, examples may be vacuous, and error-to-declaration assignment is based on line ranges. Early errors receive zero by the registered conservative rule. The heuristic-only selector is an additional comparator. Neither baseline measures hidden-test behavior.
- The inherited preregistered inventory identifies the Exp 06–10/58–61/66/70 trust indices as judge-level, not per-file measurements on this packet. The continuation checked the Exp 66 description and Exp 70 bridge and did not fabricate per-file values or repeat the historical index studies. Exp 67 P8 per-file outputs were not committed; Qwen reasoning-first forecasts were missing in Exp 71; no fresh judge calls were made. Existing label-trained LoRA/candidate-FSC forecasts with incompatible folds are excluded rather than allowed to leak test outcomes. Full available primary/sensitivity inventory is `results/candidates.json`.
- Hindsight regret intervals fix the hindsight winner and are optimistic. The shuffled-input control fixes a candidate selected on the real data and is diagnostic, not a complete search-adjusted permutation test.
- RPS and CE are proper individual-rating scores; TVD is a distribution-distance diagnostic. RPS includes a rater-disagreement floor, so perfect reproduction of the empirical histogram need not have zero individual-rating RPS.

## What failed last / execution qualifications

The initial shared agents-config refresh failed with “No space left on device”; the existing local rules were read, and the experiment checkout remained writable. The earlier attempt left complete Lean diagnostics but no scored nested-search output or result report. Its draft early-error logic disagreed with the preregistration; three fractions were corrected before scoring, with originals retained. The preregistration also named skampere2 paths, whereas its completed extraction and this continuation use skampere1; see AMENDMENTS.md. The repository-wide layout checker may report other agents' newly added, unregistered folders; this experiment registers only its own folder and preserves theirs.

## Cached models and new expenditure

| Cached source | Harness and model | New calls | Input / output tokens | New USD |
|---|---|---|---|---|
| api_gpt_4_1 | OpenAI gpt-4.1, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) | 0 | 0 / 0 | 0.00 |
| api_gpt_4_1_mini | OpenAI gpt-4.1-mini, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) | 0 | 0 / 0 | 0.00 |
| api_gpt_5_4 | OpenAI gpt-5.4, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) | 0 | 0 / 0 | 0.00 |
| api_gpt_5_4_mini | OpenAI gpt-5.4-mini, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0) | 0 | 0 / 0 | 0.00 |
| snap_qwen3_8b | Qwen/Qwen3-8B, one-token digit-logprob read (69B scorer, vLLM on SNAP, temperature 0) | 0 | 0 / 0 | 0.00 |
| api_gpt_4_1_cot | OpenAI gpt-4.1, two-stage critique then digit-logprob (71B scorer, OpenAI API) | 0 | 0 / 0 | 0.00 |
| api_gpt_5_4_cot | OpenAI gpt-5.4, two-stage critique then digit-logprob (71B scorer, OpenAI API) | 0 | 0 / 0 | 0.00 |
| H2_astra | GPT-6 Astra (high reasoning), Codex CLI one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt | 0 | 0 / 0 | 0.00 |
| H2_opus | Claude Opus 5.5 (high), Claude Code one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt | 0 | 0 / 0 | 0.00 |
| h4_codex_astra | OpenAI gpt-6-astra (high reasoning), Codex CLI one-turn, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities | 0 | 0 / 0 | 0.00 |
| h4_agy_opus | Anthropic claude-opus-5-5-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities | 0 | 0 / 0 | 0.00 |
| h4_agy_argon | Google gemini-4-argon-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities | 0 | 0 / 0 | 0.00 |
| qwen3_4b_zs | vLLM, Qwen3-4B-Instruct-2507, zero-shot saved logits; no new call | 0 | 0 / 0 | 0.00 |
| qwen3_8b_zs | vLLM, Qwen3-8B, zero-shot saved logits; no new call | 0 | 0 / 0 | 0.00 |
| H3_astra_native_probs | GPT-6 Astra (high reasoning), Codex CLI one-turn, read-only, 4 rated train-task demonstrations; Exp 27 H3 verbalized 6-class probabilities | 0 | 0 / 0 | 0.00 |

All statistical work uses deterministic CPU code, no model call. Total new judge cost: **$0.00**. Forecast source identifiers are inherited from their committed producers; full paths/hashes are in `results/input_manifest.json`.

## Comparison with Grok Bot's Exp 78

After this results.md was assembled, origin/main was fetched at 12-02-2026 22:28 PST (89c15eb). The matching folder `78_proxy_metric_search_sealed_single_test_start_02Dec2026` contains only PREREG.md, with no results.md or outcome artifact. There is no completed verdict to compare yet. No comparison changed the Exp 82 verdict.

## Verification and completion — 12-02-2026 22:31 PST

As of 12-02-2026 22:31 PST. Full fresh reproduction **PASS**: 5472 numeric JSON leaves and all 139 candidates' outer/sealed forecasts and inner criteria match exactly (maximum absolute difference 0.0, tolerance 1e-12). Both runs also recomputed all permutation controls and bootstrap decisions; see [receipt](results/reproduction_check.json). Five unit tests pass: metric parity with Exp 68, task-fold disjointness, held-out-label perturbation invariance across map/ensemble types, verdict logic and multiplicity widening. All forecasts are finite and normalized. PREREG.md is byte-identical to its pushed 43198d7 version.

The primary nested procedure has mean predicted rating 4.54311, mean human rating 4.55167, signed mean bias -0.00855 (forecast minus human), and mean absolute error 0.23864 on the 0–5 scale. Its RPS standard deviation across the 20 complete repeats is 0.00161; repeat variability is descriptive, not a confidence interval.

The four-page [mega tech report](../../latex/mega_tech_report.pdf) and the grid-enabled figure were built and visually inspected. The full repository layout check reports only other agents' unregistered folders (75–79 and 83 at check time); Exp 82 is registered and its paths resolve. These unrelated folders were preserved. No emails, external documents or messages were sent. Independent review after 12-07-2026 remains in [HANDOFF.md](HANDOFF.md).
