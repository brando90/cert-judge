# Amendments — 12-02-2026

As of 12-02-2026 22:20 PST, before outcome scoring in this continuation. PREREG.md remains byte-identical to 43198d7.

- Actual continuation host is skampere1, lane personal-codex; prior draft authorship was Claude Code, claude-opus-5-5. PREREG contains skampere2 paths; all inputs are the existing clones under work_E82 on skampere1. Lean extraction used /lfs/skampere1/0/brando9/rl4cv_e09/lean_runtime, as recorded in its script, not the proposed skampere2 environment.
- Fixed draft implementation to obey the registered early-error rule: any error before the first example assigns test_pass_frac=0. Original diagnostic CSV is preserved; 3 nonzero fractions corrected from saved diagnostics, without repeating Lean. This is an elaboration proxy, not proof that examples are semantically meaningful or sorry-free.
- CPU analysis will save complete fold forecasts and criteria, absolute score intervals, selection records and source hashes for reproduction. No change to pools, seeds, selection criteria or verdict rule.
- Measurement expectations: fitted frontier forecasts should improve on CONST; shuffled scores should lose that advantage. Uniform should be poor. Direct label-histogram forecasts reproduce the empirical distribution (zero TVD, nonzero individual-rating RPS from disagreement). These are checks, not outcome-based selection rules.
