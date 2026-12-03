"""12-03-2026 Exp 86 freeze: SHA-256 and coverage of every forecast file, written BEFORE scoring. No rating is read."""
import hashlib
import json
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo

from prompts86 import EXP, build_all
from run86 import CONFIGS

allp = build_all()
out = {"date": "12-03-2026", "frozen_at": datetime.now(ZoneInfo("America/Los_Angeles")).isoformat(timespec="seconds"), "files": {}}
for cfg, (model, harness, style) in CONFIGS.items():
    p = EXP / "forecasts" / f"{cfg}.jsonl"
    if not p.exists():
        continue
    rows = [json.loads(l) for l in p.read_text().splitlines()]
    want = {r["item_id"]: r["prompt_sha256"] for r in allp[style]}
    ok = {r["item_id"] for r in rows if r["status"] == "ok" and r.get("seed") == 86 and want.get(r["item_id"]) == r["prompt_sha256"]}
    from parse86 import parse
    for r in rows:
        if r["status"] == "ok":
            assert parse(style, r["raw_response"]) == r["parsed"], (cfg, r["item_id"], "raw parser mismatch")
    u = Counter()
    for r in rows:
        us = r.get("usage") or {}
        for k in ("input_tokens", "output_tokens", "cached_input_tokens", "prompt_tokens", "completion_tokens", "cost_usd_est"):
            if isinstance(us.get(k), (int, float)):
                u[k] += us[k]
        if isinstance(us.get("input_tokens"), (int, float)) is False and isinstance(us.get("prompt_tokens"), (int, float)) is False:
            u["calls_without_token_counts"] += 1
    out["files"][cfg] = {"model": model, "harness": harness, "style": style, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                         "harness_counts": dict(Counter(r["harness"] for r in rows if r["status"] == "ok")), "missing_item_ids": sorted(set(want) - ok), "rows": len(rows), "status_counts": dict(Counter(r["status"] for r in rows)), "valid_files": len(ok),
                         "complete_100": len(ok) == 100, "usage_sums": dict(u)}
(EXP / "results/frozen_forecasts.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: (v["valid_files"], v["status_counts"]) for k, v in out["files"].items()}, indent=0))
