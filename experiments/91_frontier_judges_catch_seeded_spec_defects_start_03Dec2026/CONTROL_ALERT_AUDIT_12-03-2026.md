# 12-03-2026 — Exploratory check of Astra's reference-free identity alerts

As of 12-03-2026. This post-hoc diagnostic does not change any fixed label or reported rate. Selection: all 11 identity controls flagged by Astra in M1. It is not a new benchmark or a corrected false-alarm estimate.

The fixed-gold metric reports 11/25 identity alerts and 47/100 preserving-rewrite alerts. Some identity explanations identify literal Python/Lean differences rather than mistakes relative to the intended abstraction. Whether an abstraction is acceptable requires an explicit domain and task boundary; code-level reachability alone does not settle intended requirements.

| Identity task | Deterministic check of the proposed Python behavior | Limitation |
|---|---|---|
| Heap sort | `[0,-1]` passes Python `pre` and returns `[-1,0]`. | Lean accepts only `List Nat`; domain restriction is not a Python runtime restriction. |
| Integer string sequence | `-1` returns the empty string. | Lean accepts `Nat`; no explicit Python `pre` is supplied. |
| Counting sort | `[-2,1,-2]` passes Python `pre` and returns `[-2,-2,1]`. | Lean accepts only `List Nat`. |
| TLS downgrade | `(-1,2)` returns `-1`. | Lean accepts `Nat`; negative version codes may be outside intended domain even though the function accepts them. |
| Mean absolute deviation | Empty input raises `ZeroDivisionError`. | Lean `Pre` is True and the empty result is zero. This also affects the frozen witness-input interpretation. |
| Primality | `5*(10**400+1)` passes Python `pre` and raises `OverflowError`. | Lean models square root with exact natural arithmetic. |
| Statistical quantiles | Both floating-point examples pass `pre`: midpoint of `[1e16,1e16+2]` is `1e16`; midpoint after subtracting `1e16` from inputs is `1.0`, rather than translated output `0.0`. | Lean's rational translation theorem is true in its rational model; native floating-point behavior differs. |

These are seven checked literal code/model discrepancies, not seven newly adjudicated bad gold specifications. Original source docstrings and explicit Python preconditions were inspected. Intended-domain restrictions and permitted abstractions remain a separate judgment.

One proposed false assertion was refuted: for the lower-median task, Astra claimed that `Array.qpartition` on `[2,1]` returns pivot index 1, contradicting the strict upper bound. Lean replay returns **index 0 and array `[1,2]`**. The original theorem also uses only standard logical axioms. This is a concrete mistaken counterexample by the judge.

The three remaining identity alerts concern scope/abstraction: the encoding task's source also includes a decoder; the prime-Fibonacci Lean model uses finite fuel whereas Python searches without that bound; and the TPM model takes an abstract correctness flag without defining the hash-to-flag bridge. These were not turned into new labels or resolved by inventing intended requirements. No long prime-Fibonacci computation was run.

Evidence: `scripts/audit_control_alerts.py`, `results/control_alert_audit_12-03-2026.json`, the replay log, and `results/qpartition_control_audit.lean/.log`. The experiment's fixed-label certification verdict remains unchanged. Native-source correctness conclusions remain inconclusive until the interpretation is independently specified and validated.
