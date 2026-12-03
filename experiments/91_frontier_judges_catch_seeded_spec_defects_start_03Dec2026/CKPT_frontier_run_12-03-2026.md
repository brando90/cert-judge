# 12-03-2026 — Experiment C resumable status

Created: 12-03-2026 12:37 PST
Last updated: 12-03-2026 12:37 PST
As of: 12-03-2026 12:37 PST

## Goal

- Measure frontier judgment of the frozen specification bank in with-gold M2 and reference-free M1.

## What ran

- Prereg a096c101; bank aa03758d; receipt f291beda; latest pushed checkpoint 10722644. personal-codex, skampere1, sole writer; no paid calls.

## Results

- Astra: 359/362 M2 and 362/362 M1, both fixed-label NOT CERTIFIED; interpretation is conditional. Exact intervals are in results/analysis.json.

## Stuck / blocked

- Carbon exhausted two quota probes. Native Opus timer PID 3515101 at 12:41, full bank; agy Opus PID 2564056 at 12:54, fixed 58-request smoke. Shared home DFS full; LFS work is usable.

## Next steps

- [p 10/10] After both Opus schedules end: python3 scripts/finalize.py --finalize; then inspect reports, publish main, and finish STATUS_C.txt. Hard stop 15:27 PST; launch cutoff 15:15. Details: Exp91 HANDOFF.md. Owned temporary clones: work_C/cert-judge, work_C/ttj-inputs, work_C/agent-sync; remove only after all jobs end and unique artifacts are verified on main.

## Brando to-do

- None.

## Log

- 12-03-2026 12:37 PST -- Added explicit resumable checkpoint; frozen inputs unchanged, Opus recovery schedules pending.
