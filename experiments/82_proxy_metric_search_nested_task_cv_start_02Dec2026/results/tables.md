# Experiment 82: proxy search with nested task selection — 12-02-2026

As of 12-02-2026 22:30 PST.

**SUPPORTED** under the frozen PREREG decision rule. Failed clauses: none. F1 holds: False.

This tests forecasts of human ratings, not semantic correctness of Lean specifications. A useful forecast does not certify that the certified-property index is correct.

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
