# 12-03-2026 — E85 amendments and pre-scoring freeze
Date: 12-03-2026, America/Los_Angeles.

## 08:04 PST — old packet recovery; no outcome scores inspected
All 75 old packet source/reference/candidate files were recovered from the existing vb100 input snapshot; every file SHA-256 agrees with TTJ28's committed input audit. The conditional recovery in PREREG succeeds. Run both fresh variants on old too. `old_requests.jsonl` SHA-256 is 9a9047c08932c478bf3ba426f8e00a712cc3270eb33eee02981800d0d54ad1ed. `old_artifacts.jsonl` SHA-256 is 0fbb063727121e14dc9f1351edf3204a0211d255affc00ee72d1105aa5b10056. This extends fresh inference to the prespecified old and pooled secondary frames; no decision rule changes.

Transport clarification: the Claude SDK uses an additional system wrapper: “You are a single-call rating forecaster. Use only the supplied packet. Do not use tools, files, network, or external context.” Claude tools are disabled. Codex uses the historical read-only CLI transport and rejects any returned tool-use event. Antigravity has its own agent system context. Stored prompt hashes identify the shared H4 payload, not provider-internal system context; harness differences remain a limitation. The two seed values identify prompt variants, not provider sampling seeds.
