# 12-03-2026 — Experiment C resumable status

Created: 12-03-2026 12:37 PST
Last updated: 12-03-2026 12:37 PST
As of: 12-03-2026 12:37 PST

## Goal

- Check seeded specification mutations with recorded witnesses, counterexamples and preserving controls.

## What ran

- Prereg a096c101; bank aa03758d; receipt f291beda; latest pushed checkpoint 10722644. personal-codex, skampere1, sole writer; no paid calls.

## Results

- 362/525 declared slots admitted; formal-obligation labels are conditional on the contract boundary. Native-source validity INCONCLUSIVE; see the bank report preview and Exp91 implementation check.

## Stuck / blocked

- Carbon exhausted two quota probes. Native Opus timer PID 3515101 at 12:41, full bank; agy Opus PID 2564056 at 12:54, fixed 58-request smoke. Shared home DFS full; LFS work is usable.

## Next steps

- [p 10/10] Follow [Exp91 checkpoint](../91_frontier_judges_catch_seeded_spec_defects_start_03Dec2026/CKPT_frontier_run_12-03-2026.md); do not rebuild or relabel the frozen bank. Hard stop 15:27 PST; launch cutoff 15:15. Details: Exp91 HANDOFF.md. Owned temporary clones: work_C/cert-judge, work_C/ttj-inputs, work_C/agent-sync; remove only after all jobs end and unique artifacts are verified on main.

## Brando to-do

- None.

## Log

- 12-03-2026 12:37 PST -- Added explicit resumable checkpoint; frozen inputs unchanged, Opus recovery schedules pending.
