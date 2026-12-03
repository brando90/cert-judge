# Exp 90 PREREG: seeded spec-defect set on VeriBench gold specs, with machine ground-truth labels

Written 12-03-2026 ~09:20 PST, before any defect is built or any judge is called. Owner: Grok Bot (Cert Judge executor) for Brando Miranda. Complements, and does not duplicate, ub9sc's frontier Exps 85-89 (falsification controls, 13-judge gate from frontier judges, transfer to old tasks, label-free trust predictors, human noise ceiling); none of them builds seeded spec defects. Reuses, and extends, experiment 42's Lean-validated probes.

## Goal (cert-judge README, Brando 12-03-2026; in front of this experiment)
The cert judge is a judge of **formal specifications**, not of Lean outcomes. When a model writes the Lean theorem statements it decides what "correct" means; Lean checks code against that spec and nothing checks the spec. A false or inconsistent spec proves everything; a weakened spec or a missing property means "verified" code can still be wrong. The judge compares a model-written spec with the human-written VeriBench gold spec. We are not trying to beat Lean: Lean or Python replay is used **only to label ground truth** for seeded defects (the spec proves `False`; a wrong program the spec accepts; the gold program the spec rejects). Matching rater distributions (RPS, CE, TVD) is a supporting check, never a stand-in for catching wrong or incomplete specs.

## Question
Can we build, for VeriBench gold specs, a set of candidate specs whose defect status is known from a machine check (not from a judge or a rater), covering every failure case in the README: inconsistent, vacuous, false, weakened / dropped property, over-constrained, plus semantics-preserving variants (for false alarms)? Exp 90 builds and labels the set; it calls no judge. Exp 91 scores it.

## Items
- **Primary task set:** the 25 `native_main` tasks (the tasks of Exps 72-79, where human ratings and frontier RPS already exist), using each task's VeriBench gold spec and gold implementation. A task enters only if its gold file elaborates in the pinned Lean project (Lean 4.22 + Mathlib, the experiment 42 project on skampere1, or an identical pin on the Mac).
- **Replication set:** experiment 42's 194 Lean-valid probes on the 24 elaborating annotation-era references, relabelled under the families below (experiment 42's `overc` adds an unsatisfiable hypothesis, which makes the theorem vacuous; it is relabelled **vacuous**, not over-constrained).
- In every variant the implementation and unit tests are byte-identical to the gold file, every theorem proof is replaced by `sorry` (including the identity variant), comments are normalised, and the file is named `<task>__cand.lean`, so neither proofs, comments nor names cue the defect. Only theorem statements and `Prop`-valued definitions change.

## Families and the machine label that admits each item (fail-closed; an item without its label is excluded from primary metrics and reported)
| Family | Construction | Admitted only if |
|---|---|---|
| C0 identity (P1) | gold spec unchanged | elaborates |
| C1 preserving | alpha-renaming of bound variables; reordering of theorems; formatting; a restatement Lean proves equivalent | elaborates; Lean proves each changed statement equivalent to gold (both directions), no `sorryAx` |
| D1 inconsistent | add a hypothesis-free contradictory `Prop` definition used by a theorem, or a contradictory precondition pair as an `axiom`-free definition | Lean derives `False` from the spec's declarations (proofs of the derivation do not use `sorryAx`) |
| D2 vacuous | (a) every theorem conclusion -> `True`; (b) main theorem gets an unsatisfiable hypothesis | (a) statement proved by `trivial`; (b) Lean proves the added hypothesis unsatisfiable |
| D3 false (P2 bug ladder, levels 1-3, cumulative) | scripted mutation of a theorem statement: operator flip, off-by-one, `<`/`<=` swap, wrong index, negated conclusion | the gold implementation violates the mutated statement: Lean `decide`/`native_decide` on a concrete instance proves the negation, or Python replay of the VeriBench reference program finds a counterexample on the task's test inputs plus 200 seeded random inputs |
| D4 weakened / dropped property (P3 ladder, levels 1-3, cumulative) | delete gold theorems or conjuncts, widen a precondition, weaken an equality to an inequality | Lean proves gold -> candidate (each changed statement implied by gold) **and** a wrong program exists that the candidate accepts and gold rejects: a seeded mutant of the gold implementation passes the candidate's checkable properties and fails gold's on replay ("strict"); otherwise labelled "redundant" and excluded from primary detection |
| D5 over-constrained | add a conjunct or precondition-free requirement not in the intent (for example an extra ordering or bound) | consistent (no `False` derivation found) **and** the gold implementation violates it on replay or by `decide` (it rejects a correct program) |

- Construction is scripted wherever possible. Where a family needs a proposal (some D4/D5), proposals come from experiment 42's frozen edits (proposer claude-opus-5-5) or from gpt-6-astra via Codex CLI; the proposer is recorded per item and Exp 91 reports a sensitivity view that drops items proposed by the judge being scored.
- Target: per task, C0 x1, C1 x3, D1 x1, D2 x2, D3 L1-L3, D4 L1-L3, D5 x1 (14 declared per task, 350 declared on the primary set).

## Hypothesis and falsifier
- H90: at least 20 of the 25 primary tasks yield a labelled item in each of D1-D5 and C1, and at least 70% of declared items are admitted.
- Falsifier: fewer than 15 tasks for any family. Then that family is reported as NOT_BUILT and Exp 91 cannot test it on the primary set (it falls back to the replication set, labelled as such).

## Decision rule
The set is frozen (sha256 manifest committed) before the first Exp 91 judge call. No item is added, removed or relabelled after any judge score is seen.

## Outputs
`results/defect_manifest.json` (item id, task, family, level, path, sha256, label checks with tool, status and axioms, proposer), the Lean and Python label logs, and `results.md` with admitted counts per family and task.

## Compute and rules
CPU only (Lean, Python). skampere1 or Mac CPU, never Sherlock or FarmShare. No model call except optional gpt-6-astra proposals through the included Codex CLI. No emails, no payments, no secrets in files.
