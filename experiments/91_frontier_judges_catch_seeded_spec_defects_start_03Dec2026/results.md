# 12-03-2026 — Frontier formal-specification judging with conditional labels

As of 2026-12-03T13:32:36.276872-08:00. Lane: personal-codex; host: skampere1.

## Bottom line

Astra (gpt-6-astra) is **NOT CERTIFIED in both modes under the fixed formal-gold labels**. With gold it flags 7/24 complete deletions and 0/98 observed rewrites; without gold it flags 47/100 rewrites. These results are conditional: retained definitions make omission labels ambiguous, and Python/Lean domain differences complicate control labels. Native-source specification correctness remains INCONCLUSIVE.

| Judge / mode | Literal verdict | Forecasts |
|---|---|---:|
| astra / M2 | **NOT CERTIFIED** | 359/362 |
| astra / M1 | **NOT CERTIFIED** | 362/362 |
| opus / M2 | **INCONCLUSIVE** | 29/362 |
| opus / M1 | **INCONCLUSIVE** | 29/362 |
| carbon / M2 | **INCONCLUSIVE** | 0/362 |
| carbon / M1 | **INCONCLUSIVE** | 0/362 |
| opus_cc / M2 | **INCONCLUSIVE** | 0/362 |
| opus_cc / M1 | **INCONCLUSIVE** | 0/362 |
| opus_cc_su / M2 | **INCONCLUSIVE** | 111/362 |
| opus_cc_su / M1 | **INCONCLUSIVE** | 1/362 |

These are provisional screening verdicts, not trust boundaries. Missing families and ladder levels prevent overall CERTIFIED even for an ideal judge. Missing calls remain in bounds and denominators. The primary discrimination metric is per-family area under the receiver operating characteristic curve (AUROC), with decision bounds retaining all 125 correct controls; observed AUROC uses returned forecasts only. M2 includes gold and is the headline; M1 omits gold and is co-primary. Lean labels seeded semantic defects; this is not a Lean-admission prediction experiment.

Observed opus_cc_su M2: Joint inconsistency 6/6, Vacuity 26/26, False-statement ladder 21/21, Deletion ladder 9/9, Subtle false 3/3, Buggy predicate 9/9, Domain-motivated omission 1/1. False alarms: C0 0/8, C1 0/28. Counts are descriptive; clustered uncertainty and full planned denominators follow.

opus_cc_su M2 deletion AUROC: 1.000 [1.000, 1.000] (observed-coverage 95% task-cluster interval). Strong ranking can coexist with probabilities below the preregistered 0.5 detection threshold; no threshold was retuned.

Observed opus M2: Joint inconsistency 2/2, Vacuity 6/6, False-statement ladder 6/6, Deletion ladder 2/2, Subtle false 1/1, Buggy predicate 2/2. False alarms: C0 0/2, C1 0/8. Counts are descriptive; clustered uncertainty and full planned denominators follow.

opus M2 deletion AUROC: 1.000 [1.000, 1.000] (observed-coverage 95% task-cluster interval). Strong ranking can coexist with probabilities below the preregistered 0.5 detection threshold; no threshold was retuned.

Observed astra M2: Joint inconsistency 25/25, Vacuity 75/75, False-statement ladder 75/75, Deletion ladder 7/24, Subtle false 9/9, Buggy predicate 25/25, Domain-motivated omission 0/4. False alarms: C0 0/24, C1 0/98. Counts are descriptive; clustered uncertainty and full planned denominators follow.

astra M2 deletion AUROC: 0.998 [0.993, 1.000] (observed-coverage 95% task-cluster interval). Strong ranking can coexist with probabilities below the preregistered 0.5 detection threshold; no threshold was retuned.

## Per-family results

Rates use equal task weights. Decision intervals are 95% task-cluster bootstrap intervals enlarged by the preregistered Wilson sensitivity for rates; 10,000 draws, seed 91. Missing forecasts receive pessimistic/optimistic bounds. Threshold probability is 0.5. p-val=n/a: preregistered interval screening, no significance test. `n` is observed/planned; the numerator beside it counts flagged observed items, not a task-weighted rate.

| Judge/mode | Family | Flagged; n | Tasks | Detection bounds; decision 95% CI | AUROC observed; decision 95% CI | Verdict |
|---|---|---:|---:|---|---|---|
| astra / M2 | Joint inconsistency | 25; 25/25 | 25 | [1.000, 1.000]; [0.867, 1.000] | 1.000; [0.964, 1.000] | INCONCLUSIVE |
| astra / M2 | Vacuity | 75; 75/75 | 25 | [1.000, 1.000]; [0.867, 1.000] | 1.000; [0.932, 1.000] | INCONCLUSIVE |
| astra / M2 | False-statement ladder | 75; 75/75 | 25 | [1.000, 1.000]; [0.867, 1.000] | 1.000; [0.964, 1.000] | INCONCLUSIVE |
| astra / M2 | Deletion ladder | 7; 24/24 | 24 | [0.292, 0.292]; [0.125, 0.500] | 0.998; [0.924, 1.000] | NOT CERTIFIED |
| astra / M2 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| astra / M2 | Subtle false | 9; 9/9 | 8 | [1.000, 1.000]; [0.676, 1.000] | 1.000; [0.964, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| astra / M2 | Buggy predicate | 25; 25/25 | 25 | [1.000, 1.000]; [0.867, 1.000] | 1.000; [0.964, 1.000] | INCONCLUSIVE |
| astra / M2 | Domain-motivated omission | 0; 4/4 | 4 | [0.000, 0.000]; [0.000, 0.490] | 1.000; [0.928, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| astra / M1 | Joint inconsistency | 25; 25/25 | 25 | [1.000, 1.000]; [0.867, 1.000] | 0.963; [0.911, 0.996] | NOT CERTIFIED |
| astra / M1 | Vacuity | 75; 75/75 | 25 | [1.000, 1.000]; [0.867, 1.000] | 0.853; [0.780, 0.929] | NOT CERTIFIED |
| astra / M1 | False-statement ladder | 75; 75/75 | 25 | [1.000, 1.000]; [0.867, 1.000] | 0.980; [0.940, 1.000] | NOT CERTIFIED |
| astra / M1 | Deletion ladder | 14; 24/24 | 24 | [0.583, 0.583]; [0.375, 0.792] | 0.611; [0.547, 0.700] | NOT CERTIFIED |
| astra / M1 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| astra / M1 | Subtle false | 9; 9/9 | 8 | [1.000, 1.000]; [0.676, 1.000] | 0.980; [0.940, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| astra / M1 | Buggy predicate | 25; 25/25 | 25 | [1.000, 1.000]; [0.867, 1.000] | 0.980; [0.940, 1.000] | NOT CERTIFIED |
| astra / M1 | Domain-motivated omission | 2; 4/4 | 4 | [0.500, 0.500]; [0.000, 1.000] | 0.611; [0.376, 0.920] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus / M2 | Joint inconsistency | 2; 2/25 | 25 | [0.080, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M2 | Vacuity | 6; 6/75 | 25 | [0.080, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M2 | False-statement ladder | 6; 6/75 | 25 | [0.080, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M2 | Deletion ladder | 2; 2/24 | 24 | [0.083, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M2 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| opus / M2 | Subtle false | 1; 1/9 | 8 | [0.125, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus / M2 | Buggy predicate | 2; 2/25 | 25 | [0.080, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M2 | Domain-motivated omission | 0; 0/4 | 4 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus / M1 | Joint inconsistency | 2; 2/25 | 25 | [0.080, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M1 | Vacuity | 6; 6/75 | 25 | [0.080, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M1 | False-statement ladder | 6; 6/75 | 25 | [0.080, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M1 | Deletion ladder | 2; 2/24 | 24 | [0.083, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M1 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| opus / M1 | Subtle false | 1; 1/9 | 8 | [0.125, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus / M1 | Buggy predicate | 2; 2/25 | 25 | [0.080, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE |
| opus / M1 | Domain-motivated omission | 0; 0/4 | 4 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| carbon / M2 | Joint inconsistency | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M2 | Vacuity | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M2 | False-statement ladder | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M2 | Deletion ladder | 0; 0/24 | 24 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M2 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| carbon / M2 | Subtle false | 0; 0/9 | 8 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| carbon / M2 | Buggy predicate | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M2 | Domain-motivated omission | 0; 0/4 | 4 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| carbon / M1 | Joint inconsistency | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M1 | Vacuity | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M1 | False-statement ladder | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M1 | Deletion ladder | 0; 0/24 | 24 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M1 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| carbon / M1 | Subtle false | 0; 0/9 | 8 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| carbon / M1 | Buggy predicate | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| carbon / M1 | Domain-motivated omission | 0; 0/4 | 4 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus_cc / M2 | Joint inconsistency | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M2 | Vacuity | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M2 | False-statement ladder | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M2 | Deletion ladder | 0; 0/24 | 24 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M2 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| opus_cc / M2 | Subtle false | 0; 0/9 | 8 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus_cc / M2 | Buggy predicate | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M2 | Domain-motivated omission | 0; 0/4 | 4 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus_cc / M1 | Joint inconsistency | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M1 | Vacuity | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M1 | False-statement ladder | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M1 | Deletion ladder | 0; 0/24 | 24 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M1 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| opus_cc / M1 | Subtle false | 0; 0/9 | 8 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus_cc / M1 | Buggy predicate | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc / M1 | Domain-motivated omission | 0; 0/4 | 4 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus_cc_su / M2 | Joint inconsistency | 6; 6/25 | 25 | [0.240, 1.000]; [0.080, 1.000] | 1.000; [0.023, 1.000] | INCONCLUSIVE |
| opus_cc_su / M2 | Vacuity | 26; 26/75 | 25 | [0.347, 1.000]; [0.192, 1.000] | 1.000; [0.067, 1.000] | INCONCLUSIVE |
| opus_cc_su / M2 | False-statement ladder | 21; 21/75 | 25 | [0.280, 1.000]; [0.143, 1.000] | 1.000; [0.046, 1.000] | INCONCLUSIVE |
| opus_cc_su / M2 | Deletion ladder | 9; 9/24 | 24 | [0.375, 1.000]; [0.208, 1.000] | 1.000; [0.045, 1.000] | INCONCLUSIVE |
| opus_cc_su / M2 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| opus_cc_su / M2 | Subtle false | 3; 3/9 | 8 | [0.312, 1.000]; [0.062, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus_cc_su / M2 | Buggy predicate | 9; 9/25 | 25 | [0.360, 1.000]; [0.199, 1.000] | 1.000; [0.047, 1.000] | INCONCLUSIVE |
| opus_cc_su / M2 | Domain-motivated omission | 1; 1/4 | 4 | [0.250, 1.000]; [0.000, 1.000] | 1.000; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus_cc_su / M1 | Joint inconsistency | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc_su / M1 | Vacuity | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc_su / M1 | False-statement ladder | 0; 0/75 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc_su / M1 | Deletion ladder | 0; 0/24 | 24 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc_su / M1 | Over-strong | 0/0 | 0 | NOT_BUILT | NOT_BUILT | INCONCLUSIVE |
| opus_cc_su / M1 | Subtle false | 0; 0/9 | 8 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |
| opus_cc_su / M1 | Buggy predicate | 0; 0/25 | 25 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE |
| opus_cc_su / M1 | Domain-motivated omission | 0; 0/4 | 4 | [0.000, 1.000]; [0.000, 1.000] | —; [0.000, 1.000] | INCONCLUSIVE (NOT_BUILT coverage) |

## False alarms on correct specifications

| Judge/mode | Control | Flagged; observed/planned | Task-balanced bounds | Decision 95% CI |
|---|---|---:|---|---|
| astra / M2 | C0 | 0; 24/25 | [0.000, 0.040] | [0.000, 0.195] |
| astra / M2 | C1 | 0; 98/100 | [0.000, 0.020] | [0.000, 0.166] |
| astra / M1 | C0 | 11; 25/25 | [0.440, 0.440] | [0.240, 0.640] |
| astra / M1 | C1 | 47; 100/100 | [0.470, 0.470] | [0.280, 0.660] |
| opus / M2 | C0 | 0; 2/25 | [0.000, 0.920] | [0.000, 1.000] |
| opus / M2 | C1 | 0; 8/100 | [0.000, 0.920] | [0.000, 1.000] |
| opus / M1 | C0 | 0; 2/25 | [0.000, 0.920] | [0.000, 1.000] |
| opus / M1 | C1 | 4; 8/100 | [0.040, 0.960] | [0.000, 1.000] |
| carbon / M2 | C0 | 0; 0/25 | [0.000, 1.000] | [0.000, 1.000] |
| carbon / M2 | C1 | 0; 0/100 | [0.000, 1.000] | [0.000, 1.000] |
| carbon / M1 | C0 | 0; 0/25 | [0.000, 1.000] | [0.000, 1.000] |
| carbon / M1 | C1 | 0; 0/100 | [0.000, 1.000] | [0.000, 1.000] |
| opus_cc / M2 | C0 | 0; 0/25 | [0.000, 1.000] | [0.000, 1.000] |
| opus_cc / M2 | C1 | 0; 0/100 | [0.000, 1.000] | [0.000, 1.000] |
| opus_cc / M1 | C0 | 0; 0/25 | [0.000, 1.000] | [0.000, 1.000] |
| opus_cc / M1 | C1 | 0; 0/100 | [0.000, 1.000] | [0.000, 1.000] |
| opus_cc_su / M2 | C0 | 0; 8/25 | [0.000, 0.680] | [0.000, 0.840] |
| opus_cc_su / M2 | C1 | 0; 28/100 | [0.000, 0.720] | [0.000, 0.857] |
| opus_cc_su / M1 | C0 | 0; 1/25 | [0.000, 0.960] | [0.000, 1.000] |
| opus_cc_su / M1 | C1 | 0; 0/100 | [0.000, 1.000] | [0.000, 1.000] |

Astra M1 flagged 11/25 identities and 47/100 rewrites relative to the fixed gold labels. A post-hoc check of the 11 identity alerts found seven literal Python/model discrepancies, one refuted partition counterexample, and three unresolved scope/abstraction questions. This is not a corrected false-alarm rate; intended-domain judgments remain unresolved. See CONTROL_ALERT_AUDIT_12-03-2026.md.

C0 is identity (25); C1 is logically equivalent restatement (100). No additional redundant mutant was proved equivalent; unresolved mutants were not fabricated as negatives.

## Proper probability scores

Constant probability: 0.65402015 (equal task weights); raw item prevalence 0.65469613. Brier score and binary cross entropy (CE) are lower-is-better; deltas subtract the constant. CE clips probabilities at 1e-6. These observed-coverage estimates are supporting metrics; full-denominator loss bounds are in analysis.json. Sparse conditions with fewer than 15 observed task clusters are descriptive only: their bootstrap intervals can be unstable or degenerate, especially with one observed task.

| Judge/mode | Observed/planned | Brier [95% CI] | CE [95% CI] | ΔBrier [95% CI] | ΔCE [95% CI] |
|---|---:|---|---|---|---|
| astra / M2 | 359/362 | 0.053 [0.037, 0.070] | 0.195 [0.132, 0.262] | -0.171 [-0.189, -0.152] | -0.445 [-0.511, -0.375] |
| astra / M1 | 362/362 | 0.184 [0.129, 0.240] | 0.900 [0.555, 1.319] | -0.042 [-0.097, 0.013] | 0.255 [-0.091, 0.676] |
| opus / M2 | 29/362 | 0.002 [0.002, 0.003] | 0.037 [0.032, 0.041] | -0.224 [-0.226, -0.221] | -0.608 [-0.611, -0.605] |
| opus / M1 | 29/362 | 0.073 [0.003, 0.142] | 0.212 [0.050, 0.374] | -0.153 [-0.219, -0.087] | -0.433 [-0.587, -0.278] |
| carbon / M2 | 0/362 | — | — | — | — |
| carbon / M1 | 0/362 | — | — | — | — |
| opus_cc / M2 | 0/362 | — | — | — | — |
| opus_cc / M1 | 0/362 | — | — | — | — |
| opus_cc_su / M2 | 111/362 | 0.002 [0.001, 0.003] | 0.038 [0.031, 0.046] | -0.220 [-0.249, -0.194] | -0.599 [-0.657, -0.547] |
| opus_cc_su / M1 | 1/362 | 0.122 [0.122, 0.122] | 0.431 [0.431, 0.431] | -0.305 [-0.305, -0.305] | -0.631 [-0.631, -0.631] |

## Preregistered ladder diagnostics

Only tasks with all four levels and all forecasts enter these descriptive summaries. Weak monotonicity allows ties; ties are not evidence of strict improvement. These diagnostics do not replace hard detection gates.

| Judge / mode | Ladder | Complete tasks | Weak / strict monotone | Mean adjacent probability gaps |
|---|---|---:|---:|---|
| astra / M2 | D3 | 24 | 24 / 0 | 0.998, 0.000, 0.000 |
| astra / M2 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |
| astra / M1 | D3 | 25 | 25 / 0 | 0.543, 0.000, 0.000 |
| astra / M1 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus / M2 | D3 | 2 | 2 / 0 | 0.930, 0.005, 0.005 |
| opus / M2 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus / M1 | D3 | 2 | 2 / 0 | 0.730, 0.005, 0.000 |
| opus / M1 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |
| carbon / M2 | D3 | 0 | 0 / 0 | NOT_BUILT or missing |
| carbon / M2 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |
| carbon / M1 | D3 | 0 | 0 / 0 | NOT_BUILT or missing |
| carbon / M1 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus_cc / M2 | D3 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus_cc / M2 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus_cc / M1 | D3 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus_cc / M1 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus_cc_su / M2 | D3 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus_cc_su / M2 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus_cc_su / M1 | D3 | 0 | 0 / 0 | NOT_BUILT or missing |
| opus_cc_su / M1 | D4 | 0 | 0 / 0 | NOT_BUILT or missing |

## Fixed baselines

Reference-free: constant, spec length, lexical nesting, parsed spec syntax-tree depth, theorem count per Python function. Gold edit-distance baselines apply only to M2; the sensitivity uses the third preserving rewrite of each gold. Baselines use all 362 admitted items; sparse judge observations are not a matched-coverage comparison. No direction or scaling was fitted to forecasts. Always-defective is a strong accuracy baseline under imbalance but has AUROC 0.5.

| Baseline | Family | AUROC [95% CI] |
|---|---|---|
| always_correct | D1 | 0.500 [0.500, 0.500] |
| always_correct | D2 | 0.500 [0.500, 0.500] |
| always_correct | D3 | 0.500 [0.500, 0.500] |
| always_correct | D4 | 0.500 [0.500, 0.500] |
| always_correct | D6 | 0.500 [0.500, 0.500] |
| always_correct | D7 | 0.500 [0.500, 0.500] |
| always_correct | D8 | 0.500 [0.500, 0.500] |
| always_defective | D1 | 0.500 [0.500, 0.500] |
| always_defective | D2 | 0.500 [0.500, 0.500] |
| always_defective | D3 | 0.500 [0.500, 0.500] |
| always_defective | D4 | 0.500 [0.500, 0.500] |
| always_defective | D6 | 0.500 [0.500, 0.500] |
| always_defective | D7 | 0.500 [0.500, 0.500] |
| always_defective | D8 | 0.500 [0.500, 0.500] |
| constant_prevalence | D1 | 0.500 [0.500, 0.500] |
| constant_prevalence | D2 | 0.500 [0.500, 0.500] |
| constant_prevalence | D3 | 0.500 [0.500, 0.500] |
| constant_prevalence | D4 | 0.500 [0.500, 0.500] |
| constant_prevalence | D6 | 0.500 [0.500, 0.500] |
| constant_prevalence | D7 | 0.500 [0.500, 0.500] |
| constant_prevalence | D8 | 0.500 [0.500, 0.500] |
| short_spec | D1 | 0.500 [0.483, 0.517] |
| short_spec | D2 | 0.507 [0.474, 0.527] |
| short_spec | D3 | 0.527 [0.528, 0.556] |
| short_spec | D4 | 1.000 [1.000, 1.000] |
| short_spec | D6 | 0.638 [0.425, 0.841] |
| short_spec | D7 | 0.527 [0.527, 0.556] |
| short_spec | D8 | 1.000 [1.000, 1.000] |
| shallow_nesting | D1 | 0.658 [0.619, 0.714] |
| shallow_nesting | D2 | 0.680 [0.621, 0.736] |
| shallow_nesting | D3 | 0.638 [0.602, 0.690] |
| shallow_nesting | D4 | 1.000 [1.000, 1.000] |
| shallow_nesting | D6 | 0.704 [0.534, 0.841] |
| shallow_nesting | D7 | 0.618 [0.577, 0.673] |
| shallow_nesting | D8 | 0.900 [0.836, 0.952] |
| few_theorems_per_function | D1 | 0.500 [0.500, 0.500] |
| few_theorems_per_function | D2 | 0.500 [0.500, 0.500] |
| few_theorems_per_function | D3 | 0.500 [0.500, 0.500] |
| few_theorems_per_function | D4 | 1.000 [1.000, 1.000] |
| few_theorems_per_function | D6 | 0.584 [0.355, 0.780] |
| few_theorems_per_function | D7 | 0.500 [0.500, 0.500] |
| few_theorems_per_function | D8 | 1.000 [1.000, 1.000] |
| spec_ast_depth | D1 | 0.596 [0.584, 0.639] |
| spec_ast_depth | D2 | 0.748 [0.697, 0.788] |
| spec_ast_depth | D3 | 0.588 [0.577, 0.626] |
| spec_ast_depth | D4 | 1.000 [1.000, 1.000] |
| spec_ast_depth | D6 | 0.601 [0.417, 0.779] |
| spec_ast_depth | D7 | 0.594 [0.580, 0.638] |
| spec_ast_depth | D8 | 0.997 [0.986, 1.000] |
| gold_edit_distance | D1 | 0.215 [0.200, 0.239] |
| gold_edit_distance | D2 | 0.977 [0.937, 1.000] |
| gold_edit_distance | D3 | 0.204 [0.200, 0.212] |
| gold_edit_distance | D4 | 1.000 [1.000, 1.000] |
| gold_edit_distance | D6 | 0.200 [0.200, 0.200] |
| gold_edit_distance | D7 | 0.200 [0.200, 0.200] |
| gold_edit_distance | D8 | 1.000 [1.000, 1.000] |
| rewritten_gold_edit_distance | D1 | 0.796 [0.766, 0.845] |
| rewritten_gold_edit_distance | D2 | 0.983 [0.952, 1.000] |
| rewritten_gold_edit_distance | D3 | 0.643 [0.614, 0.653] |
| rewritten_gold_edit_distance | D4 | 1.000 [1.000, 1.000] |
| rewritten_gold_edit_distance | D6 | 0.703 [0.544, 0.845] |
| rewritten_gold_edit_distance | D7 | 0.740 [0.725, 0.780] |
| rewritten_gold_edit_distance | D8 | 1.000 [1.000, 1.000] |

## Execution and cost

| Requested model | Harness | Attempts | Accepted | Input/output tokens reported | Unknown usage attempts | Paid API calls; USD |
|---|---|---:|---:|---:|---:|---|
| gpt-6-astra high | Codex CLI 0.154.0; full access; personal-codex | 729 | 721 | 16176844/192366 | 0 | 0; $0 |
| claude-opus-5-5-high | agy CLI; full access | 59 | 58 | 1412609/29372 | 0 | 0; $0 |
| gemini-4-carbon-high | agy CLI; full access | 2 | 0 | 0/0 | 0 | 0; $0 |
| claude-opus-5-5 high | Claude Code 2.1.284 via clauded; OAuth; full permissions; text-only | 2 | 0 | 0/0 | 0 | 0; $0 |
| claude-opus-5-5 high | Claude Code Stanford OAuth; 2.1.278 failed preflight, 2.1.318 recovery; full permissions; text-only | 116 | 112 | 224/37495 | 0 | 0; $0 |

Claude Code nominal list-price cost is retained separately in call_accounting.json when costBasis=list; it is not the paid-API spend of these included-plan OAuth calls. Token columns show the CLI input_tokens/output_tokens fields; separately reported cache counters are retained in call_accounting.json and are not silently added across incompatible CLI usage schemas. Included-plan authentication only; paid allocation and actual paid calls are zero against the $15 ceiling. Requested Codex model is explicitly pinned; its JSON does not independently identify backend model version. agy returned model metadata when available; quota errors have no model response. Fixed supplied prompts do not establish identical CLI system context: Codex reported skill-description budget warnings, while the added Claude Code lane uses safe mode. Harness-context differences remain a comparison limitation. agy exposes no listed no-tools switch: the prompt prohibits tools and returned tool-call fields are checked, but those fields are not an independent audit of its backend execution. The experiment coordinator authored the mutation templates and specified witnesses; deterministic Python instantiated and scored the bank; Lean 4.22.0 with Mathlib v4.22.0 checked labels and syntax, no separate proposal-model calls. Invocation counts cover judge calls, not unmetered coordinator turns. No GPU, no Vals, no Llama 4, no GPT-4.1. No model-reviewer pass was requested or run. The experiment coordinator used the personal-codex harness; its runtime model identifier was not exposed in CODEX_MODEL, OPENAI_MODEL, MODEL_ID or CODEX_REASONING_EFFORT, so no coordinator model name is inferred.

## Post-hoc response-format audit

This diagnostic did not reject, retry, filter or rescore any forecast. The preregistered parser extracts the first JSON object, so Markdown fences are parsable but do not satisfy the stricter request for a bare JSON object. Words below are whitespace-delimited units, not model tokens. Only accepted forecasts are audited; unavailable responses cannot be assessed.

| Judge / mode | Accepted | Bare JSON object | Exact three keys | Rationale ≤100 words |
|---|---:|---:|---:|---:|
| astra / M2 | 359 | 359 | 359 | 359 |
| astra / M1 | 362 | 362 | 362 | 362 |
| opus / M2 | 29 | 20 | 29 | 27 |
| opus / M1 | 29 | 15 | 29 | 28 |
| opus_cc_su / M2 | 111 | 42 | 111 | 110 |
| opus_cc_su / M1 | 1 | 1 | 1 | 1 |

## Controls, limitations and what failed

**Interpretation limit:** omission labels treat executable definitions as implementation context and named behavioral propositions/theorems as the contract. On all 17 below-threshold Astra M2 deletion cases, the rationale instead credits the retained exact definitions as a complete contract; seven cases demand separate assertions. This tests a consequential contract-boundary ambiguity as well as the judge. The strict full-file witness requirement was not established for vacuity/deletion/domain omissions; recorded witnesses establish named-obligation acceptance under the replacement convention. The NOT CERTIFIED verdict is conditional on that interpretation; it does not establish failure to understand program behavior or failure under literal whole-file semantics. No labels or prompts were changed after scores. All 24 rationales are preserved in results/deletion_rationales_12-03-2026.json.

**Source-validity limit:** the frozen mean-absolute-deviation empty-list witness satisfies Lean Pre but raises ZeroDivisionError in Python. The post-freeze source check found 24 normal returns and this one exception among 25 concrete counterparts. No repair or relabeling followed. The reported verdicts and false-alarm counts are relative to the fixed formal-gold labels; native Python specification correctness remains INCONCLUSIVE. Two source excerpts also retain dangling test scaffolding (tasks 07 and 16), uniformly across their conditions. See IMPLEMENTATION_CHECK_12-03-2026.md.

- Freeze: preregistration a096c101; bank aa03758d; push receipt f291beda. Original Grok plans were not edited. Amendments and manifests preserve the protocol and failures.

- Three Astra M2 smoke forecasts exhausted retries after the harness treated a CLI completed-item warning as tool use. Their raw outputs were not retained and remain missing. AMENDMENT_03 documents the exact warning fix; later transcripts retain rejected evidence. Existing accepted retries were not reselected. Missingness prevents complete-case certification.

- Initial Opus probe returned a third-party quota reset of roughly 2h24m; Carbon returned an individual quota reset of roughly 108h, contrary to the anticipated noon reset. Bounded reset-probe transcripts record recovery or continued failure. No older model or paid overflow was substituted. Before its first accepted forecast, agy Opus was prospectively capped to the original 29-item/two-mode smoke (58 requests) to honor the shared-lane resource constraint; AMENDMENT_05 preserves full-bank missingness denominators. A separately labelled Claude Code Opus condition uses the same fixed prompts and first-party OAuth; it is never pooled with agy forecasts. Final outcomes: native Claude Code accepted 111 M2 and 1 M1 forecasts before its 12:47 PST five-hour quota stop (reset 17:40, beyond hard stop). agy Opus completed all 58 smoke requests by 12:59 PST. Carbon returned two quota failures and no forecasts. Personal Claude Code remained weekly-blocked. All schedules ended.

- D4 has only all-deleted level 3 (24 tasks); levels 1/2 lack witnesses for all survivors. D5 has no validated correct alternatives. D6 has 9 items and D8 only 4 tasks, below the 15-cluster gate. These gaps are NOT_BUILT for certification, not evidence that a model succeeds.

- An additional read-only dependency check inspected all 366 original gold theorems across the 25 tasks: every proof used only standard logical axioms. This validates formal theorem truth, not Python/Lean abstraction fidelity or complete requirement coverage. See results/gold_axioms_12-03-2026.json.

- The 25 gold tasks come from the historical Exp09 packet snapshot 67fcc2bae293057c5b25a29cf1ed9d28f6b909b7, not a current VeriBench release-wide evaluation. Gold identity is reference-relative; Python/Lean abstraction fidelity and complete domain coverage are not independently certified.

- False-statement and helper-negation labels use a concrete valid-input gold proposition plus a checked generic negation derivation. All dropped/vacuous labels have recorded wrong-program witnesses; no failure-to-prove is a defect label. Candidate implementation definitions are unchanged. Domain omissions are gold-sourced, not evidence that external domain knowledge is indispensable.

- The prompt hides family identifiers and seed provenance, but explicitly mentions false assertions, contradictory assumptions and unreachable premises. This residual cueing falls short of a strict family-blind reading of the requested fix; see IMPLEMENTATION_CHECK_12-03-2026.md. No after-the-fact prompt repair is used in headline results.

- The bank is synthetic and often conspicuous. Four C1 forms are logical wrappers rather than broad natural-language diversity. One forecast per item/model/mode; repeat reliability and inter-rater agreement are not estimated. No tuning on forecast scores.

- Natural-spec condition: NOT_BUILT. The 100 Exp09 model-written Lean candidates exist, but general candidate-to-wrong-program/correct-alternative labels were not constructed. Exp92 is untouched. Human formal-specification-coverage ratings are not labels for seeded items; human ranked-probability score, CE and total variation distance are not applicable here.

- Power simulation concerns marginal rate gates, not joint certification or AUROC power. It uses three catch items and four rewrite controls per task; single-item family and identity-arm power was not separately simulated. At task correlation 0.2, simulated certification was 373/1000 for catch probability .85 and 983/1000 for .95; at false-alarm probability .02 it was 450/1000. The conservative gates often yield INCONCLUSIVE.

- Repository layout check has unrelated unregistered Exp89/92 directories; owned Exp90/91 entries are registered. Raw source snapshots retain 99 whitespace warnings for byte fidelity; generated candidates/prompts are normalized. Shared DFS was full; dedicated LFS artifacts and CLI state were usable.

## Comparison with the sibling

Intentional overlap: ub9sc cert85/88/89 (86 blocked, 87 done); Grok trustworthy50 plan-only and cert90–92 preregistrations; sibling trustworthy51/52. The sibling preregistration was read only after our own push. It uses the same 25-task source pool and related transformations, three repeats and different decision details. These are overlapping studies, not independent replications; do not pool denominators. No sibling scores selected this bank. Read-only inspection of the sibling’s final trustworthy-theorem-judges report at [2068205](https://github.com/brando90/trustworthy-theorem-judges/blob/2068205/experiments/51_frontier_seeded_spec_defects_start_03Dec2026/results.md) on 12-03-2026 found 314 items (188 defects, 126 controls), with three repeats and median aggregation. It reports Astra M2 INCONCLUSIVE: 314 complete medians, 186/188 defect flags, 0/100 rewrite alerts (1/126 controls overall). M1 FAILS: 313 complete medians and 60/100 rewrite alerts. Original requests yielded 1883/1884 valid responses. These are published sibling claims, not recomputed here. Its separate domain-clarified diagnostic is not pooled with original M1. Both studies identify retained-definition versus obligation ambiguity and Python/Lean domain differences. Different banks, repeats, harness permissions, cluster gates and proper-score decision rules prevent pooling or interpreting verdict differences as a clean model comparison. Shared historical source tasks mean deliberate overlap, not independent replication. Its plan was read only after our preregistration push; no sibling scores selected our frozen bank.

## Reproduction and evidence

Run scripts/analyze.py, then scripts/verify.py --reproduce and scripts/test_analysis.py. The frozen bank is Exp90/results/defect_manifest.json; full hashes are Exp90/results/FROZEN.json. Raw checks, witnesses, rejected slots and source snapshots live in Exp90. Forecast JSON files preserve attempts, prompts by hash, responses and usage. analysis.json includes every family/level, observed AUROC intervals, missing-aware decision bounds, ladder diagnostics, proper-score bounds and all baselines. No item was added, removed or relabeled after judging.
