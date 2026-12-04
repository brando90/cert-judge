# 12-03-2026 — Exp 92 plan QA receipt (Grok CLI)

Reviewer: Grok CLI (grok-build default model), `--permission-mode plan`, web search off; substitute for Antigravity Gemini, which is quota-blocked. Read-only. Prompt: [plan_qa_prompt.txt](plan_qa_prompt.txt). Final answer only (tool-call log kept off-repo on the Mac).

**VERDICT: GO-AFTER-FIXES**

Exp 92 does not test the general claim. It joins two published tables for one scorable arm: gpt-6-astra (Codex) beats leave-one-task-out CONST on `native_main` ranked probability score (rerun difference −0.0354, 95% CI upper −0.0174; frozen upper −0.0180) and Exp 91 mode M2 is NOT CERTIFIED only on the deletion ladder (7/24, decision CI upper 0.50, AUROC 0.998). That cell is already public, so the primary verdict is not a blind test. The ≥15-cluster gate correctly drops Antigravity Opus (2 tasks). The universal falsifier is logically sound and still fires if INCONCLUSIVE counts as not catching. It is not non-circular: the amendment was written after those verdicts, SUPPORTED is unreachable, and the ranking view was added to match the published AUROC-versus-0.5 split.

1. **MUST.** Treat the primary verdict as a join of Exp 77 `results/exp77_eval.json` and Exp 91 `results.md`, and state that Astra/deletion cell in AMENDMENT_02 before any new statistic. Do not write FALSIFIED up as a result the analysis discovered.

2. **MUST.** Count one scorable catching arm. The frozen and rerun rows share Exp 91 Astra, so they are not two arms; gemini-4-argon beats CONST but has no Exp 91 run; Opus stays descriptive. Say SUPPORTED cannot occur.

3. **MUST.** Lock the headline to the named-obligation reading (Exp 91 HANDOFF claim 1). D5, D6, D8, and deletion levels 1–2 are NOT_BUILT, so this does not show failure on over-strong specs or missing domain properties. Say it fails the preregistered 0.5 screen on complete deletions under that reading.

4. **MUST.** Replace “fitted operating point.” The 0.5 cut was preregistered in Exp 91 and was not fit to scores. Do not call it fitted or calibrated.

5. **MUST.** Define the ranking estimand before computing it: task-mean of (mean P(defective) on the family’s observed items minus P on that task’s identity), task bootstrap, 10,000 draws, seed 92, missing pairs dropped and counted; report the same gap versus equivalent rewrites. A CI above 0 does not reverse the primary verdict and is not independent of the published AUROC.

6. **SHOULD.** Put M1 in the same verdict paragraph. Astra M1 is NOT CERTIFIED on several built families, including 11/25 identity flags, so an M2-only sentence hides the no-gold failure.

7. **SHOULD.** Say deletion is linearly separable by length, theorem count, and gold edit distance (baseline AUROC 1.0). A threshold miss there is not evidence the judge lacked a cue those baselines use.

8. **SHOULD.** Keep “proxy good” tied to `native_main`. Those arms do not beat CONST on task-disjoint `old` (rater pool and tasks confounded). Falsification on the shared development tasks is still real; it is not evidence about a transportable proxy. Name the H4 rating prompt versus the Exp 91 P(defective) prompt, and do not describe INCONCLUSIVE families as catches.

**Next steps:** (1) write those locks into AMENDMENT_02, (2) compute only the pre-declared gap, (3) phrase the result as a one-arm re-analysis.

**TLDR-end:** [cert-judge: Exp 92 review] GO-AFTER-FIXES. The primary Astra/deletion result is already in the published tables; narrow the claim and the ranking analysis before any results text.

