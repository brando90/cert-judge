# 12-03-2026 — Checked obligation mutations and validity limits

As of 2026-12-03T13:20:06.470982-08:00. Experiment agent C; personal-codex; skampere1.

## Bottom line

The bank fixed before judging contains **362/525 validated formal-obligation items** across 25 tasks: 125 gold-relative correct controls and 237 defects under the named-obligation interpretation. Coverage is incomplete, and native Python correctness is **INCONCLUSIVE**. This is not an unconditional semantic-spec benchmark: retained executable definitions and Python/Lean domain differences materially affect interpretation.

The literal judge verdicts are in [Experiment 91](../91_frontier_judges_catch_seeded_spec_defects_start_03Dec2026/results.md): astra M2 NOT CERTIFIED; astra M1 NOT CERTIFIED; opus M2 INCONCLUSIVE; opus M1 INCONCLUSIVE; carbon M2 INCONCLUSIVE; carbon M1 INCONCLUSIVE; opus_cc M2 INCONCLUSIVE; opus_cc M1 INCONCLUSIVE; opus_cc_su M2 INCONCLUSIVE; opus_cc_su M1 INCONCLUSIVE.

## Bank accounting

| Family | Meaning | Declared slots | Validated items | Task clusters |
|---|---|---:|---:|---:|
| C0 | Identity | 25 | 25 | 25 |
| C1 | Preserving rewrite | 100 | 100 | 25 |
| D1 | Joint inconsistency | 25 | 25 | 25 |
| D2 | Vacuity | 75 | 75 | 25 |
| D3 | False-statement ladder | 75 | 75 | 25 |
| D4 | Deletion ladder | 75 | 24 | 24 |
| D5 | Over-strong | 25 | 0 | 0 |
| D6 | Subtle false | 75 | 9 | 8 |
| D7 | Buggy predicate | 25 | 25 | 25 |
| D8 | Domain-motivated omission | 25 | 4 | 4 |

All 163 unvalidated slots remain in results/defect_manifest.json with reasons. There are no fabricated equivalent negatives. Partial-deletion levels 1/2, all over-strong alternatives and the optional natural-spec condition are NOT_BUILT. Subtle false includes seven off-by-one, one wrong-index and one swapped-argument item across eight tasks. Domain-related omission has four gold-sourced examples, not evidence that external domain knowledge is required.

## What the checks establish

Every selected wrong program has a recorded formal-gold violation and a Lean-Pre-valid input. Tautological or empty named obligations accept these programs by generic derivations. The check interprets executable definitions as context, not as the behavioral obligations being tested. Under a whole-file definition-as-specification interpretation, omission equivalence can differ. These witnesses therefore do not resolve that interpretation dispute or establish the strict full-file witness requirement for vacuity/deletion/domain omissions.

| Check | Kernel proofs | Lean evaluations |
|---|---:|---:|
| gold_check | 20 | 5 |
| wrong_check | 22 | 3 |
| valid_input_check | 25 | 0 |

The four preserving transformations have bidirectional generic equivalence proofs. Joint inconsistency has a separate derivation of False from the added axioms, not from sorry. Every presented candidate elaborated after normalization, but elaboration is a construction check, never a prediction target. Original gold proof-dependency inspection found 366/366 theorems using only standard logical axioms.

The native-source diagnostic found 24 normal Python returns and one exception among the 25 concrete counterparts. The mean-absolute-deviation empty input raises ZeroDivisionError despite Lean Pre=True and the totalized gold result zero. No post-score witness replacement or relabeling was made. Gold-relative control alerts therefore must not be interpreted as an independently adjudicated native false-alarm rate. Two Python excerpts retain dangling test scaffolding after check-definition removal (tasks 07 and 16); the same excerpt is used in every condition for that task.

## Inputs, tools and freezes

Historical trustworthy-theorem-judges snapshot 67fcc2bae293057c5b25a29cf1ed9d28f6b909b7, Exp09 main-rating packet, 25 tasks. This is not a current VeriBench release-wide score. All reference/Python sources are byte-copied under sources; normalized views and every selected item have hashes. No original gold reference was edited.

The experiment coordinator authored templates and specified witnesses. Construction and scoring used deterministic Python, with no separate proposal-model calls. Ground-truth checks: Lean 4.22.0 / Mathlib v4.22.0, CPU only. No Python random-replay labels were used; the later Python source checks are explicitly diagnostic. Coordinator harness: personal-codex; coordinator model identifier was not exposed by the runtime. Paid calls: 0; cost $0. Exact dependencies are recorded in Experiment 91/results/dependency_provenance_12-03-2026.json.

Preregistration a096c101; immutable bank aa03758d; verified push receipt f291beda, all before judging. Original Grok PREREGs were preserved. AMENDMENT_01/02 define construction; later Experiment 91 amendments describe transport-only and explicitly separate included-plan harness recovery.

Manifest SHA-256: `ea3bfbf4d52d48760ed563d0475101226f4730b066b5bc63e71ca9f6c5c92542`.

## Missing work and interpretation

The full eight-fix implementation is incomplete. Source files exist; missing constructions must not be described as unavailable input. No correct-alternative bank, complete partial-deletion ladder, broad subtle/domain coverage, or at-least-40-item natural-spec labeling was completed. Prompt wording hides family IDs and seed provenance but mentions several failure concepts; this residual cueing is recorded in the implementation check. No changes were made to scored bank items after forecasts.

See Experiment 91 IMPLEMENTATION_CHECK_12-03-2026.md, CONTROL_ALERT_AUDIT_12-03-2026.md and FOLLOWUP_12-03-2026.md. They separate fixed-label results from native-source claims and document the next validation target.

## Comparison with the sibling

The sibling trustworthy51/52 study shares the historical source tasks and related transformations. Our preregistration was pushed before reading its plan. This is deliberate overlap, not independent replication. See Experiment 91 HANDOFF.md for the final accessible-record comparison; do not pool denominators.
