# 12-03-2026 — Exp 86 amendments

As of 12-03-2026 10:07 PST. Replacement orchestrator: Codex CLI, gpt-6-astra, high, personal-codex lane on skampere1. No Exp 86 human-outcome scoring has been run by this orchestrator.

## Amendment 1: recovery lanes, before scoring

Per ub9sc re-lane instruction, retain all cached successful forecasts. Missing C01–C03 use personal Codex (`CODEX_HOME=~/.codex`, gpt-6-astra high, read-only sandbox, web_search disabled, no ignore-user-config); at most 8 concurrent calls total. Vals Codex is the second lane only after a persistent quota failure. Missing C04–C06 use `claude-personal-318`, claude-opus-5-5 high; Stanford subscription may resume after 12:40 PST. Missing C07/C08 use Google Gemini API gemini-4-carbon with high thinking, at most 4 calls concurrently; existing Antigravity rows retain their provenance. No further Antigravity CLI calls. If more than 20 items fail, gemini-4-argon is a separately labelled arm, never a silent replacement. Gateway recovery remains inside the experiment cap. Never Vals Claude.

Coverage before recovery (unique successful item IDs out of 100): C01 19, C02 18, C03 11, C04 57, C05 78, C06 69, C07 60, C08 57; C09–C13 each 100. X_fable_PF is complete on 40 test items. Gateway ledger records 41 calls including pilot, 764938 input and 36351 output tokens, estimated USD 9.46693. The replacement instruction underestimated completed fable coverage. No further fable calls planned. Total paid estimate cap remains USD 25, leaving USD 15.53307; Gemini missing 83 calls are estimated roughly USD 3.32 plus output. Reserve per-call worst-case cost before paid dispatch, count failures conservatively, checkpoint all attempts.

PREREG.md remains immutable. Complete-configuration exclusion and fewer-than-five-model INCONCLUSIVE rule remain. Partial panel is labelled with its actual size; at most one single-configuration loss and zero whole-model losses implement robustness on a reduced panel, with the original 13-configuration claim explicitly untested. All forecast hashes will be pushed before scoring. Hard stop 14:50 PST; partial honest report by 14:20.

Known implementation corrections before scoring: verify frozen hashes before reading outcomes; match accepted cache keys to prompt hash and seed; ensure leave-one-task-out comparator selection does not use held-out labels through fitted mappings; report joint subset passes across both frames; label historical proxy gate as not computable from these forecasts. Secondary correlation intervals use the preregistered 10000 task draws.
