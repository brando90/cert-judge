# 12-03-2026 — Experiment 90/91 execution handoff

As of 2026-12-03T12:18:02.909268-08:00. Checkpoint, not final completion. Experiment agent C, launched by ub9sc (ultimate_brando9); personal-codex lane on skampere1, CPU only. No email or external posts. Hard stop 15:27 PST; judge launch cutoff 15:15 PST. Original Grok PREREGs and Exp92 are untouched.

## Completed and frozen

- Preregistration/amendments pushed a096c101 before bank construction; frozen bank aa03758d; verified push receipt f291beda before first judge call. The 362 admitted items, 525-slot ledger, all 724 prompts, sources and labels remain unchanged.
- Astra gpt-6-astra high, Codex CLI 0.154.0, ChatGPT included plan, full-access/no-approval and no-tools instruction: 729 attempts, 721 accepted forecasts. M2 has 359/362; M1 has 362/362. Three M2 warning-rejection failures remain missing after the two-attempt cap. AMENDMENT_03 documents transport recovery.
- Fixed-label verdicts: Astra M2 NOT CERTIFIED and M1 NOT CERTIFIED. M2 flags 7/24 complete deletions despite observed AUROC 0.998; zero of 122 observed controls flagged. M1 flags 11/25 identities and 47/100 rewrites relative to gold. Exact uncertainty and denominators are in results/analysis.json.
- Deterministic scripts reproduce the analysis exactly. Four analysis tests pass; frozen input hashes, unchanged candidate implementations, original prompt hashes and cached-response parsing pass. Every original gold theorem (366/366) uses only standard logical axioms. Paid calls and spending: zero, USD0.

## Pending bounded lanes

Carbon agy gemini-4-carbon-high completed its second and final probe at 12:03:05 PST: individual quota blocked, reset in 106h25m3s. It has zero accepted forecasts and both modes remain INCONCLUSIVE; no further retry is scheduled. Stanford Claude Code first-party OAuth claude-opus-5-5 high is scheduled for 12:41, two workers if the M1 identity probe succeeds; current CLI 2.1.318, private runtime state, original M2 identity exhausted on old-version errors. agy claude-opus-5-5-high is scheduled for 12:54, two workers, capped prospectively by AMENDMENT_05 to the original 29-item/two-mode smoke (58 requests) if its remaining probe succeeds; unattempted bank items remain missing. Personal Claude Code is weekly-blocked and is not retried. Each condition is separate; do not pool harnesses. Logs end in SCHEDULE_END or run END. No credit fallback or API-key route is enabled. All calls cache by model/prompt hash and have at most one retry and a 330-second timeout.

## Claims independent QA should attack

1. **Specification boundary:** labels count named obligations, whereas retained executable definitions can be read as a complete mathematical specification. All 17 below-threshold Astra M2 deletion rationales make this argument. Witness validity is conditional on the obligation interpretation, not an unconditional semantic defect label.
2. **Native-source domain:** the mean-absolute-deviation empty witness is Lean-Pre-valid but raises ZeroDivisionError in Python. The 25-input post-freeze audit found 24 normal returns and this exception. Seven of eleven M1 identity alerts point to literal Python/model discrepancies; one partition counterexample is refuted by Lean replay, and three scope questions remain unresolved. Do not call the fixed-label alert rate an independently adjudicated native false-alarm rate.
3. **Coverage:** D4 partial levels, all D5 correct alternatives, and natural-spec labels are NOT_BUILT. D6 has eight clusters and D8 four. The full requested eight-fix implementation is incomplete and cannot certify an ideal judge overall. No invented labels or post-score repairs.
4. **Cueing and presentation:** the fixed prompt mentions failure concepts, despite hiding family IDs and seed provenance. Tasks 07 and 16 retain dangling module test scaffolding. Control transformations are narrow logical wrappers. Neither issue was repaired after scores.
5. **Inference:** check task-cluster intervals, missingness extremes, the 15-cluster gate, ladder gates, and the separation of high AUROC from threshold detection. Power simulation is marginal, not joint certification power. Thresholds are provisional screening values.

## Comparison with the sibling

Read-only inspection of trustworthy-theorem-judges main afab71c on 12-03-2026 found an Exp51 checkpoint, not a final report. Its frozen bank c7d7529 has 314 items (188 defects, 126 controls including 100 rewrites) across the same 25-task source pool. Its checkpoint reports 1883 accepted original responses out of 1884 requests, using three repeats and median aggregation; M2 has 314 complete medians and M1 313. It reports M2 186/188 detected labels, 1/126 control alerts and literal INCONCLUSIVE. These are the sibling's checkpoint claims, not recomputed results here.

The sibling also records a definition-versus-obligation ambiguity in two deletion cases and missing over-strong/domain/natural arms. Its domain-clarified diagnostic was prospectively amended after original judging and is not our original M1 condition. Different banks, aggregation, harness permissions and decision rules prevent pooling or interpreting the different literal verdicts as a clean model-performance difference. Shared source tasks make these deliberately overlapping studies, not independent replications. Its plan was first read only after our own preregistration push; no sibling scores selected our frozen bank.

## Reproduction and finalization

Within Exp91: run scripts/analyze.py, scripts/verify.py --reproduce, scripts/test_analysis.py, scripts/report.py --final and scripts/render_bank_and_tex.py --final. The latter also renders Exp90/results.md. Rebuild the scoped latex/mega_tech_report.pdf using the shared mega-tech-report builder; root repository report is outside this execution scope. Lean dependency pins are in results/dependency_provenance_12-03-2026.json. Setup_runtime.py rebuilds two bundled read-only imports when needed.

Before final commit: ensure all own scheduled jobs have ended; regenerate metrics/reports/figures from final caches; inspect PDF and figures; update registry/README; inspect exact staged diff and scan secrets; pull --rebase and push main; verify remote; append final agent-sync log and STATUS_C.txt. Never commit runtime/ (private authentication/cache state), never print wrapper contents, and never touch other experiments or sibling jobs. No independent model reviewer was run; deterministic checks are the executed QA. Fixed prompt hashes do not imply identical system context across CLIs: Codex emitted skill-description budget warnings and Claude Code recovery uses safe mode. Treat harness effects as unresolved.
