# 12-03-2026 — Exp 88 checkpoint
Date: 12-03-2026. As of 2026-12-03T08:41:13.146646-08:00.

## State
Personal-codex on skampere1. PREREG pushed 8abdbe0f; implementation and availability amendment pushed 7f1f44a9. No human-outcome scoring has occurred; no freeze.json or results.md exists. Hard stop 14:50:42 PST; inference cutoff 14:10:42.

Forecast counts: {"gpt-6-astra/ok": 389, "claude-opus-5-5/ok": 453, "gpt-6.1-sol/ok": 151, "gemini-4-carbon-high/ok": 4, "gemini-4-carbon-high/failed": 6, "gpt-6-astra/failed": 15, "claude-opus-5-5/failed": 9}. Paid actuals plus in-flight reservations at this snapshot: $4.489303/$25, from sol_ledger.json plus gateway_probes.json.

## Running writers
Original included driver PID 4139364 owns Astra. Sol API driver scripts/sol88.py owns Sol, eight concurrent files, five serial independent requests each, capped ledger reservations including cache-creation cost. scripts/resume88.py waits for Astra to finish, retries missing samples at three workers, then resumes Stanford Opus high at 12:42 after advertised reset, five workers. Do not start another writer for these cache keys. Check ps for exact current PIDs; all jobs use setsid/nohup with logs. Carbon circuit-stopped; $36.80446 input-only API cost exceeded cap, so preregistered fallback Sol replaced the third slot. Personal and two other Claude credentials report weekly reset Dec 7; Stanford reset remains eligible.

## Next steps
[10/10] Monitor logs/forecast_recovered2.log, sol_full.log, resume_scheduler.log and opus_after_reset.log. Verify useful output after reset. All seven requested frontier IDs were probed through available existing lanes; Fable gateway one-token probe replied, Sol one-token cap was empty but full forecasts now work.
[10/10] Before scoring: commit any analysis changes; rerun audit_forecasts88.py after all forecast writers end, then freeze88.py exactly once. Run test88.py, analyze88.py into scored and reproduced, report88.py, verify88.py. Use OPENBLAS_NUM_THREADS=1. No outcomes before freeze.
[10/10] Inspect figures and every reported number; finish HANDOFF.md; force-add sanitized logs (root gitignore excludes them), add requests/cache/input receipts. Own folder and own registry row only. Pull --rebase before push. Commit results.md only in final commit, then finish required push/status; no more experiments.
[9/10] Report partial/missing results honestly and preserve Holm family42. Certified-property per-file index is missing. Existing native compile/test features available, old absent. Source hashes in input_sources.json guard original labels/helper code, including TTJ input clone.

## Brando to-do
None. No outside messages, email, Google Docs or PRs. User explicitly excludes them.
