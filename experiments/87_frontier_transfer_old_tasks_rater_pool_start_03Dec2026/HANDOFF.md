# 12-03-2026 — E87 handoff for independent review

Date: 12-03-2026. As of 2026-12-03T09:14:29.854089-08:00

Literal preregistered decisions: H1 **NOT SUPPORTED**; H2 **REFUTED**. See results.md for every score and interval. Rater-pool causation is not identified by this uncrossed design.

Execution: skampere1, personal-codex lane, one experiment agent for ub9sc, no delegated agents. Deterministic CPU analysis; no separate Lean or differential-testing validation by the analysis harness. Fresh judges: Codex CLI/Stanford gateway gpt-6-astra high, guarded Stanford Claude Code/gateway claude-opus-5-5 high, Stanford gateway gpt-6.1-sol high as frontier fallback. Carbon included Antigravity CLI was incomplete; two direct Gemini high pilots returned 503. No GPUs, Vals Claude, paid overflow, credits purchase, emails, messages, issues, branches or PRs.

Coverage and costs (exact recorded counts; incomplete token receipts are explicitly documented in usage.json):
```json
{
  "coverage": {
    "claude-opus-5-5": {
      "failed": 0,
      "ok": 175,
      "unattempted": 0
    },
    "gemini-4-carbon-high": {
      "failed": 6,
      "ok": 43,
      "unattempted": 126
    },
    "gpt-6-astra": {
      "failed": 0,
      "ok": 175,
      "unattempted": 0
    },
    "gpt-6.1-sol": {
      "failed": 0,
      "ok": 175,
      "unattempted": 0
    }
  },
  "successful_harnesses": {
    "claude-opus-5-5": {
      "Stanford gateway OpenAI-compatible API": 153,
      "included-plan native CLI": 22
    },
    "gemini-4-carbon-high": {
      "included-plan native CLI": 43
    },
    "gpt-6-astra": {
      "Stanford gateway OpenAI-compatible API": 14,
      "included-plan native CLI": 161
    },
    "gpt-6.1-sol": {
      "Stanford gateway OpenAI-compatible API": 175
    }
  },
  "paid": {
    "claude-fable-5-1": {
      "budget_charge_usd": 0.00012,
      "calls_with_usage": 1,
      "calls_without_usage": 0,
      "counted_calls": 1,
      "input_tokens": 19,
      "output_tokens_including_thought_when_reported": 1,
      "statuses": {
        "ok": 1
      }
    },
    "claude-opus-5-5": {
      "budget_charge_usd": 5.400689000000002,
      "calls_with_usage": 154,
      "calls_without_usage": 0,
      "counted_calls": 154,
      "input_tokens": 2470787,
      "output_tokens_including_thought_when_reported": 91823,
      "statuses": {
        "ok": 154
      }
    },
    "gemini-4-carbon-high": {
      "budget_charge_usd": 0.605792,
      "calls_with_usage": 0,
      "calls_without_usage": 2,
      "counted_calls": 2,
      "input_tokens": 0,
      "output_tokens_including_thought_when_reported": 0,
      "statuses": {
        "http_error": 2
      }
    },
    "gpt-6-astra": {
      "budget_charge_usd": 3.0372525,
      "calls_with_usage": 15,
      "calls_without_usage": 0,
      "counted_calls": 15,
      "input_tokens": 214801,
      "output_tokens_including_thought_when_reported": 14107,
      "statuses": {
        "ok": 15
      }
    },
    "gpt-6.1-sol": {
      "budget_charge_usd": 4.963805999999996,
      "calls_with_usage": 176,
      "calls_without_usage": 0,
      "counted_calls": 176,
      "input_tokens": 1719045,
      "output_tokens_including_thought_when_reported": 133401,
      "statuses": {
        "ok": 176
      }
    }
  },
  "budget_charge_usd": 14.007659500000011
}
```

Evidence: PREREG.md at 14eb4eeb precedes outcomes; AMENDMENTS.md records prospective transport/implementation changes. results/forecast_freeze.json freezes all responses and dependencies before scoring. results/verification.json records exact rerun and independent table/decision reconstruction. results/privacy_check.json checks credentials and roster full names. logs/ contains bounded inference and deterministic analysis transcripts. Figures are matplotlib with grids, PNG and PDF.

Incomplete inputs: cross-pool rater identity crosswalk and crossed rated artifacts are unavailable; native identified records cover 251 of 316 ratings. All 316 histogram labels are scored; no missing identity or rating is imputed. Carbon does not have a complete 175 forecast set and is excluded under the preregistered eligibility gate. Recorded native attempt/token counts omit unknown receipts from earlier interrupted calls. Paid errors consume full conservative reservations, not claimed actual billed cost.

Independent mega QA after 12-07-2026: Gemini Carbon high, Claude, Codex xhigh and Grok should attack (1) whether target-adapted old-task LOTO has been mistaken for source-only transfer; (2) task/file mapping, frozen human counts, model completeness and no test-driven selection; (3) the unconstrained CE-map slope, ordinal fit stability, strong-baseline comparison and inherited H4 rubric exposure; (4) whether conditional task bootstraps understate uncertainty from overlapping training folds, fitted maps or finite raters; (5) H2 unequal training sizes and the confounding of task content, artifact quality and rater pool; (6) raw/adjusted gap calculations and human noise-floor interpretation; (7) whether shuffle controls expose weak within-task discrimination; (8) literal H1/H2 threshold application, missing native identities and model/harness/cost provenance; (9) the near-tied native-training choice and nominal wins of unselected calibrated arms, without replacing the registered primary verdict. No independent model QA has run for E87.

Reproduction: checkout this cert-judge result commit and clone brando90/trustworthy-theorem-judges as a sibling named ttj at 00a001f3503dbeb66496c51f64c5336b48dc7bb0. Use Python/dependency versions in results/usage.json. Run scripts/test87.py; scripts/analyze87.py --audit; scripts/analyze87.py; scripts/verify87.py; scripts/plot87.py; scripts/report87.py. Set OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. These commands make no model calls. Do not rerun forecast87.py, gateway87.py or gemini87.py to reproduce numbers: use the frozen responses.

Finished scope: collection and scoring have ended; independent review is deferred until after 12-07-2026. Future causal identification needs a separate crossed-rater/artifact design and additional tasks, not an inference that calibration alone identified a rater effect.

Repository-wide layout check at publication preparation: {"date": "12-03-2026", "as_of": "2026-12-03T09:14:29.338320-08:00", "returncode": 1, "output": ["Unregistered or retired experiment directory: experiments/86_frontier_only_gate_leave_judge_out_start_03Dec2026", "Unregistered or retired experiment directory: experiments/89_frontier_judges_vs_human_ceiling_start_03Dec2026", "Unregistered or retired experiment directory: experiments/90_seeded_spec_defect_set_lean_replay_labels_start_03Dec2026", "Unregistered or retired experiment directory: experiments/91_frontier_judges_catch_seeded_spec_defects_start_03Dec2026", "Unregistered or retired experiment directory: experiments/92_rater_proxy_vs_spec_defect_catching_start_03Dec2026"], "E87_registration_valid": true}. E87 has a valid own inventory row; unrelated sibling rows remain their owners’ responsibility.
