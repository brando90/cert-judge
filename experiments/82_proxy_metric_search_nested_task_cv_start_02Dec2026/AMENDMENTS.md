# Amendments — 12-02-2026

As of 12-02-2026 22:12 PST, before outcome scoring in this continuation. PREREG.md remains byte-identical to 43198d7.

- Actual continuation host is skampere1, lane personal-codex; prior draft authorship was Claude Code, claude-opus-5-5. PREREG contains skampere2 paths; all inputs are the existing clones under work_E82 on skampere1. Lean extraction used /lfs/skampere1/0/brando9/rl4cv_e09/lean_runtime, as recorded in its script, not the proposed skampere2 environment.
- Fixed draft implementation to obey the registered early-error rule: any error before the first example assigns test_pass_frac=0. Original diagnostic CSV is preserved; 3 nonzero fractions corrected from saved diagnostics, without repeating Lean. This is an elaboration proxy, not proof that examples are semantically meaningful or sorry-free.
- CPU analysis will save complete fold forecasts and criteria, absolute score intervals, selection records and source hashes for reproduction. No change to pools, seeds, selection criteria or verdict rule.
- Measurement expectations: fitted frontier forecasts should improve on CONST; shuffled scores should lose that advantage. Uniform should be poor. Direct label-histogram forecasts reproduce the empirical distribution (zero TVD, nonzero individual-rating RPS from disagreement). These are checks, not outcome-based selection rules.

## Source-audit clarification — 12-02-2026 22:17 PST

As of 12-02-2026 22:17 PST, before the first result summary was produced. TTJ Exp 25 PREREG and RESULTS document four old-training-task rated demonstrations in H2 prompts. Therefore the original PREREG claim that H2 uses no human ratings is too broad: H2 uses historical demonstrations, although not the current 316 target ratings. H4 uses rater-derived conventions; Qwen zero-shot uses the H4 user message. The registered no_h4 pool removes the named h4 judges and their aggregates, but does not establish an entirely human-independent prompt history. Pools and the decision rule remain frozen. We will report this explicitly rather than relabel prompt-derived prior knowledge as label-free.
