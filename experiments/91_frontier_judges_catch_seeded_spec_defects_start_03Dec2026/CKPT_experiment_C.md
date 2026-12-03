# 12-03-2026 checkpoint: formal-spec experiment C
As of 2026-12-03T10:02:24.836937-08:00.
Owner: AT-3871 experiment C, launched by ub9sc/ultimate_brando9; personal-codex lane; skampere1 CPU.
Hard stop: 12-03-2026 15:27 PST. Stop launching at 15:15; per-call timeout 330 seconds.
Preregistration AMENDMENT_01 pushed a096c101 (09:32:27 PST); original Grok PREREGs untouched.
Claim pushed agent-sync 143b4f0. Source snapshot ttj 67fcc2bae293057c5b25a29cf1ed9d28f6b909b7.
No judge calls; no paid calls; cost USD0. No emails/messages/external publication.
25 original Lean specs and statement views elaborate. Preliminary bank 351/525, still mutable BEFORE scores.
Current jobs: Exp90 validate_bank.py valid-input pass; Exp91 build_features.py AST baseline.
Next: wait for owned label jobs; run final make_items.py (updated vacuity); verify complete ledger and all hashes; build_features.py; run_judges.py --prepare; verify.py.
Commit/push final scripts, AMENDMENT_02 and frozen bank BEFORE any judge call. Then write BANK_FROZEN.json with commit and manifest SHA256.
Smoke: run_judges.py --models astra --modes M2 --smoke --workers 2. Preserve misses; parser/transport fixes only.
Full: Astra M2/M1 with 2 workers; Opus/Carbon probes then bounded runs if included quota available (agy total at most4, prefer1 each). All raw responses cached by model+prompt hash.
Analysis: analyze.py; test_analysis.py; verify.py --reproduce. No mutation of frozen bank after score.
Final: results.md and HANDOFF.md in BOTH90/91; index/registry update, secrets scan, commit/push; update STATUS_C.txt and agent-sync finish log. No92 unless finished early.
Known scope gaps: D4 levels1/2, D5 correct-alternative rejection, most domain omissions; mark NOT_BUILT/INCONCLUSIVE, never invent labels.
Sibling PREREG read only after ours pushed: TTJ51 at b095438, same25 source tasks, different repeat/missingness rules; not independent pooled replication.
Owned clones retained until final artifacts verified remote: work_C/cert-judge, work_C/ttj-inputs, work_C/agent-sync; no other checkout edits.
