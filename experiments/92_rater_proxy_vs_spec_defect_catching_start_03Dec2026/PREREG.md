# Exp 92 PREREG: does a good rater-proxy score mean the judge catches wrong or incomplete specs?

Written 12-03-2026 ~09:20 PST, before any Exp 91 judge call. Owner: Grok Bot (Cert Judge executor). Links Exp 91 (seeded-defect detection) to the proper-score results of Exps 75-79 (and ub9sc's 80-89).

## Goal (cert-judge README, Brando 12-03-2026; in front of this experiment)
The cert judge is a judge of **formal specifications**, not of Lean outcomes. When a model writes the Lean theorem statements it decides what "correct" means; Lean checks code against that spec and nothing checks the spec. A false or inconsistent spec proves everything; a weakened spec or a missing property means "verified" code can still be wrong. The judge compares a model-written spec with the human-written VeriBench gold spec. We are not trying to beat Lean: Lean or Python replay is used **only to label ground truth** for seeded defects (the spec proves `False`; a wrong program the spec accepts; the gold program the spec rejects). Matching rater distributions (RPS, CE, TVD) is a supporting check, never a stand-in for catching wrong or incomplete specs.

## Question
Exps 75-79 found that frontier judges beat a leave-one-task-out constant forecaster (CONST) on RPS on the 25 `native_main` tasks but not on 25 task-disjoint tasks, and that no proxy met the preregistered transfer rule. Here: if a judge's forecasts of human ratings are good by proper scores, does that judge also catch seeded spec defects? Rater agreement is the supporting check; catching defects is the target.

## Data
- Per arm, from Exp 91: detection per family, false alarm, discrimination = mean detection over D1-D5 minus false alarm, certification verdict.
- Per arm, proper scores against human ratings with the same H4 prompt on the 175 Exp 77 files: RPS first, then CE (nats) and TVD, each as judge minus CONST with task-clustered 95% CIs (2,000 draws), on `native_main` and on the task-disjoint `old` set. Existing Exp 77 forecasts are reused for gpt-6-astra, claude-opus-5-5, gemini-4-argon, gpt-5.4, gpt-oss-20b and Qwen3-8B. **gemini-4-carbon has no rating forecasts yet**: it is run on the same 175 files with the same prompt (included Antigravity usage), so every headline judge has an RPS.

## Hypotheses, falsifier and decision rule
- **H92 (proxy implies catching):** every arm whose `native_main` dRPS vs CONST has CI upper bound < 0 is CERTIFIED or PARTIAL in Exp 91.
- **Falsifier F92:** some arm beats CONST on RPS (CI upper < 0) yet Exp 91's F91 fires for at least one defect family. One such arm falsifies "a good rater-proxy score means the judge catches wrong or incomplete specs".
- **Converse check (reported, not a decision):** arms that catch defects but do not beat CONST (for example a deterministic control) show that defect catching is not implied by rater agreement either.
- **Diagnostic only:** Spearman and Pearson across arms between dRPS and discrimination (n is small, so no p-value drives a decision).
- **Decision:** report H92 as SUPPORTED (no counterexample and at least 3 arms beat CONST), FALSIFIED (a counterexample exists, named), or INCONCLUSIVE (fewer than 3 arms beat CONST). Reported with the rater-pool confound of Exps 75-78 and the Exp 79 caveat that only existing ratings are used.
