# 12-03-2026 — Experiment 87: frontier transfer to old tasks with explicit rater-pool handling

Date: 12-03-2026. As of 2026-12-03T09:14:29.838728-08:00

**H1: NOT SUPPORTED. H2: REFUTED.** Literal decisions under [PREREG.md](PREREG.md), pushed at `14eb4eeb` before E87 scoring; prospective operational changes in [AMENDMENTS.md](AMENDMENTS.md).

The training-selected fresh frontier is **gpt-6-astra**, handling **T1**. On the 25 old tasks after target-pool adaptation, judge minus the training-marginal constant predictor (CONST) ranked probability score (RPS) is **-0.02699 [-0.08210, 0.02853]**, cross-entropy (CE) 0.03545 [-0.42460, 0.52246], total variation distance (TVD) -0.18173 [-0.28389, -0.08194].

**The frontier judge does not demonstrate transfer to the old tasks under the preregistered pool handling.** An interval containing zero is not proof of zero population gain.

The native-training selection is fragile: the runner-up, gpt-6.1-sol__T2, differs by only 0.00001612 training RPS. Its **descriptive, unselected** old-task differences are RPS -0.06624 [-0.10524, -0.02931], CE -0.43552 [-0.66694, -0.20796], TVD -0.20296 [-0.27126, -0.13781]. Several unselected calibrated frontier arms improve on CONST. These comparisons are not multiplicity-adjusted and cannot replace the preregistered choice. The primary failure is not evidence that every frontier judge or calibration fails.

Against the strong length-CE baseline on those same old tasks, selected judge minus baseline: RPS 0.01024 [-0.06356, 0.08278], CE 0.21765 [-0.39418, 0.79610], TVD -0.07763 [-0.18458, 0.02453]. This descriptive comparison is not an added H1 gate.

H2 gap test, adjusted gap minus half the raw gap: **0.05345 [0.02935, 0.08156]**. Raw gap 0.16039 [0.10517, 0.22068]; adjusted gap 0.13365 [0.08502, 0.19064]; gap shrinkage 0.02674 [0.01080, 0.04273]. Positive gap means larger old-pool RPS.

**Causal answer: not identified.** The pools share no source, reference or candidate hashes, and no verified rater-identity crosswalk is available. Task content, candidate quality/generation, historical rubric exposure and rater pool differ together. A fitted pool coefficient or improved calibration cannot isolate a rater effect. The study tests predictive consequences of pool handling, not a causal attribution.

## Measurement and execution

Lane: **personal-codex**, host **skampere1**, author harness Codex (configured gpt-6-astra / ultra). Judge inference evaluates the supplied artifact text; these results are **not Lean-verified**, and no differential-testing (DT) evidence was collected. The analysis harness ran no separate Lean or DT validation. Numerical analysis is deterministic CPU Python, no model call. Historical VeriBench human packets are evaluated, not a new run of the current benchmark release. Native data: 100 files, 25 tasks, 316 ratings. Old data: 75 files, 25 tasks, 195 ratings. Labels are integer 0–5. All 175 source/reference/candidate triples match TTJ E28 hashes; six old references recovered by exact hash from veribench `7d44faa22a`.

RPS = normalized expected individual-rating ranked probability score; CE = cross-entropy in nats, probability floor 1e-12; TVD = total variation distance to the empirical histogram (a distance, not an individual-outcome proper score). Lower is better. Equal files within task and equal tasks. All displayed score intervals are 95% task-cluster percentile bootstrap intervals, 10,000 draws, seed 87; paired within pool, independent between pools; p-val=n/a. Intervals condition on fitted predictions and observed raters. Shared cross-validation training sets and training-set selection uncertainty are not refitted inside the bootstrap. H2 also compares different training sizes (24 target-pool tasks versus 10 native TRAIN tasks), so gap shrinkage can reflect calibration sample size as well as pool differences.

## Primary fresh-frontier comparisons

![12-03-2026 frontier transfer scores](figures/12-03-2026_frontier_transfer.png)
[Exportable PDF](figures/12-03-2026_frontier_transfer.pdf).

Training-only model/handling selection scores (native TRAIN internal task cross-validation; development scores, not test evidence):
```json
[
  {
    "ce": 0.6545981980585895,
    "handling": "T1",
    "model": "gpt-6-astra",
    "rps": 0.04166354332631454
  },
  {
    "ce": 0.6448061258440059,
    "handling": "T2",
    "model": "gpt-6.1-sol",
    "rps": 0.04167966582370318
  },
  {
    "ce": 0.6540943260478256,
    "handling": "T1",
    "model": "gpt-6.1-sol",
    "rps": 0.04174299057028002
  },
  {
    "ce": 0.6505851687278763,
    "handling": "T2",
    "model": "gpt-6-astra",
    "rps": 0.0424596497079664
  },
  {
    "ce": 0.7177217147960804,
    "handling": "T2",
    "model": "claude-opus-5-5",
    "rps": 0.049064037588636984
  },
  {
    "ce": 0.7446824261077055,
    "handling": "T1",
    "model": "claude-opus-5-5",
    "rps": 0.05070219156466212
  }
]
```

### old__loto25

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| gpt-6-astra__T0 | 0.18117 [0.13122, 0.23877] | 2.23496 [1.75103, 2.75368] | 0.56236 [0.46846, 0.65737] | 0.64604 | 0.63391 |
| gpt-6-astra__T1 | 0.15549 [0.11287, 0.20935] | 1.88287 [1.47794, 2.32541] | 0.49267 [0.40562, 0.57786] | 0.62332 | 0.61392 |
| gpt-6-astra__T2 | 0.13761 [0.10808, 0.17886] | 1.59928 [1.38610, 1.90776] | 0.53048 [0.48598, 0.57704] | 0.56534 | 0.59578 |
| gpt-6-astra__T3 | 0.13436 [0.10756, 0.17217] | 1.80321 [1.38618, 2.52058] | 0.52566 [0.48639, 0.56697] | 0.57303 | 0.60485 |
| CONST | 0.18248 [0.15225, 0.21466] | 1.84742 [1.74070, 1.96308] | 0.67440 [0.63220, 0.71647] | -0.93753 | -0.93098 |
| STRONG_length_CE | 0.14525 [0.11020, 0.19478] | 1.66522 [1.41433, 2.03566] | 0.57030 [0.51796, 0.62611] | 0.42754 | 0.53274 |
| NOISE_uniform | 0.17607 [0.15326, 0.20037] | 1.79176 [1.79176, 1.79176] | 0.68667 [0.66444, 0.70889] | undefined | undefined |
| ORACLE_task_mean | 0.07499 [0.06518, 0.08664] | 1.00298 [0.91207, 1.08759] | 0.32833 [0.29019, 0.36648] | 0.93997 | 0.94811 |

Judge minus matching CONST:
| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| gpt-6-astra__T0 | -0.00131 [-0.06727, 0.06379] | 0.38755 [-0.16292, 0.97086] | -0.11203 [-0.22942, 0.00475] | 0.64604 | 0.63391 |
| gpt-6-astra__T1 | -0.02699 [-0.08210, 0.02853] | 0.03545 [-0.42460, 0.52246] | -0.18173 [-0.28389, -0.08194] | 0.62332 | 0.61392 |
| gpt-6-astra__T2 | -0.04487 [-0.08240, -0.00591] | -0.24814 [-0.49053, 0.04484] | -0.14392 [-0.19582, -0.09452] | 0.56534 | 0.59578 |
| gpt-6-astra__T3 | -0.04812 [-0.08500, -0.01101] | -0.04421 [-0.49177, 0.66955] | -0.14874 [-0.19672, -0.10197] | 0.57303 | 0.60485 |
| STRONG_length_CE | -0.03723 [-0.08158, 0.01188] | -0.18220 [-0.46215, 0.18339] | -0.10410 [-0.15960, -0.05383] | 0.42754 | 0.53274 |

### native_main__sealed10

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| gpt-6-astra__T0 | 0.02078 [0.00391, 0.04245] | 0.35796 [0.13322, 0.64445] | 0.17046 [0.10600, 0.25367] | 0.48023 | 0.92089 |
| gpt-6-astra__T1 | 0.02185 [0.00372, 0.04572] | 0.36889 [0.13049, 0.67476] | 0.17075 [0.10421, 0.25698] | 0.48023 | 0.92089 |
| gpt-6-astra__T2 | 0.02983 [0.00649, 0.06095] | 0.53662 [0.19220, 0.99577] | 0.21771 [0.15822, 0.30060] | 0.48023 | 0.90543 |
| gpt-6-astra__T3 | 0.02657 [0.00762, 0.05274] | 0.43125 [0.20686, 0.72295] | 0.22947 [0.16996, 0.31043] | 0.48023 | 0.90997 |
| CONST | 0.05582 [0.03403, 0.08784] | 0.73407 [0.47687, 1.07506] | 0.38456 [0.35417, 0.42585] | undefined | undefined |
| STRONG_length_CE | 0.05172 [0.02964, 0.08269] | 0.74188 [0.44303, 1.14272] | 0.36870 [0.33266, 0.41614] | 0.42676 | 0.71755 |
| NOISE_uniform | 0.28528 [0.25917, 0.30472] | 1.79176 [1.79176, 1.79176] | 0.80000 [0.76667, 0.82917] | undefined | undefined |
| ORACLE_task_mean | 0.03512 [0.01334, 0.06723] | 0.40272 [0.20564, 0.64238] | 0.21975 [0.16468, 0.28546] | 0.66298 | 0.63727 |

Judge minus matching CONST:
| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| gpt-6-astra__T0 | -0.03504 [-0.05712, -0.01913] | -0.37612 [-0.55308, -0.24402] | -0.21411 [-0.26104, -0.16059] | 0.48023 | 0.92089 |
| gpt-6-astra__T1 | -0.03398 [-0.05400, -0.01888] | -0.36519 [-0.52578, -0.23549] | -0.21382 [-0.26258, -0.15732] | 0.48023 | 0.92089 |
| gpt-6-astra__T2 | -0.02599 [-0.03480, -0.01596] | -0.19746 [-0.28638, -0.07925] | -0.16685 [-0.20704, -0.11732] | 0.48023 | 0.90543 |
| gpt-6-astra__T3 | -0.02925 [-0.04682, -0.01543] | -0.30282 [-0.47046, -0.17633] | -0.15509 [-0.19534, -0.10603] | 0.48023 | 0.90997 |
| STRONG_length_CE | -0.00410 [-0.00593, -0.00198] | 0.00781 [-0.03384, 0.08240] | -0.01587 [-0.02164, -0.00755] | 0.42676 | 0.71755 |

### old__cross_from_other

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| gpt-6-astra__T0 | 0.18117 [0.13122, 0.23877] | 2.23496 [1.75103, 2.75368] | 0.56236 [0.46846, 0.65737] | 0.64604 | 0.63391 |
| gpt-6-astra__T1 | 0.17174 [0.12480, 0.22399] | 2.14161 [1.65362, 2.68263] | 0.52941 [0.43668, 0.62497] | 0.64584 | 0.63391 |
| gpt-6-astra__T2 | 0.24480 [0.18742, 0.30295] | 4.17407 [3.26896, 5.03875] | 0.69494 [0.58705, 0.79627] | 0.65222 | 0.64265 |
| gpt-6-astra__T3 | 0.24621 [0.18874, 0.30447] | 14.60859 [10.58939, 18.50406] | 0.69240 [0.58670, 0.79207] | 0.64604 | 0.64101 |
| CONST | 0.33231 [0.24957, 0.41592] | 3.45382 [2.74760, 4.13210] | 0.75652 [0.65985, 0.84227] | undefined | undefined |
| STRONG_length_CE | 0.22545 [0.15932, 0.29688] | 3.89105 [2.96264, 4.80231] | 0.65533 [0.55337, 0.75875] | 0.54378 | 0.62403 |
| NOISE_uniform | 0.17607 [0.15326, 0.20037] | 1.79176 [1.79176, 1.79176] | 0.68667 [0.66444, 0.70889] | undefined | undefined |
| ORACLE_task_mean | 0.07499 [0.06518, 0.08664] | 1.00298 [0.91207, 1.08759] | 0.32833 [0.29019, 0.36648] | 0.93997 | 0.94811 |

Judge minus matching CONST:
| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| gpt-6-astra__T0 | -0.15114 [-0.25222, -0.04753] | -1.21885 [-1.92345, -0.52877] | -0.19415 [-0.30636, -0.08139] | 0.64604 | 0.63391 |
| gpt-6-astra__T1 | -0.16057 [-0.26067, -0.06141] | -1.31221 [-2.06267, -0.56774] | -0.22711 [-0.34677, -0.10730] | 0.64584 | 0.63391 |
| gpt-6-astra__T2 | -0.08751 [-0.12535, -0.04464] | 0.72025 [0.34064, 1.16007] | -0.06158 [-0.12449, 0.00600] | 0.65222 | 0.64265 |
| gpt-6-astra__T3 | -0.08610 [-0.12382, -0.04355] | 11.15477 [7.81994, 14.42400] | -0.06411 [-0.12493, 0.00199] | 0.64604 | 0.64101 |
| STRONG_length_CE | -0.10687 [-0.13519, -0.07735] | 0.43723 [0.17430, 0.69657] | -0.10118 [-0.15411, -0.05352] | 0.54378 | 0.62403 |

### native_main__cross_from_other

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| gpt-6-astra__T0 | 0.03844 [0.02407, 0.05341] | 0.60829 [0.41062, 0.81249] | 0.22080 [0.17240, 0.27055] | 0.64345 | 0.90229 |
| gpt-6-astra__T1 | 0.13136 [0.12180, 0.14046] | 1.73168 [1.60864, 1.85587] | 0.69020 [0.63182, 0.74738] | 0.64345 | 0.90215 |
| gpt-6-astra__T2 | 0.12624 [0.11819, 0.13508] | 1.33423 [1.26213, 1.41604] | 0.61537 [0.57394, 0.65457] | 0.64345 | 0.88687 |
| gpt-6-astra__T3 | 0.12147 [0.11338, 0.13084] | 1.16958 [1.04939, 1.30272] | 0.55561 [0.53096, 0.57769] | 0.64345 | 0.87985 |
| CONST | 0.28583 [0.26117, 0.30839] | 2.15448 [2.06959, 2.23321] | 0.80571 [0.76577, 0.84340] | undefined | undefined |
| STRONG_length_CE | 0.18713 [0.17147, 0.20114] | 1.68603 [1.63397, 1.73367] | 0.70775 [0.65947, 0.75418] | 0.38963 | 0.42299 |
| NOISE_uniform | 0.26339 [0.24344, 0.28178] | 1.79176 [1.79176, 1.79176] | 0.75833 [0.72667, 0.78667] | undefined | undefined |
| ORACLE_task_mean | 0.05258 [0.03426, 0.07288] | 0.61892 [0.44774, 0.79465] | 0.26100 [0.21661, 0.30642] | 0.79854 | 0.69469 |

Judge minus matching CONST:
| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| gpt-6-astra__T0 | -0.24740 [-0.28256, -0.21129] | -1.54620 [-1.81241, -1.27162] | -0.58491 [-0.66852, -0.49977] | 0.64345 | 0.90229 |
| gpt-6-astra__T1 | -0.15447 [-0.17482, -0.13195] | -0.42280 [-0.53861, -0.28114] | -0.11550 [-0.14235, -0.09069] | 0.64345 | 0.90215 |
| gpt-6-astra__T2 | -0.15959 [-0.18443, -0.13221] | -0.82026 [-0.95432, -0.67343] | -0.19033 [-0.21752, -0.16301] | 0.64345 | 0.88687 |
| gpt-6-astra__T3 | -0.16436 [-0.19026, -0.13693] | -0.98491 [-1.17527, -0.78247] | -0.25010 [-0.28186, -0.21614] | 0.64345 | 0.87985 |
| STRONG_length_CE | -0.09870 [-0.10988, -0.08600] | -0.46845 [-0.51953, -0.40844] | -0.09796 [-0.11083, -0.08551] | 0.38963 | 0.42299 |

Secondary absolute agreement on the original 0–5 scale (descriptive point estimates; positive bias means more lenient than the observed human ratings):

| Evaluation | Method | Files/tasks | Judge mean | Human mean | Mean bias | Mean absolute error |
|---|---|---|---|---|---|---|

| old__loto25 | gpt-6-astra__T0 | 75/25 | 2.86022 | 2.62667 | 0.23355 | 0.95846 |

| old__loto25 | gpt-6-astra__T1 | 75/25 | 2.62011 | 2.62667 | -0.00656 | 0.86991 |

| old__loto25 | CONST | 75/25 | 2.55311 | 2.62667 | -0.07356 | 1.23433 |

| old__loto25 | STRONG_length_CE | 75/25 | 2.68792 | 2.62667 | 0.06126 | 0.94340 |

| native_main__sealed10 | gpt-6-astra__T0 | 40/10 | 4.74038 | 4.76667 | -0.02629 | 0.19201 |

| native_main__sealed10 | gpt-6-astra__T1 | 40/10 | 4.75952 | 4.76667 | -0.00715 | 0.19295 |

| native_main__sealed10 | CONST | 40/10 | 4.43561 | 4.76667 | -0.33106 | 0.57652 |

| native_main__sealed10 | STRONG_length_CE | 40/10 | 4.48321 | 4.76667 | -0.28346 | 0.52863 |

T0 is raw. T1 matches training human/judge marginal means and standard deviations with affine redistribution onto 0–5. T2 uses the existing cumulative-logit CE map fitted only in the same target pool for adapted comparisons; its slope is unconstrained and can reverse a raw score ordering. A winning fitted map would therefore not certify the uncalibrated judge. T3 is multinomial logistic regression with forecast mean and pool indicator, C=1. STRONG_length_CE is clipped candidate/reference length ratio with the same CE fitter and training tasks. CONST is the training marginal, Laplace alpha=.5. ORACLE_task_mean uses evaluation labels and is non-deployable, not a literal optimum.

`cross_from_other` uses only the other pool’s 10 TRAIN tasks; unidentified T3 target-pool effect is zero. `loto25` fits on the other 24 target tasks: it is target-adapted transfer, not source-only transfer. `sealed10` fits on that pool’s 10 TRAIN tasks and scores its 10 TEST tasks. Native split is E69C; old split is the preregistered hash split. Native TRAIN internal leave-one-task-out alone chooses model and T1/T2. Native all25 results reuse model-selection tasks and are descriptive. Historical test outcomes were public; fresh inference does not create a new independent human sample. The source-only comparisons use the source pool’s marginal CONST, which is strongly shifted relative to the target pool. Winning against that baseline does not contradict failure against the target-pool CONST in H1.

Descriptive raw gap after subtracting each pool’s finite-sample-adjusted empirical noise floor: 0.09983 [0.04964, 0.15943]. This uses the same H2 frames (old25 and native TEST10). The adjustment estimates disagreement; it does not identify a causal rater effect.

## Human-only pool comparison

These measurements ran before any judge-outcome scoring. Anonymous held-out-rating agreement is an empirical human comparator, not a mathematical ceiling for a forecast of a population distribution. Unsmoothed CE can be large because remaining raters assign zero probability to a held-out category; alpha=.5 results separate this finite-rater effect. The finite-rater noise correction assumes independent draws from each file’s rating distribution; structured rater effects can violate this assumption.

| Pool | Ratings/files/tasks | Rating-weighted mean | Rating-weighted SD | Empirical held-out-rater RPS [95% interval] | Smoothed held-out-rater RPS [95% interval] | Unbiased CDF noise floor [95% interval] |
|---|---|---|---|---|---|---|

| native_main | 316/100/25 | 4.55380 | 0.89316 | 0.05244 [0.03211, 0.07300] | 0.11942 [0.10760, 0.13105] | 0.03300 [0.02050, 0.04617] |

| old | 195/75/25 | 2.55385 | 1.46442 | 0.12800 [0.10533, 0.15200] | 0.12942 [0.11504, 0.14413] | 0.07556 [0.06311, 0.08933] |

### native_main human details

Marginal probabilities for ratings 0–5: 0.00316, 0.02532, 0.00316, 0.08228, 0.15506, 0.73101. Ratings-per-file counts: {"2": 24, "3": 42, "4": 28, "5": 6}.

| Human comparator | RPS [95% interval] | CE [95% interval] | TVD [95% interval] |
|---|---|---|---|

| Held-out empirical | 0.05244 [0.03211, 0.07300] | 5.20814 [3.06689, 7.44635] | 0.29833 [0.18667, 0.41333] |

| Held-out alpha=.5 | 0.11942 [0.10760, 0.13105] | 1.09412 [0.93168, 1.25571] | 0.61426 [0.56178, 0.66527] |

| CONST LOTO | 0.07404 [0.04665, 0.10507] | 0.90378 [0.64835, 1.18023] | 0.36136 [0.30674, 0.42276] |

| STRONG length CE LOTO | 0.06944 [0.04292, 0.09954] | 0.87344 [0.61789, 1.15258] | 0.34556 [0.28844, 0.40912] |

Pairwise squared rating disagreement: 0.39333 [0.22833, 0.58000]. Balanced complete-rater intraclass correlations (absolute agreement, consistency), descriptive: `{"T05__T08": [0.7589338598223099, 0.8153857031747154]}`. Two-rater count-matched RPS mean and 95% **subsampling** range (200 repeats, not a task confidence interval): 0.06596 [0.05200, 0.07800].

Count-matched two-rater RPS, 95% task interval: 0.06596 [0.04078, 0.09251].

| Anonymous rater ID | Shared files | Residual versus other raters [95% task interval] | Mean shift after removal |
|---|---|---|---|

| T05 | 100 | -0.30000 [-0.44000, -0.16500] | 0.11897 |

| T06 | 16 | 0.10000 [0.00000, 0.30000] | -0.02794 |

| T08 | 100 | 0.29000 [0.16500, 0.42500] | -0.09958 |

| T10 | 1 | 0.00000 [0.00000, 0.00000] | -0.00164 |

| T12 | 30 | 0.05417 [-0.12083, 0.22917] | 0.01217 |

| V02 | 1 | -1.50000 [-1.50000, -1.50000] | 0.00636 |

| V04 | 3 | -0.16667 [-1.00000, 0.50000] | -0.00093 |

### old human details

Marginal probabilities for ratings 0–5: 0.08718, 0.16923, 0.25128, 0.20000, 0.17949, 0.11282. Ratings-per-file counts: {"2": 30, "3": 45}.

| Human comparator | RPS [95% interval] | CE [95% interval] | TVD [95% interval] |
|---|---|---|---|

| Held-out empirical | 0.12800 [0.10533, 0.15200] | 13.74263 [10.94277, 16.65297] | 0.65778 [0.56889, 0.73344] |

| Held-out alpha=.5 | 0.12942 [0.11504, 0.14413] | 1.63138 [1.52185, 1.73771] | 0.77311 [0.74778, 0.79722] |

| CONST LOTO | 0.18248 [0.15225, 0.21466] | 1.84742 [1.74070, 1.96308] | 0.67440 [0.63220, 0.71647] |

| STRONG length CE LOTO | 0.14525 [0.11020, 0.19478] | 1.66522 [1.41433, 2.03566] | 0.57030 [0.51796, 0.62611] |

Pairwise squared rating disagreement: 0.96889 [0.71111, 1.29778]. Balanced complete-rater intraclass correlations (absolute agreement, consistency), descriptive: `{"p1__p2": [0.8426589077887199, 0.8500150511739916]}`. Two-rater count-matched RPS mean and 95% **subsampling** range (200 repeats, not a task confidence interval): 0.15204 [0.13333, 0.17067].

Count-matched two-rater RPS, 95% task interval: 0.15204 [0.12596, 0.18063].

| Anonymous rater ID | Shared files | Residual versus other raters [95% task interval] | Mean shift after removal |
|---|---|---|---|

| p1 | 75 | 0.21333 [-0.04667, 0.45333] | -0.12885 |

| p2 | 75 | -0.15333 [-0.41333, 0.10667] | 0.01282 |

| p3 | 45 | -0.10000 [-0.47778, 0.36667] | 0.09282 |

File/task/split/rater-count inventory is in `results/data_inventory.csv`; source/reference/candidate paths and hashes are in `results/input_audit.json`. Native identity-specific diagnostics cover the verified **251-rating subset**, not all 316; the additional 65 identities/ratings were not recoverable from the committed TTJ E09 CSVs or E72/E73 histogram files. Old p1/p2/p3 records reproduce all 195 labels. No names are published and no missing identity is inferred. Marginal differences combine task difficulty, candidate quality and rater behavior; residual strictness is only relative to co-raters on overlapping files. A one-file rater row has a degenerate bootstrap interval and provides no population-precision claim.

## Controls and power

Within-task histogram shuffles preserve task-level targets. Rater permutations use actual identities for the old pool; native N316 uses the preregistered exchangeable-rating fallback, preserving per-file counts, because its full identity records are unavailable. Control intervals below are permutation ranges, not confidence intervals. Predictions/maps stay fixed: these are descriptive conditional controls. Uniform-noise and task-oracle score comparisons appear above. Rater-ID renaming invariance is checked deterministically.

### native_main

```json
{
  "identity_permutation_invariance": "aggregate histograms unchanged by bijective renaming; verified in tests",
  "maps": "fixed; diagnostic conditional permutation, not full-pipeline inference",
  "original_scores": {
    "ce": 0.5940105515448083,
    "rps": 0.03787805922168512,
    "tvd": 0.21483747614489312
  },
  "rater_permutation": {
    "ce": {
      "interval": [
        0.8686417338261064,
        1.2258096771867015
      ],
      "mean": 1.0446079656044693,
      "tail_fraction": 0.000999000999000999
    },
    "rps": {
      "interval": [
        0.05818988253630583,
        0.07514615245617766
      ],
      "mean": 0.06734221762514463,
      "tail_fraction": 0.000999000999000999
    },
    "tvd": {
      "interval": [
        0.25479971494355513,
        0.2960112076946152
      ],
      "mean": 0.2762399955177466,
      "tail_fraction": 0.000999000999000999
    }
  },
  "within_task_histogram_shuffle": {
    "ce": {
      "interval": [
        0.7888010123026856,
        1.3454343631240993
      ],
      "mean": 1.0555803283451775,
      "tail_fraction": 0.000999000999000999
    },
    "rps": {
      "interval": [
        0.05332542208651203,
        0.07998763365137918
      ],
      "mean": 0.06819977939057349,
      "tail_fraction": 0.000999000999000999
    },
    "tvd": {
      "interval": [
        0.24997878321769276,
        0.3062352029747759
      ],
      "mean": 0.2799611734572066,
      "tail_fraction": 0.000999000999000999
    }
  }
}
```

### old

```json
{
  "identity_permutation_invariance": "aggregate histograms unchanged by bijective renaming; verified in tests",
  "maps": "fixed; diagnostic conditional permutation, not full-pipeline inference",
  "original_scores": {
    "ce": 1.882869649137813,
    "rps": 0.15549298185788551,
    "tvd": 0.49267325742646856
  },
  "rater_permutation": {
    "ce": {
      "interval": [
        1.9545839973746952,
        2.1338972882498686
      ],
      "mean": 2.0477456533692004,
      "tail_fraction": 0.001998001998001998
    },
    "rps": {
      "interval": [
        0.16144724275411174,
        0.17777730494796679
      ],
      "mean": 0.16989230891725177,
      "tail_fraction": 0.001998001998001998
    },
    "tvd": {
      "interval": [
        0.4969443392316748,
        0.5465259231181139
      ],
      "mean": 0.521882331625656,
      "tail_fraction": 0.012987012987012988
    }
  },
  "within_task_histogram_shuffle": {
    "ce": {
      "interval": [
        1.920003121423643,
        2.15658144794978
      ],
      "mean": 2.048287865626528,
      "tail_fraction": 0.002997002997002997
    },
    "rps": {
      "interval": [
        0.15820036616157415,
        0.18069600676487238
      ],
      "mean": 0.17002949014988708,
      "tail_fraction": 0.002997002997002997
    },
    "tvd": {
      "interval": [
        0.49494372510607854,
        0.5456831482098301
      ],
      "mean": 0.5212185270193449,
      "tail_fraction": 0.016983016983016984
    }
  }
}
```

This is an RPS-only power projection, not power for the full multi-metric H1 gate; it does not resolve the observed CE sign disagreement. Power uses the observed old-task paired-difference standard deviation and a normal approximation to 80% power at a two-sided 5% threshold. It is a small-sample plug-in projection; it is not evidence that the true effect persists on additional tasks. Nonnegative observed dRPS yields no finite sample size for a benefit at that sign.
```json
{
  "0.01": {
    "K80": 1610,
    "benefit": 0.01,
    "extra_tasks": 1585,
    "task_sd": 0.14321444582616935
  },
  "0.03": {
    "K80": 179,
    "benefit": 0.03,
    "extra_tasks": 154,
    "task_sd": 0.14321444582616935
  },
  "observed": {
    "K80": 221,
    "benefit": 0.02698986762031884,
    "extra_tasks": 196,
    "task_sd": 0.14321444582616935
  }
}
```

Historical arm provenance (reused files, no new calls or charges): CACHED_astra = gpt-6-astra high, Codex CLI on the historical Vals ChatGPT plan, TTJ E28; CACHED_opus = claude-opus-5-5 high, 165 Antigravity CLI plus 10 Claude CLI forecasts, TTJ E28; CACHED_argon = gemini-4-argon-high, Antigravity CLI, TTJ E28; CACHED_astra_1202 = gpt-6-astra high, Codex CLI on the historical Vals ChatGPT plan, cert-judge E77.

## All model and handling comparisons

Fresh frontier models lead; CACHED labels denote historical comparisons only. Every comparison includes the same-frame CONST and strong length baseline. Raw forecasts, both calibrated variants, pool-aware T3, and both transfer directions are retained.

### native_main__cross_from_other

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| claude-opus-5-5__T0 | 0.04118 [0.03174, 0.05119] | 0.63477 [0.51626, 0.75693] | 0.28247 [0.25057, 0.31627] | 0.64410 | 0.91302 |
| claude-opus-5-5__T1 | 0.11564 [0.10478, 0.12645] | 1.42309 [1.32746, 1.52242] | 0.62254 [0.55436, 0.68760] | 0.64563 | 0.91310 |
| claude-opus-5-5__T2 | 0.10890 [0.10125, 0.11752] | 1.18190 [1.12169, 1.24574] | 0.56071 [0.51124, 0.60682] | 0.64410 | 0.91179 |
| claude-opus-5-5__T3 | 0.16599 [0.15303, 0.17838] | 1.41773 [1.37117, 1.46973] | 0.65371 [0.61114, 0.69064] | 0.64410 | 0.90552 |
| gpt-6-astra__T0 | 0.03844 [0.02407, 0.05341] | 0.60829 [0.41062, 0.81249] | 0.22080 [0.17240, 0.27055] | 0.64345 | 0.90229 |
| gpt-6-astra__T1 | 0.13136 [0.12180, 0.14046] | 1.73168 [1.60864, 1.85587] | 0.69020 [0.63182, 0.74738] | 0.64345 | 0.90215 |
| gpt-6-astra__T2 | 0.12624 [0.11819, 0.13508] | 1.33423 [1.26213, 1.41604] | 0.61537 [0.57394, 0.65457] | 0.64345 | 0.88687 |
| gpt-6-astra__T3 | 0.12147 [0.11338, 0.13084] | 1.16958 [1.04939, 1.30272] | 0.55561 [0.53096, 0.57769] | 0.64345 | 0.87985 |
| gpt-6.1-sol__T0 | 0.04743 [0.03071, 0.06515] | 0.70994 [0.48464, 0.95223] | 0.25396 [0.19725, 0.31370] | 0.60835 | 0.82055 |
| gpt-6.1-sol__T1 | 0.14386 [0.13149, 0.15681] | 1.90919 [1.74455, 2.08708] | 0.71597 [0.65794, 0.77260] | 0.60815 | 0.82026 |
| gpt-6.1-sol__T2 | 0.13487 [0.12370, 0.14787] | 1.41491 [1.32389, 1.51823] | 0.63265 [0.58917, 0.67405] | 0.60835 | 0.80699 |
| gpt-6.1-sol__T3 | 0.13752 [0.12562, 0.15137] | 1.30447 [1.16985, 1.45879] | 0.59116 [0.55728, 0.62425] | 0.60835 | 0.79272 |
| CONST | 0.28583 [0.26117, 0.30839] | 2.15448 [2.06959, 2.23321] | 0.80571 [0.76577, 0.84340] | undefined | undefined |
| NOISE_uniform | 0.26339 [0.24344, 0.28178] | 1.79176 [1.79176, 1.79176] | 0.75833 [0.72667, 0.78667] | undefined | undefined |
| ORACLE_task_mean | 0.05258 [0.03426, 0.07288] | 0.61892 [0.44774, 0.79465] | 0.26100 [0.21661, 0.30642] | 0.79854 | 0.69469 |
| STRONG_length_CE | 0.18713 [0.17147, 0.20114] | 1.68603 [1.63397, 1.73367] | 0.70775 [0.65947, 0.75418] | 0.38963 | 0.42299 |
| CACHED_argon__T0 | 0.03788 [0.02526, 0.05096] | 0.57985 [0.42108, 0.74132] | 0.23190 [0.18657, 0.27823] | 0.57149 | 0.90402 |
| CACHED_argon__T1 | 0.12726 [0.11403, 0.14045] | 1.66172 [1.51673, 1.80689] | 0.67563 [0.60178, 0.74561] | 0.57222 | 0.90442 |
| CACHED_argon__T2 | 0.10470 [0.09450, 0.11611] | 1.17095 [1.08814, 1.25847] | 0.55290 [0.49508, 0.60499] | 0.57149 | 0.89620 |
| CACHED_argon__T3 | 0.11850 [0.10733, 0.13129] | 1.14662 [1.04576, 1.24814] | 0.55196 [0.51145, 0.58885] | 0.57149 | 0.89019 |
| CACHED_astra_1202__T0 | 0.03861 [0.02402, 0.05393] | 0.61894 [0.40846, 0.83810] | 0.21202 [0.15696, 0.26895] | 0.62303 | 0.90466 |
| CACHED_astra_1202__T1 | 0.13205 [0.12285, 0.14126] | 1.76222 [1.64097, 1.89044] | 0.69718 [0.63955, 0.75443] | 0.62303 | 0.90457 |
| CACHED_astra_1202__T2 | 0.12675 [0.11935, 0.13515] | 1.34651 [1.28136, 1.42254] | 0.62036 [0.57765, 0.66124] | 0.62303 | 0.89211 |
| CACHED_astra_1202__T3 | 0.12692 [0.11990, 0.13498] | 1.20001 [1.09337, 1.31977] | 0.57128 [0.54522, 0.59514] | 0.62303 | 0.88216 |
| CACHED_astra__T0 | 0.03812 [0.02356, 0.05329] | 0.61404 [0.40067, 0.83208] | 0.20535 [0.14883, 0.26330] | 0.66417 | 0.90955 |
| CACHED_astra__T1 | 0.12880 [0.11993, 0.13755] | 1.70802 [1.59164, 1.83020] | 0.68676 [0.62844, 0.74432] | 0.66417 | 0.90945 |
| CACHED_astra__T2 | 0.12366 [0.11663, 0.13165] | 1.32302 [1.25991, 1.39745] | 0.61345 [0.57150, 0.65358] | 0.66417 | 0.89768 |
| CACHED_astra__T3 | 0.12275 [0.11553, 0.13084] | 1.17124 [1.06369, 1.29160] | 0.56101 [0.53615, 0.58353] | 0.66417 | 0.88759 |
| CACHED_opus__T0 | 0.04173 [0.03402, 0.04987] | 0.64596 [0.54455, 0.74953] | 0.29547 [0.26600, 0.32330] | 0.53617 | 0.91894 |
| CACHED_opus__T1 | 0.11976 [0.10791, 0.13101] | 1.48002 [1.37507, 1.58088] | 0.63476 [0.56073, 0.70563] | 0.53824 | 0.91900 |
| CACHED_opus__T2 | 0.10956 [0.10225, 0.11681] | 1.19324 [1.14669, 1.23979] | 0.56403 [0.50962, 0.61526] | 0.53617 | 0.91966 |
| CACHED_opus__T3 | 0.15821 [0.14560, 0.16991] | 1.38434 [1.34985, 1.42179] | 0.64133 [0.59610, 0.68150] | 0.53548 | 0.91137 |

### native_main__loto25

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| claude-opus-5-5__T0 | 0.04118 [0.03174, 0.05119] | 0.63477 [0.51626, 0.75693] | 0.28247 [0.25057, 0.31627] | 0.64410 | 0.91302 |
| claude-opus-5-5__T1 | 0.04129 [0.02976, 0.05338] | 0.63084 [0.48622, 0.78089] | 0.27301 [0.23927, 0.30861] | 0.60506 | 0.90709 |
| claude-opus-5-5__T2 | 0.03707 [0.02433, 0.05073] | 0.59567 [0.42279, 0.77460] | 0.22376 [0.18399, 0.26749] | 0.58965 | 0.90753 |
| claude-opus-5-5__T3 | 0.03895 [0.02597, 0.05288] | 0.61697 [0.44464, 0.79428] | 0.24647 [0.19851, 0.29744] | 0.58614 | 0.90517 |
| gpt-6-astra__T0 | 0.03844 [0.02407, 0.05341] | 0.60829 [0.41062, 0.81249] | 0.22080 [0.17240, 0.27055] | 0.64345 | 0.90229 |
| gpt-6-astra__T1 | 0.03788 [0.02377, 0.05251] | 0.59401 [0.40399, 0.78880] | 0.21484 [0.16673, 0.26396] | 0.63278 | 0.90093 |
| gpt-6-astra__T2 | 0.03654 [0.02330, 0.05007] | 0.59498 [0.40986, 0.78458] | 0.21708 [0.17421, 0.26326] | 0.53432 | 0.91021 |
| gpt-6-astra__T3 | 0.03845 [0.02479, 0.05231] | 0.60657 [0.42642, 0.78828] | 0.24027 [0.19257, 0.29222] | 0.52817 | 0.89908 |
| gpt-6.1-sol__T0 | 0.04743 [0.03071, 0.06515] | 0.70994 [0.48464, 0.95223] | 0.25396 [0.19725, 0.31370] | 0.60835 | 0.82055 |
| gpt-6.1-sol__T1 | 0.04594 [0.02961, 0.06345] | 0.67465 [0.46586, 0.89163] | 0.24437 [0.18959, 0.30201] | 0.59823 | 0.81650 |
| gpt-6.1-sol__T2 | 0.04301 [0.02734, 0.05975] | 0.66144 [0.45913, 0.87347] | 0.23928 [0.19171, 0.29025] | 0.51741 | 0.82905 |
| gpt-6.1-sol__T3 | 0.04430 [0.02853, 0.06114] | 0.65724 [0.46361, 0.85259] | 0.25482 [0.20394, 0.30994] | 0.52059 | 0.81724 |
| CONST | 0.07404 [0.04665, 0.10507] | 0.90378 [0.64835, 1.18023] | 0.36136 [0.30674, 0.42276] | -0.81883 | -0.69200 |
| NOISE_uniform | 0.26339 [0.24344, 0.28178] | 1.79176 [1.79176, 1.79176] | 0.75833 [0.72667, 0.78667] | undefined | undefined |
| ORACLE_task_mean | 0.05258 [0.03426, 0.07288] | 0.61892 [0.44774, 0.79465] | 0.26100 [0.21661, 0.30642] | 0.79854 | 0.69469 |
| STRONG_length_CE | 0.06944 [0.04292, 0.09954] | 0.87344 [0.61789, 1.15258] | 0.34556 [0.28844, 0.40912] | -0.38101 | 0.32001 |
| CACHED_argon__T0 | 0.03788 [0.02526, 0.05096] | 0.57985 [0.42108, 0.74132] | 0.23190 [0.18657, 0.27823] | 0.57149 | 0.90402 |
| CACHED_argon__T1 | 0.03877 [0.02555, 0.05234] | 0.59074 [0.42135, 0.76063] | 0.23460 [0.18739, 0.28207] | 0.56031 | 0.89973 |
| CACHED_argon__T2 | 0.03852 [0.02459, 0.05341] | 0.61853 [0.42927, 0.81863] | 0.23586 [0.19031, 0.28368] | 0.50119 | 0.89904 |
| CACHED_argon__T3 | 0.04033 [0.02635, 0.05500] | 0.63330 [0.45340, 0.81740] | 0.25879 [0.20859, 0.30970] | 0.49738 | 0.89449 |
| CACHED_astra_1202__T0 | 0.03861 [0.02402, 0.05393] | 0.61894 [0.40846, 0.83810] | 0.21202 [0.15696, 0.26895] | 0.62303 | 0.90466 |
| CACHED_astra_1202__T1 | 0.03866 [0.02407, 0.05394] | 0.61684 [0.40900, 0.83381] | 0.21138 [0.15700, 0.26752] | 0.61397 | 0.90154 |
| CACHED_astra_1202__T2 | 0.03639 [0.02305, 0.05020] | 0.59574 [0.40847, 0.79101] | 0.21600 [0.17545, 0.26084] | 0.50831 | 0.91102 |
| CACHED_astra_1202__T3 | 0.03817 [0.02453, 0.05202] | 0.60645 [0.42428, 0.79065] | 0.23871 [0.19260, 0.28947] | 0.50545 | 0.90025 |
| CACHED_astra__T0 | 0.03812 [0.02356, 0.05329] | 0.61404 [0.40067, 0.83208] | 0.20535 [0.14883, 0.26330] | 0.66417 | 0.90955 |
| CACHED_astra__T1 | 0.03817 [0.02357, 0.05327] | 0.61441 [0.40219, 0.83096] | 0.20465 [0.14899, 0.26187] | 0.65569 | 0.90603 |
| CACHED_astra__T2 | 0.03600 [0.02282, 0.04966] | 0.58799 [0.40206, 0.78164] | 0.21182 [0.17022, 0.25733] | 0.56848 | 0.91353 |
| CACHED_astra__T3 | 0.03778 [0.02415, 0.05153] | 0.59837 [0.41795, 0.78085] | 0.23436 [0.18749, 0.28577] | 0.56696 | 0.90155 |
| CACHED_opus__T0 | 0.04173 [0.03402, 0.04987] | 0.64596 [0.54455, 0.74953] | 0.29547 [0.26600, 0.32330] | 0.53617 | 0.91894 |
| CACHED_opus__T1 | 0.04243 [0.03130, 0.05413] | 0.70677 [0.51674, 0.95294] | 0.28934 [0.25925, 0.32042] | 0.48237 | 0.91255 |
| CACHED_opus__T2 | 0.03598 [0.02395, 0.04878] | 0.59571 [0.42826, 0.77090] | 0.22922 [0.19374, 0.26928] | 0.44736 | 0.91875 |
| CACHED_opus__T3 | 0.03812 [0.02579, 0.05097] | 0.61878 [0.45140, 0.78875] | 0.25474 [0.21185, 0.30146] | 0.44167 | 0.91721 |

### native_main__sealed10

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| claude-opus-5-5__T0 | 0.03011 [0.02040, 0.04224] | 0.49631 [0.36341, 0.66623] | 0.29542 [0.25474, 0.33942] | 0.39893 | 0.90530 |
| claude-opus-5-5__T1 | 0.02793 [0.01504, 0.04398] | 0.46693 [0.30236, 0.67515] | 0.26973 [0.22611, 0.31957] | 0.39615 | 0.90631 |
| claude-opus-5-5__T2 | 0.03211 [0.00938, 0.06240] | 0.56435 [0.22418, 1.02210] | 0.23879 [0.17206, 0.31903] | 0.39893 | 0.87972 |
| claude-opus-5-5__T3 | 0.02653 [0.01168, 0.04561] | 0.45413 [0.24990, 0.71834] | 0.25297 [0.19200, 0.33121] | 0.39893 | 0.90655 |
| gpt-6-astra__T0 | 0.02078 [0.00391, 0.04245] | 0.35796 [0.13322, 0.64445] | 0.17046 [0.10600, 0.25367] | 0.48023 | 0.92089 |
| gpt-6-astra__T1 | 0.02185 [0.00372, 0.04572] | 0.36889 [0.13049, 0.67476] | 0.17075 [0.10421, 0.25698] | 0.48023 | 0.92089 |
| gpt-6-astra__T2 | 0.02983 [0.00649, 0.06095] | 0.53662 [0.19220, 0.99577] | 0.21771 [0.15822, 0.30060] | 0.48023 | 0.90543 |
| gpt-6-astra__T3 | 0.02657 [0.00762, 0.05274] | 0.43125 [0.20686, 0.72295] | 0.22947 [0.16996, 0.31043] | 0.48023 | 0.90997 |
| gpt-6.1-sol__T0 | 0.03948 [0.00928, 0.07277] | 0.52870 [0.19923, 0.89347] | 0.23821 [0.13550, 0.35646] | 0.48500 | 0.59248 |
| gpt-6.1-sol__T1 | 0.03788 [0.00799, 0.07093] | 0.51128 [0.18161, 0.88134] | 0.22584 [0.12526, 0.33916] | 0.48500 | 0.59287 |
| gpt-6.1-sol__T2 | 0.03763 [0.00808, 0.07077] | 0.59972 [0.20555, 1.06898] | 0.24500 [0.16165, 0.34104] | 0.48500 | 0.61775 |
| gpt-6.1-sol__T3 | 0.03817 [0.00958, 0.06984] | 0.53745 [0.22530, 0.87490] | 0.26231 [0.17815, 0.35910] | 0.48500 | 0.60524 |
| CONST | 0.05582 [0.03403, 0.08784] | 0.73407 [0.47687, 1.07506] | 0.38456 [0.35417, 0.42585] | undefined | undefined |
| NOISE_uniform | 0.28528 [0.25917, 0.30472] | 1.79176 [1.79176, 1.79176] | 0.80000 [0.76667, 0.82917] | undefined | undefined |
| ORACLE_task_mean | 0.03512 [0.01334, 0.06723] | 0.40272 [0.20564, 0.64238] | 0.21975 [0.16468, 0.28546] | 0.66298 | 0.63727 |
| STRONG_length_CE | 0.05172 [0.02964, 0.08269] | 0.74188 [0.44303, 1.14272] | 0.36870 [0.33266, 0.41614] | 0.42676 | 0.71755 |
| CACHED_argon__T0 | 0.02201 [0.00712, 0.04044] | 0.38244 [0.17881, 0.63142] | 0.20208 [0.13341, 0.27858] | 0.43931 | 0.92564 |
| CACHED_argon__T1 | 0.02302 [0.00612, 0.04496] | 0.38806 [0.16234, 0.67397] | 0.19792 [0.12298, 0.28393] | 0.43931 | 0.92608 |
| CACHED_argon__T2 | 0.02970 [0.00612, 0.06147] | 0.53027 [0.17599, 1.00626] | 0.21558 [0.13890, 0.30973] | 0.43931 | 0.92495 |
| CACHED_argon__T3 | 0.02479 [0.00775, 0.04739] | 0.42116 [0.20187, 0.70015] | 0.22945 [0.15929, 0.31909] | 0.43931 | 0.92995 |
| CACHED_astra_1202__T0 | 0.02399 [0.00471, 0.04849] | 0.39096 [0.12658, 0.72387] | 0.16921 [0.08699, 0.26783] | 0.51095 | 0.89372 |
| CACHED_astra_1202__T1 | 0.02463 [0.00578, 0.04882] | 0.40806 [0.15712, 0.72660] | 0.19017 [0.11883, 0.27477] | 0.51095 | 0.89372 |
| CACHED_astra_1202__T2 | 0.03110 [0.00799, 0.06203] | 0.55205 [0.20965, 1.01332] | 0.22524 [0.16581, 0.30191] | 0.51095 | 0.87365 |
| CACHED_astra_1202__T3 | 0.02902 [0.00933, 0.05568] | 0.45296 [0.22741, 0.74267] | 0.24224 [0.17965, 0.32629] | 0.51095 | 0.86633 |
| CACHED_astra__T0 | 0.02405 [0.00423, 0.04945] | 0.40006 [0.11718, 0.77447] | 0.16408 [0.07763, 0.26946] | 0.53970 | 0.89807 |
| CACHED_astra__T1 | 0.02459 [0.00534, 0.04962] | 0.41730 [0.15280, 0.76711] | 0.18665 [0.11189, 0.27589] | 0.53970 | 0.89807 |
| CACHED_astra__T2 | 0.03062 [0.00766, 0.06162] | 0.54288 [0.20452, 1.00105] | 0.21943 [0.15679, 0.29874] | 0.53970 | 0.86981 |
| CACHED_astra__T3 | 0.02877 [0.00884, 0.05580] | 0.44371 [0.22148, 0.73528] | 0.23542 [0.17027, 0.32005] | 0.53970 | 0.86057 |
| CACHED_opus__T0 | 0.03393 [0.02531, 0.04547] | 0.53860 [0.41734, 0.70173] | 0.32500 [0.28983, 0.36259] | 0.26051 | 0.89340 |
| CACHED_opus__T1 | 0.03098 [0.01775, 0.04817] | 0.50243 [0.33812, 0.71488] | 0.29428 [0.25282, 0.34416] | 0.25768 | 0.89418 |
| CACHED_opus__T2 | 0.03350 [0.01064, 0.06444] | 0.58623 [0.24573, 1.04109] | 0.25364 [0.18695, 0.33528] | 0.25904 | 0.86957 |
| CACHED_opus__T3 | 0.02839 [0.01333, 0.04799] | 0.47611 [0.27465, 0.74088] | 0.27020 [0.21071, 0.34988] | 0.25904 | 0.89388 |

### old__cross_from_other

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| claude-opus-5-5__T0 | 0.13263 [0.10364, 0.16609] | 1.52795 [1.28934, 1.79636] | 0.49858 [0.43320, 0.56827] | 0.62846 | 0.70138 |
| claude-opus-5-5__T1 | 0.15162 [0.11709, 0.19044] | 1.69904 [1.41362, 2.01407] | 0.54607 [0.47586, 0.61840] | 0.61936 | 0.69925 |
| claude-opus-5-5__T2 | 0.23636 [0.18096, 0.29406] | 4.09395 [3.19595, 4.96652] | 0.69846 [0.59643, 0.79676] | 0.62195 | 0.54682 |
| claude-opus-5-5__T3 | 0.23618 [0.18046, 0.29427] | 14.35813 [10.30966, 18.31520] | 0.69228 [0.59201, 0.78964] | 0.62803 | 0.57869 |
| gpt-6-astra__T0 | 0.18117 [0.13122, 0.23877] | 2.23496 [1.75103, 2.75368] | 0.56236 [0.46846, 0.65737] | 0.64604 | 0.63391 |
| gpt-6-astra__T1 | 0.17174 [0.12480, 0.22399] | 2.14161 [1.65362, 2.68263] | 0.52941 [0.43668, 0.62497] | 0.64584 | 0.63391 |
| gpt-6-astra__T2 | 0.24480 [0.18742, 0.30295] | 4.17407 [3.26896, 5.03875] | 0.69494 [0.58705, 0.79627] | 0.65222 | 0.64265 |
| gpt-6-astra__T3 | 0.24621 [0.18874, 0.30447] | 14.60859 [10.58939, 18.50406] | 0.69240 [0.58670, 0.79207] | 0.64604 | 0.64101 |
| gpt-6.1-sol__T0 | 0.16355 [0.12331, 0.20584] | 2.13053 [1.68295, 2.60292] | 0.54573 [0.45201, 0.64164] | 0.71333 | 0.74704 |
| gpt-6.1-sol__T1 | 0.16525 [0.12501, 0.20742] | 2.11451 [1.67239, 2.58637] | 0.53393 [0.44460, 0.62407] | 0.71291 | 0.74640 |
| gpt-6.1-sol__T2 | 0.23973 [0.17986, 0.30048] | 4.01104 [3.09237, 4.90514] | 0.67490 [0.56412, 0.78057] | 0.71673 | 0.74243 |
| gpt-6.1-sol__T3 | 0.23982 [0.17995, 0.30055] | 14.37704 [10.32345, 18.34079] | 0.67073 [0.56127, 0.77573] | 0.71281 | 0.74276 |
| CONST | 0.33231 [0.24957, 0.41592] | 3.45382 [2.74760, 4.13210] | 0.75652 [0.65985, 0.84227] | undefined | undefined |
| NOISE_uniform | 0.17607 [0.15326, 0.20037] | 1.79176 [1.79176, 1.79176] | 0.68667 [0.66444, 0.70889] | undefined | undefined |
| ORACLE_task_mean | 0.07499 [0.06518, 0.08664] | 1.00298 [0.91207, 1.08759] | 0.32833 [0.29019, 0.36648] | 0.93997 | 0.94811 |
| STRONG_length_CE | 0.22545 [0.15932, 0.29688] | 3.89105 [2.96264, 4.80231] | 0.65533 [0.55337, 0.75875] | 0.54378 | 0.62403 |
| CACHED_argon__T0 | 0.13288 [0.09948, 0.17061] | 1.62564 [1.30544, 1.99443] | 0.48135 [0.40587, 0.56163] | 0.75212 | 0.75095 |
| CACHED_argon__T1 | 0.14160 [0.10639, 0.18155] | 1.70641 [1.36388, 2.09470] | 0.50283 [0.43198, 0.58223] | 0.75021 | 0.74961 |
| CACHED_argon__T2 | 0.23008 [0.17300, 0.28844] | 3.99118 [3.07348, 4.88968] | 0.66910 [0.56199, 0.77282] | 0.72871 | 0.73571 |
| CACHED_argon__T3 | 0.23207 [0.17499, 0.29048] | 14.34061 [10.27249, 18.29897] | 0.67152 [0.56766, 0.77234] | 0.75179 | 0.74437 |
| CACHED_astra_1202__T0 | 0.17846 [0.12975, 0.23346] | 2.41238 [1.89051, 2.95688] | 0.56944 [0.47323, 0.66625] | 0.66549 | 0.67661 |
| CACHED_astra_1202__T1 | 0.17193 [0.12488, 0.22464] | 2.28820 [1.76096, 2.85250] | 0.53577 [0.43784, 0.63407] | 0.66721 | 0.67661 |
| CACHED_astra_1202__T2 | 0.23912 [0.17970, 0.29940] | 4.09159 [3.15662, 4.97843] | 0.68241 [0.56962, 0.78886] | 0.68232 | 0.67405 |
| CACHED_astra_1202__T3 | 0.23582 [0.17642, 0.29578] | 14.52747 [10.47913, 18.48172] | 0.67224 [0.56108, 0.77739] | 0.66702 | 0.68680 |
| CACHED_astra__T0 | 0.18479 [0.13543, 0.24023] | 2.35229 [1.84780, 2.88792] | 0.57572 [0.47918, 0.67184] | 0.62506 | 0.63741 |
| CACHED_astra__T1 | 0.17708 [0.12909, 0.23066] | 2.21852 [1.70726, 2.76299] | 0.54114 [0.44243, 0.64046] | 0.62506 | 0.63741 |
| CACHED_astra__T2 | 0.24187 [0.18370, 0.30156] | 4.16784 [3.26161, 5.03770] | 0.69322 [0.58569, 0.79537] | 0.61683 | 0.63260 |
| CACHED_astra__T3 | 0.23734 [0.17938, 0.29681] | 14.62167 [10.60380, 18.52467] | 0.67804 [0.57075, 0.78106] | 0.62526 | 0.65030 |
| CACHED_opus__T0 | 0.13074 [0.10173, 0.16427] | 1.51815 [1.27139, 1.79203] | 0.49516 [0.42489, 0.56791] | 0.65483 | 0.72644 |
| CACHED_opus__T1 | 0.15351 [0.11783, 0.19263] | 1.78752 [1.47755, 2.12312] | 0.55050 [0.47770, 0.62507] | 0.65022 | 0.72462 |
| CACHED_opus__T2 | 0.23491 [0.17907, 0.29309] | 4.06676 [3.17230, 4.94670] | 0.69311 [0.58809, 0.79352] | 0.64277 | 0.57297 |
| CACHED_opus__T3 | 0.23421 [0.17775, 0.29294] | 14.34487 [10.28859, 18.30685] | 0.68570 [0.58217, 0.78496] | 0.65470 | 0.60209 |

### old__loto25

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| claude-opus-5-5__T0 | 0.13263 [0.10364, 0.16609] | 1.52795 [1.28934, 1.79636] | 0.49858 [0.43320, 0.56827] | 0.62846 | 0.70138 |
| claude-opus-5-5__T1 | 0.12922 [0.10654, 0.15524] | 1.50440 [1.32926, 1.69996] | 0.50613 [0.44514, 0.56718] | 0.56170 | 0.67530 |
| claude-opus-5-5__T2 | 0.13524 [0.11199, 0.16210] | 1.54969 [1.40338, 1.71247] | 0.54077 [0.49023, 0.59352] | 0.54545 | 0.65327 |
| claude-opus-5-5__T3 | 0.13637 [0.11241, 0.16456] | 1.60931 [1.40549, 1.87680] | 0.54373 [0.49177, 0.59650] | 0.54798 | 0.64378 |
| gpt-6-astra__T0 | 0.18117 [0.13122, 0.23877] | 2.23496 [1.75103, 2.75368] | 0.56236 [0.46846, 0.65737] | 0.64604 | 0.63391 |
| gpt-6-astra__T1 | 0.15549 [0.11287, 0.20935] | 1.88287 [1.47794, 2.32541] | 0.49267 [0.40562, 0.57786] | 0.62332 | 0.61392 |
| gpt-6-astra__T2 | 0.13761 [0.10808, 0.17886] | 1.59928 [1.38610, 1.90776] | 0.53048 [0.48598, 0.57704] | 0.56534 | 0.59578 |
| gpt-6-astra__T3 | 0.13436 [0.10756, 0.17217] | 1.80321 [1.38618, 2.52058] | 0.52566 [0.48639, 0.56697] | 0.57303 | 0.60485 |
| gpt-6.1-sol__T0 | 0.16355 [0.12331, 0.20584] | 2.13053 [1.68295, 2.60292] | 0.54573 [0.45201, 0.64164] | 0.71333 | 0.74704 |
| gpt-6.1-sol__T1 | 0.13068 [0.10347, 0.16239] | 1.73170 [1.42740, 2.06586] | 0.49849 [0.42137, 0.57552] | 0.69317 | 0.74007 |
| gpt-6.1-sol__T2 | 0.11624 [0.09524, 0.14189] | 1.41190 [1.24763, 1.60925] | 0.47144 [0.42055, 0.52205] | 0.67991 | 0.73990 |
| gpt-6.1-sol__T3 | 0.10900 [0.09102, 0.13157] | 1.50227 [1.22076, 1.95880] | 0.45348 [0.41092, 0.49600] | 0.67172 | 0.76778 |
| CONST | 0.18248 [0.15225, 0.21466] | 1.84742 [1.74070, 1.96308] | 0.67440 [0.63220, 0.71647] | -0.93753 | -0.93098 |
| NOISE_uniform | 0.17607 [0.15326, 0.20037] | 1.79176 [1.79176, 1.79176] | 0.68667 [0.66444, 0.70889] | undefined | undefined |
| ORACLE_task_mean | 0.07499 [0.06518, 0.08664] | 1.00298 [0.91207, 1.08759] | 0.32833 [0.29019, 0.36648] | 0.93997 | 0.94811 |
| STRONG_length_CE | 0.14525 [0.11020, 0.19478] | 1.66522 [1.41433, 2.03566] | 0.57030 [0.51796, 0.62611] | 0.42754 | 0.53274 |
| CACHED_argon__T0 | 0.13288 [0.09948, 0.17061] | 1.62564 [1.30544, 1.99443] | 0.48135 [0.40587, 0.56163] | 0.75212 | 0.75095 |
| CACHED_argon__T1 | 0.12107 [0.09555, 0.15071] | 1.48000 [1.25478, 1.73267] | 0.46921 [0.39815, 0.54059] | 0.69705 | 0.73379 |
| CACHED_argon__T2 | 0.12009 [0.09678, 0.14843] | 1.45853 [1.27480, 1.67964] | 0.48809 [0.43081, 0.54604] | 0.68530 | 0.72838 |
| CACHED_argon__T3 | 0.11718 [0.09542, 0.14406] | 1.53559 [1.27833, 1.93435] | 0.49060 [0.44175, 0.54146] | 0.70071 | 0.73915 |
| CACHED_astra_1202__T0 | 0.17846 [0.12975, 0.23346] | 2.41238 [1.89051, 2.95688] | 0.56944 [0.47323, 0.66625] | 0.66549 | 0.67661 |
| CACHED_astra_1202__T1 | 0.14808 [0.10901, 0.19924] | 1.88246 [1.50299, 2.28445] | 0.50390 [0.41822, 0.58823] | 0.64471 | 0.66355 |
| CACHED_astra_1202__T2 | 0.13146 [0.10389, 0.17285] | 1.55809 [1.34079, 1.89289] | 0.51374 [0.46805, 0.56119] | 0.60483 | 0.64241 |
| CACHED_astra_1202__T3 | 0.12586 [0.10087, 0.16419] | 1.82519 [1.31162, 2.75656] | 0.50027 [0.45865, 0.54438] | 0.60668 | 0.66509 |
| CACHED_astra__T0 | 0.18479 [0.13543, 0.24023] | 2.35229 [1.84780, 2.88792] | 0.57572 [0.47918, 0.67184] | 0.62506 | 0.63741 |
| CACHED_astra__T1 | 0.15680 [0.11503, 0.20990] | 1.93887 [1.53232, 2.37755] | 0.51282 [0.42917, 0.59504] | 0.60631 | 0.62071 |
| CACHED_astra__T2 | 0.13738 [0.10805, 0.17868] | 1.59415 [1.37997, 1.91099] | 0.52786 [0.48183, 0.57579] | 0.56421 | 0.59758 |
| CACHED_astra__T3 | 0.13199 [0.10616, 0.16992] | 1.82445 [1.36378, 2.62519] | 0.51492 [0.47304, 0.55840] | 0.56331 | 0.61838 |
| CACHED_opus__T0 | 0.13074 [0.10173, 0.16427] | 1.51815 [1.27139, 1.79203] | 0.49516 [0.42489, 0.56791] | 0.65483 | 0.72644 |
| CACHED_opus__T1 | 0.12638 [0.10506, 0.15022] | 1.48974 [1.32103, 1.67351] | 0.49931 [0.43639, 0.56083] | 0.60015 | 0.70179 |
| CACHED_opus__T2 | 0.13085 [0.10930, 0.15550] | 1.51713 [1.37498, 1.66975] | 0.52795 [0.47669, 0.58048] | 0.59330 | 0.68192 |
| CACHED_opus__T3 | 0.13216 [0.10970, 0.15829] | 1.57415 [1.37827, 1.82621] | 0.53135 [0.47977, 0.58428] | 0.59604 | 0.67116 |

### old__sealed10

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| claude-opus-5-5__T0 | 0.14143 [0.09519, 0.19512] | 1.54174 [1.15839, 1.96813] | 0.49522 [0.41433, 0.57700] | 0.31607 | 0.48600 |
| claude-opus-5-5__T1 | 0.13716 [0.09863, 0.18292] | 1.56541 [1.30186, 1.85871] | 0.51027 [0.40789, 0.62332] | 0.31607 | 0.48807 |
| claude-opus-5-5__T2 | 0.15309 [0.10749, 0.21259] | 1.67552 [1.44104, 2.00530] | 0.56180 [0.46880, 0.66824] | 0.31607 | 0.45653 |
| claude-opus-5-5__T3 | 0.14667 [0.10211, 0.20177] | 1.70299 [1.31629, 2.32271] | 0.53192 [0.43505, 0.64160] | 0.31607 | 0.42402 |
| gpt-6-astra__T0 | 0.18481 [0.09322, 0.29913] | 1.99893 [1.26580, 2.71837] | 0.51508 [0.36272, 0.65971] | 0.37705 | 0.37780 |
| gpt-6-astra__T1 | 0.16452 [0.09308, 0.27768] | 1.83958 [1.31401, 2.48305] | 0.50314 [0.38488, 0.62709] | 0.38589 | 0.39035 |
| gpt-6-astra__T2 | 0.15157 [0.09128, 0.24948] | 1.70880 [1.23778, 2.48693] | 0.50009 [0.40220, 0.60230] | 0.37705 | 0.42025 |
| gpt-6-astra__T3 | 0.13769 [0.08349, 0.22785] | 2.09259 [1.10551, 3.88645] | 0.44323 [0.36089, 0.53261] | 0.37705 | 0.45444 |
| gpt-6.1-sol__T0 | 0.14595 [0.08574, 0.20848] | 1.75075 [1.11050, 2.39530] | 0.46034 [0.31991, 0.58864] | 0.55138 | 0.60367 |
| gpt-6.1-sol__T1 | 0.13243 [0.08631, 0.19398] | 1.62215 [1.20097, 2.10794] | 0.47070 [0.33812, 0.60631] | 0.55329 | 0.61702 |
| gpt-6.1-sol__T2 | 0.12698 [0.09010, 0.17966] | 1.51273 [1.24479, 1.90495] | 0.48754 [0.41263, 0.56871] | 0.55223 | 0.64337 |
| gpt-6.1-sol__T3 | 0.11260 [0.08125, 0.15713] | 1.62696 [1.09203, 2.51329] | 0.41933 [0.35806, 0.47833] | 0.55223 | 0.67650 |
| CONST | 0.17263 [0.12171, 0.23088] | 1.77147 [1.59756, 1.96956] | 0.63803 [0.55342, 0.73077] | undefined | undefined |
| NOISE_uniform | 0.17370 [0.13296, 0.22037] | 1.79176 [1.79176, 1.79176] | 0.67778 [0.62778, 0.72778] | undefined | undefined |
| ORACLE_task_mean | 0.07226 [0.05601, 0.08998] | 0.95597 [0.76345, 1.12198] | 0.29537 [0.23519, 0.35787] | 0.91913 | 0.96217 |
| STRONG_length_CE | 0.14148 [0.11291, 0.17182] | 1.60236 [1.51729, 1.69048] | 0.59607 [0.52265, 0.67310] | 0.74677 | 0.77937 |
| CACHED_argon__T0 | 0.14084 [0.08789, 0.19492] | 1.60112 [1.10459, 2.08884] | 0.46122 [0.35477, 0.56511] | 0.58125 | 0.56445 |
| CACHED_argon__T1 | 0.12908 [0.08377, 0.18714] | 1.54470 [1.16923, 1.98206] | 0.46181 [0.32967, 0.59792] | 0.58755 | 0.57373 |
| CACHED_argon__T2 | 0.13318 [0.08994, 0.19616] | 1.55984 [1.24756, 2.03235] | 0.50123 [0.40698, 0.60750] | 0.58125 | 0.59234 |
| CACHED_argon__T3 | 0.12585 [0.08762, 0.18337] | 1.66446 [1.19225, 2.47232] | 0.46901 [0.38082, 0.56386] | 0.58125 | 0.59769 |
| CACHED_astra_1202__T0 | 0.18279 [0.09435, 0.28953] | 2.25715 [1.36564, 3.18498] | 0.51218 [0.35044, 0.66030] | 0.35769 | 0.38229 |
| CACHED_astra_1202__T1 | 0.16124 [0.09091, 0.26855] | 1.80046 [1.28605, 2.38902] | 0.48749 [0.34342, 0.62925] | 0.36264 | 0.40460 |
| CACHED_astra_1202__T2 | 0.15165 [0.09219, 0.24778] | 1.72120 [1.25742, 2.49223] | 0.50600 [0.41689, 0.60324] | 0.36020 | 0.42574 |
| CACHED_astra_1202__T3 | 0.13537 [0.08214, 0.22280] | 2.14648 [1.08740, 4.07821] | 0.43472 [0.35728, 0.52374] | 0.35769 | 0.47292 |
| CACHED_astra__T0 | 0.18367 [0.09285, 0.29635] | 2.07431 [1.29157, 2.86057] | 0.51148 [0.34980, 0.66153] | 0.33197 | 0.39523 |
| CACHED_astra__T1 | 0.16292 [0.09100, 0.27491] | 1.85558 [1.29560, 2.50983] | 0.48828 [0.35557, 0.62442] | 0.33197 | 0.40758 |
| CACHED_astra__T2 | 0.15085 [0.09112, 0.24722] | 1.71041 [1.24186, 2.48753] | 0.49985 [0.40555, 0.59981] | 0.33197 | 0.43319 |
| CACHED_astra__T3 | 0.13459 [0.08057, 0.22321] | 2.17290 [1.06901, 4.18525] | 0.42987 [0.34901, 0.52225] | 0.33197 | 0.48079 |
| CACHED_opus__T0 | 0.14053 [0.09321, 0.19694] | 1.54036 [1.12568, 1.99101] | 0.49744 [0.40878, 0.59034] | 0.35712 | 0.53834 |
| CACHED_opus__T1 | 0.13263 [0.09612, 0.17453] | 1.52736 [1.28340, 1.79369] | 0.49943 [0.39917, 0.60925] | 0.35487 | 0.53894 |
| CACHED_opus__T2 | 0.14542 [0.10260, 0.19783] | 1.61549 [1.37686, 1.91584] | 0.54404 [0.45488, 0.64632] | 0.35712 | 0.50628 |
| CACHED_opus__T3 | 0.14189 [0.09880, 0.19374] | 1.67289 [1.27718, 2.26255] | 0.51091 [0.41162, 0.61597] | 0.35712 | 0.47216 |

## Prospective standardized-rating sensitivity T1S

Both human empirical distributions and raw predictions are mapped to the common 0–5 support using only other-task human mean/SD. These are transformed targets, not additional human ratings. Scores have a different estimand and do not decide H1/H2. See AMENDMENTS.md.

### native_main

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| claude-opus-5-5__T0 | 0.05010 [0.03913, 0.06170] | 0.73285 [0.61661, 0.85382] | 0.25843 [0.22369, 0.29465] | 0.68132 | 0.87439 |
| gpt-6-astra__T0 | 0.04599 [0.03068, 0.06196] | 0.69572 [0.51418, 0.88047] | 0.19544 [0.15707, 0.23498] | 0.69397 | 0.88330 |
| gpt-6.1-sol__T0 | 0.05378 [0.03746, 0.07073] | 0.78541 [0.58833, 0.98855] | 0.23274 [0.18379, 0.28562] | 0.67599 | 0.82219 |
| CONST | 0.07856 [0.05243, 0.10737] | 0.94898 [0.72537, 1.19411] | 0.34297 [0.29416, 0.39772] | -0.22601 | -0.19896 |
| STRONG_length_CE | 0.07377 [0.04820, 0.10251] | 0.91416 [0.68919, 1.16208] | 0.32689 [0.27596, 0.38415] | 0.08162 | 0.37491 |

### old

| Method | RPS [95% interval] | CE [95% interval] | TVD [95% interval] | Spearman | Pearson |
|---|---|---|---|---|---|
| claude-opus-5-5__T0 | 0.09610 [0.07992, 0.11530] | 1.28423 [1.13196, 1.46694] | 0.34941 [0.28541, 0.41877] | 0.66201 | 0.72884 |
| gpt-6-astra__T0 | 0.11698 [0.08940, 0.15115] | 1.66775 [1.35581, 2.01545] | 0.38155 [0.29307, 0.47298] | 0.67352 | 0.65624 |
| gpt-6.1-sol__T0 | 0.10602 [0.08551, 0.12792] | 1.58335 [1.30561, 1.88790] | 0.36719 [0.28167, 0.45483] | 0.73139 | 0.76783 |
| CONST | 0.12565 [0.10592, 0.14667] | 1.53278 [1.40253, 1.67348] | 0.48984 [0.43223, 0.54878] | 0.36147 | 0.58260 |
| STRONG_length_CE | 0.10286 [0.08075, 0.13438] | 1.39870 [1.17658, 1.73670] | 0.40508 [0.34844, 0.47060] | 0.47236 | 0.58210 |

## Coverage, tokens and cost

```json
{
  "claude-opus-5-5": {
    "failed": 0,
    "ok": 175,
    "unattempted": 0
  },
  "gemini-4-carbon-high": {
    "failed": 6,
    "ok": 43,
    "unattempted": 126
  },
  "gpt-6-astra": {
    "failed": 0,
    "ok": 175,
    "unattempted": 0
  },
  "gpt-6.1-sol": {
    "failed": 0,
    "ok": 175,
    "unattempted": 0
  }
}
```

Aggregate paid-route counted spend (including probes and conservative reservations for errors; total cap $25):
```json
{
  "claude-fable-5-1": {
    "calls": 1,
    "input_tokens": 19,
    "output_tokens": 1,
    "budget_charge_usd": 0.00012
  },
  "claude-opus-5-5": {
    "calls": 154,
    "input_tokens": 2470787,
    "output_tokens": 91823,
    "budget_charge_usd": 5.400689000000002
  },
  "gpt-6.1-sol": {
    "calls": 176,
    "input_tokens": 1719045,
    "output_tokens": 133401,
    "budget_charge_usd": 4.963805999999996
  },
  "gpt-6-astra": {
    "calls": 15,
    "input_tokens": 214801,
    "output_tokens": 14107,
    "budget_charge_usd": 3.0372525
  },
  "gemini-4-carbon-high": {
    "calls": 2,
    "input_tokens": 0,
    "output_tokens": 0,
    "budget_charge_usd": 0.605792
  }
}
```

Total conservative budget charge: **$14.007660 of $25**. Token totals sum returned receipts only: zero reported tokens for an error means unknown usage, not zero consumption. Full per-model included-plan counters, API token counts and receipt limitations:
```json
{
  "as_of": "2026-12-03T09:00:06.325863-08:00",
  "cap_usd": 25,
  "date": "12-03-2026",
  "environment": {
    "host": "skampere1.stanford.edu",
    "numpy": "2.2.6",
    "python": "3.12.3",
    "scipy": "1.17.1",
    "sklearn": "1.9.1"
  },
  "native_including_probes": {
    "claude-fable-5-1": {
      "attempts_with_usage": 1,
      "attempts_without_usage": 0,
      "counters": {
        "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 0,
        "input_tokens": 0,
        "output_tokens": 0
      },
      "recorded_attempts": 1
    },
    "claude-opus-5-5": {
      "attempts_with_usage": 31,
      "attempts_without_usage": 0,
      "counters": {
        "cache_creation_input_tokens": 484348,
        "cache_read_input_tokens": 45529,
        "input_tokens": 46,
        "output_tokens": 12813
      },
      "recorded_attempts": 31
    },
    "gemini-4-argon-high": {
      "attempts_with_usage": 1,
      "attempts_without_usage": 0,
      "counters": {
        "cache_read_tokens": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "thinking_tokens": 0,
        "total_tokens": 0
      },
      "recorded_attempts": 1
    },
    "gemini-4-carbon-high": {
      "attempts_with_usage": 68,
      "attempts_without_usage": 1,
      "counters": {
        "cache_read_tokens": 683533,
        "input_tokens": 310905,
        "output_tokens": 1120371,
        "thinking_tokens": 1108121,
        "total_tokens": 1431276
      },
      "recorded_attempts": 69
    },
    "gpt-6-astra": {
      "attempts_with_usage": 162,
      "attempts_without_usage": 51,
      "counters": {
        "cache_write_input_tokens": 0,
        "cached_input_tokens": 2166272,
        "input_tokens": 5508284,
        "output_tokens": 55579,
        "reasoning_output_tokens": 26060
      },
      "recorded_attempts": 213
    },
    "gpt-6.1-sol": {
      "attempts_with_usage": 0,
      "attempts_without_usage": 1,
      "counters": {},
      "recorded_attempts": 1
    },
    "grok-4.7": {
      "attempts_with_usage": 0,
      "attempts_without_usage": 1,
      "counters": {},
      "recorded_attempts": 1
    }
  },
  "native_limitations": "Original Opus and Carbon drivers were each interrupted once, with up to eight calls in flight per driver. Before immediate checkpointing, each worker could also have one earlier completed attempt not yet saved. Thus up to sixteen started attempts per interrupted driver may lack receipts. Counts above are recorded attempts, not a fabricated exact total. Gemini CLI does not expose token counters in captured responses; interrupted or usage-less attempts have unknown tokens. No paid runner was interrupted.",
  "native_marginal_charge_usd": 0,
  "paid_including_probes_and_errors": {
    "claude-fable-5-1": {
      "budget_charge_usd": 0.00012,
      "calls_with_usage": 1,
      "calls_without_usage": 0,
      "counted_calls": 1,
      "input_tokens": 19,
      "output_tokens_including_thought_when_reported": 1,
      "statuses": {
        "ok": 1
      }
    },
    "claude-opus-5-5": {
      "budget_charge_usd": 5.400689000000002,
      "calls_with_usage": 154,
      "calls_without_usage": 0,
      "counted_calls": 154,
      "input_tokens": 2470787,
      "output_tokens_including_thought_when_reported": 91823,
      "statuses": {
        "ok": 154
      }
    },
    "gemini-4-carbon-high": {
      "budget_charge_usd": 0.605792,
      "calls_with_usage": 0,
      "calls_without_usage": 2,
      "counted_calls": 2,
      "input_tokens": 0,
      "output_tokens_including_thought_when_reported": 0,
      "statuses": {
        "http_error": 2
      }
    },
    "gpt-6-astra": {
      "budget_charge_usd": 3.0372525,
      "calls_with_usage": 15,
      "calls_without_usage": 0,
      "counted_calls": 15,
      "input_tokens": 214801,
      "output_tokens_including_thought_when_reported": 14107,
      "statuses": {
        "ok": 15
      }
    },
    "gpt-6.1-sol": {
      "budget_charge_usd": 4.963805999999996,
      "calls_with_usage": 176,
      "calls_without_usage": 0,
      "counted_calls": 176,
      "input_tokens": 1719045,
      "output_tokens_including_thought_when_reported": 133401,
      "statuses": {
        "ok": 176
      }
    }
  },
  "successful_forecast_harnesses": {
    "claude-opus-5-5": {
      "Stanford gateway OpenAI-compatible API": 153,
      "included-plan native CLI": 22
    },
    "gemini-4-carbon-high": {
      "included-plan native CLI": 43
    },
    "gpt-6-astra": {
      "Stanford gateway OpenAI-compatible API": 14,
      "included-plan native CLI": 161
    },
    "gpt-6.1-sol": {
      "Stanford gateway OpenAI-compatible API": 175
    }
  },
  "token_convention": "Native counter names preserved without conflating cache-read/create tokens. Paid input/output counters are provider usage; failed calls with no usage consume full conservative reservation, not an assertion of actual billing.",
  "total_budget_charge_usd": 14.007659500000011
}
```

Subscription harnesses: Codex CLI gpt-6-astra with high reasoning on the personal included plan; Claude Code claude-opus-5-5 high through the Stanford guarded wrapper; Antigravity CLI gemini-4-carbon-high. Gateway recovery/fallback: Stanford OpenAI-compatible API, claude-opus-5-5, gpt-6-astra and gpt-6.1-sol high, max output 4096. Sol is the requested frontier fallback after Carbon exhausted the item-level retry bound; it uses the identical fresh prompt and training-only selection rule. Gemini direct recovery/pilot: Gemini Developer API gemini-4-carbon, thinking HIGH, max output 8192; its charges include thoughts at the [official standard $4/$20 per-million input/output rate](https://aistudio.google.com/docs/pricing#gemini-4-carbon). Mixed harness is explicitly retained for completed models. Subscription list-price estimates in Claude metadata are not actual API charges. Exact completed-attempt native token counters and partial-call limitations are recorded in results/usage.json; included-plan marginal charge $0. No Vals Claude, overflow, top-up, purchased credits or GPU inference. Failed probes: Sol unavailable in this Codex ChatGPT catalog; Fable required usage credits; Argon/Grok returned no successful token response. Gateway probes and returned model IDs are in gateway_ledger.jsonl. Partial models never enter selection.

Fresh Astra raw old-task dRPS: -0.00131 [-0.06727, 0.06379]. This again does not show a clear raw-transfer win, consistent with the earlier E75/E77/E78 null.

## Comparison with E75–E84

E75/E77/E78 reported native improvement but no clear Astra gain on old tasks, while explicitly noting different rater pools. E84 compared output formats on native items. E87 adds fresh forecasts, an explicit target-pool adaptation test and human disagreement measurements. Differences can result from new forecast draws, training-only model choice, target-pool calibration, and different evaluation frames; cached rows show historical forecasts under E87 estimators. A calibrated improvement would not overturn the earlier raw-transfer null or identify a causal rater effect. E72–E74 human-noise findings are reused as context, not relabelled new data.

Verification: exact deterministic rerun and 1,152 independent score/interval checks passed, along with six scientific unit tests. Repository layout check: E87 registration passes, but the repository-wide check reports other experiment directories; see results/layout_check.json. Other owners’ rows were not modified.

## Caveats and failures

- No crossed rater design: causal task-versus-rater separation is unavailable. Input hashes differ, though related algorithmic topics may remain.
- The H4 rubric inherits conventions developed in prior human-rating studies; zero demonstrations do not guarantee zero historical exposure.
- Human targets are empirical distributions from few raters. Task bootstrap conditions on observed raters and fitted predictions; native and old pool raters are not exchangeable by assumption.
- The baseline criterion establishes predictive improvement against CONST, not full semantic correctness, within-task discrimination or certification-index validity.
- Native identity diagnostics omit 65 newer rating identities; primary score histograms include all 316.
- Opus included-plan quota and Carbon transport failures are retained; exact interrupted-call native token counters are unavailable. No model outcome motivated routing changes.
- Native CLI tool-event streams were not retained; no model-internal execution verification is claimed. Gateway calls and Claude with an empty tool set had no configured tools.
- One fresh successful forecast per artifact, not a repeated-inference variability study.
- Independent mega review is deferred until after 12-07-2026 as requested. See HANDOFF.md for claims to attack.

Reproduce with `scripts/test87.py`, `scripts/analyze87.py --audit`, `scripts/analyze87.py`, then `scripts/report87.py`, using the workspace virtual environment and sibling TTJ checkout. `results/verification.json` records exact rerun comparison. No email or external document was created under the explicit task restriction.
