# Exp 76 amendments (12-02-2026, Grok Bot)

QA reviewers: Codex CLI (gpt-6-astra, xhigh) and Antigravity CLI (gemini-4-carbon-high), read-only; reviews in `qa/`. Consensus fixes applied:
1. Leave-two-out pairs now get the full preregistered gate statistics (10,000-permutation p, unit and model-cluster bootstrap CIs) instead of rho only. Result unchanged: 42/78 pass; every pair p < 0.001.
2. B2 panel completed with the preregistered Exp 72 Panel B frozen arms `H2_astra`, `H2_opus`, `H3_astra_native_probs` (21 arms, 9 models). Verdict unchanged.
Single-reviewer items adopted (they add information, change no preregistered rule): leave-one-MODEL-out in B2 and a raw-forecast ensemble next to the ce_map ensemble (Gemini); dTVD reported for B2 (Codex); B1 re-labelled exploratory given 2-4 models per cell (Gemini); Qwen3-8B verbalized now 175/175 after the shared parse tolerance (Exp 77 Amendment 2), so it enters B2.
Compute note: Part A was rerun on SNAP mercury2 CPU (numpy 2.3.5, scipy 1.18.1) because the Mac sleeps between sessions; single-drop numbers match the Mac run (numpy 2.2.6) exactly.
