# 12-03-2026 — Experiment C resumable status

Created: 12-03-2026 12:37 PST
Last updated: 12-03-2026 13:32 PST
As of: 12-03-2026 13:32 PST

## Goal

- Check seeded specification mutations with recorded witnesses, counterexamples and preserving controls.

## What ran

- Prereg a096c101; bank aa03758d; receipt f291beda; latest pushed checkpoint 10722644. personal-codex, skampere1, sole writer; no paid calls.

## Results

- 362/525 declared slots admitted; formal-obligation labels are conditional on the contract boundary. Native-source validity INCONCLUSIVE; see the bank report preview and Exp91 implementation check.

## Stuck / blocked

- All judge jobs ended. Astra accepted 721, native Opus 112, agy Opus 58; Carbon unavailable. Strict full-file omission witnesses remain unestablished; frozen labels unchanged. Final rebuild passed; publication review complete.

## Next steps

- [p 10/10] Follow [Exp91 checkpoint](../91_frontier_judges_catch_seeded_spec_defects_start_03Dec2026/CKPT_frontier_run_12-03-2026.md); do not rebuild or relabel the frozen bank. Hard stop 15:27 PST; launch cutoff 15:15. Details: Exp91 HANDOFF.md. Owned temporary clones: work_C/cert-judge, work_C/ttj-inputs, work_C/agent-sync; remove only after all jobs end and unique artifacts are verified on main.

## Brando to-do

- None.

## Log

- 12-03-2026 12:37 PST -- Added explicit resumable checkpoint; frozen inputs unchanged, Opus recovery schedules pending.
- 12-03-2026 12:44 PST -- Native Opus first-party probe succeeded and full-bank run started; frozen inputs unchanged.
- 12-03-2026 12:51 PST -- Native Opus stopped at its five-hour limit; partial forecasts retained, no retry before hard stop.
- 12-03-2026 13:06 PST -- All scheduled judge jobs ended; 891 accepted forecasts retained, USD0 paid; final rebuild ready.
- 12-03-2026 13:32 PST -- Final numerical reproduction and four tests passed; all 891 accepted forecasts retained, USD0 paid; final publication prepared.
