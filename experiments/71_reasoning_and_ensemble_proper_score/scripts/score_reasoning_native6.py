#!/usr/bin/env python3
"""Two-stage reasoning-first -> native 6-class digit-logprob scorer for experiment 71B.

Stage 1: concise rubric-grounded critique (no numeric score).
Stage 2: single digit 0..5 with logprobs, parsed by 69B digit_probs_from_top.

Hard spend cap defaults to $40 across a shared ledger. No Gemini / agy.
The API key is read from a file and is never written to outputs.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "experiments/69_proxy_target_proper_score/69b/scripts"))
from common import (  # noqa: E402
    RUBRIC, TRUNC, build_user, digit_probs_from_top, items_from_ratings,
    read_capped, reject_model, sha256_text, within_cap,
)

SPEND_CAP_USD = 40.0
FORBIDDEN = ("gemini", "agy", "antigravity")
STAGE1_MAX_TOKENS = 250
STAGE1_GPT5_MAX_COMPLETION = 400
STAGE2_GPT5_MAX_COMPLETION = 16
SOURCE_TRUNC = TRUNC

# Official standard short-context prices, USD per 1M tokens, as of 11-29-2026.
PRICES = {
    "gpt-4.1": {"input": 2.00, "output": 8.00, "cached": 0.50},
    "gpt-4.1-mini": {"input": 0.40, "output": 1.60, "cached": 0.10},
    "gpt-5.4": {"input": 2.50, "output": 15.00, "cached": 0.25},
    "gpt-5.4-mini": {"input": 0.75, "output": 4.50, "cached": 0.075},
}

STAGE1_SYSTEM = """You are a careful Lean formalization reviewer. Write a concise rubric-grounded critique of the AGENT Lean relative to the GOLD Lean and the source problem. Check: (1) semantic faithfulness to the source problem, (2) missing hypotheses or omitted gold guarantees, (3) trivialization (vacuous goals, unsound weakenings), and (4) Lean formalization quality of the theorem statements (not proof style). Be specific and terse. Do not assign a numeric score. Maximum 200 words."""


def price_for(model: str) -> dict:
    if model in PRICES:
        return PRICES[model]
    for key, val in PRICES.items():
        if model.startswith(key):
            return val
    raise SystemExit(f"no price card for model {model!r}; refusing to call without a cap")


def usage_cost(model: str, usage: dict) -> tuple[float, dict]:
    prices = price_for(model)
    prompt = int(usage.get("prompt_tokens") or usage.get("input_tokens") or 0)
    completion = int(usage.get("completion_tokens") or usage.get("output_tokens") or 0)
    details = usage.get("prompt_tokens_details") or {}
    cached = int(details.get("cached_tokens") or usage.get("cached_tokens") or 0)
    cached = min(cached, prompt)
    uncached = max(prompt - cached, 0)
    cost = (uncached * prices["input"] + cached * prices["cached"] + completion * prices["output"]) / 1e6
    return cost, {
        "prompt_tokens": prompt,
        "completion_tokens": completion,
        "cached_tokens": cached,
        "cost_usd": cost,
    }


def conservative_call_cost(model: str, n_chars: int, max_out: int) -> float:
    prices = price_for(model)
    # ~4 chars/token plus 30% slack, never under-estimate the cap gate
    tokens = int(n_chars / 4 * 1.3) + 64
    return (tokens * prices["input"] + max_out * prices["output"]) / 1e6


def load_ledger(path: Path) -> dict:
    if path.is_file():
        return json.loads(path.read_text())
    return {"spent_usd": 0.0, "calls": 0, "by_model": {}}


def save_ledger(path: Path, ledger: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(ledger, indent=2) + "\n")
    tmp.replace(path)


def load_rows(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def write_rows(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    tmp.replace(path)


def read_source(packet: Path | None, task: str) -> tuple[str, bool]:
    if packet is None:
        return "", False
    rel = f"{task}/python_source/source.py"
    path = packet / rel
    if not path.is_file():
        return "", False
    return read_capped(packet, rel)


def pack_item(item: dict, packet: Path | None) -> dict:
    if packet is None:
        gold, cand, source = f"ITEM {item['item_id']} (packet missing)", "", ""
        truncated = False
    else:
        gold, gcut = read_capped(packet, item["gold_file"])
        cand, ccut = read_capped(packet, item["candidate_file"])
        source, scut = read_source(packet, item["task"])
        truncated = gcut or ccut or scut
    src_block = f"SOURCE PROBLEM:\n{source}\n\n" if source else ""
    user1 = f"{src_block}GOLD LEAN:\n{gold}\n\nAGENT LEAN:\n{cand}\n"
    return {**item, "user1": user1, "gold": gold, "cand": cand, "source": source, "truncated": truncated}


def stage2_user(rec: dict, critique: str) -> str:
    src_block = f"SOURCE PROBLEM:\n{rec['source']}\n\n" if rec.get("source") else ""
    return (
        f"{src_block}GOLD LEAN:\n{rec['gold']}\n\nAGENT LEAN:\n{rec['cand']}\n\n"
        f"YOUR CRITIQUE:\n{critique}\n\nAnswer with ONLY one digit, 0 to 5.\n"
    )


def openai_chat(base: str, key: str, body: dict, retries: int = 4) -> dict:
    data = json.dumps(body).encode()
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(
            base.rstrip("/") + "/chat/completions",
            data=data,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            last = exc
            payload = exc.read().decode(errors="replace")
            if exc.code in {429, 500, 502, 503, 504} and attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise SystemExit(f"OpenAI HTTP {exc.code}: {payload[:400]}") from exc
        except Exception as exc:  # noqa: BLE001
            last = exc
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise
    raise SystemExit(f"OpenAI call failed: {last}")


def extract_text(payload: dict) -> str:
    choice = payload["choices"][0]
    msg = choice.get("message") or {}
    content = msg.get("content")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") in {"text", "output_text"}:
                parts.append(block.get("text") or "")
        return "\n".join(parts).strip()
    return (choice.get("text") or "").strip()


def extract_pairs(payload: dict) -> list[tuple[str, float]]:
    choice = payload["choices"][0]
    logprobs = choice.get("logprobs") or {}
    content = logprobs.get("content") or []
    if not content:
        return []
    top = content[0].get("top_logprobs") or []
    return [(row["token"], float(row["logprob"])) for row in top]


def stage1_body(model: str, user: str) -> dict:
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": STAGE1_SYSTEM},
            {"role": "user", "content": user},
        ],
    }
    if model.startswith("gpt-5"):
        # gpt-5.4 rejects temperature=0; only the default (1) is supported.
        body["max_completion_tokens"] = STAGE1_GPT5_MAX_COMPLETION
        body["reasoning_effort"] = "low"
    else:
        body["temperature"] = 0
        body["max_tokens"] = STAGE1_MAX_TOKENS
    return body


def stage2_body(model: str, user: str) -> dict:
    body = {
        "model": model,
        "logprobs": True,
        "messages": [
            {"role": "system", "content": RUBRIC},
            {"role": "user", "content": user},
        ],
    }
    if model.startswith("gpt-5"):
        # gpt-5.4 rejects temperature=0; only the default (1) is supported.
        body["max_completion_tokens"] = STAGE2_GPT5_MAX_COMPLETION
        body["reasoning_effort"] = "none"
        body["top_logprobs"] = 5
    else:
        body["temperature"] = 0
        body["max_tokens"] = 1
        body["top_logprobs"] = 10
    return body


def gpus_are_free(min_gpus: int = 2) -> tuple[bool, str]:
    try:
        import subprocess
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=index,utilization.gpu,memory.used", "--format=csv,noheader,nounits"],
            text=True,
        )
    except Exception as exc:  # noqa: BLE001
        return False, f"nvidia-smi failed: {exc}"
    free = []
    for line in out.strip().splitlines():
        idx, util, mem = [part.strip() for part in line.split(",")]
        if float(util) == 0 and float(mem) < 100:
            free.append(idx)
    if len(free) < min_gpus:
        return False, f"only {len(free)} completely free GPUs (need {min_gpus})"
    return True, ",".join(free)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--backend", choices=("vllm", "openai"), default="openai")
    ap.add_argument("--model", default="")
    ap.add_argument("--judge", default="")
    ap.add_argument("--packet-root", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--base-url", default=os.environ.get("CJ71_API_BASE", "https://api.openai.com/v1"))
    ap.add_argument("--api-key-file", default="")
    ap.add_argument("--cap", type=float, default=SPEND_CAP_USD)
    ap.add_argument("--ledger", default="")
    ap.add_argument("--probe", type=int, default=2)
    ap.add_argument("--tp", type=int, default=int(os.environ.get("CJ71_TP", "2")))
    ap.add_argument("--check-offline-only", action="store_true")
    args = ap.parse_args()

    model = args.model or ("dry-run" if args.dry_run else "")
    if not args.dry_run:
        if not model:
            raise SystemExit("set --model")
        reject_model(model)
        low = model.lower()
        if any(tok in low for tok in FORBIDDEN):
            raise SystemExit(f"refusing model {model!r}")

    judge = args.judge or (
        "dry_run_cot" if args.dry_run else
        ("snap_qwen3_8b_cot" if args.backend == "vllm" else f"api_{model.replace('-', '_').replace('.', '_').replace('/', '_')}_cot")
    )
    items = items_from_ratings()
    if len(items) != 100:
        raise SystemExit(f"expected 100 items, found {len(items)}")
    packet = Path(args.packet_root) if args.packet_root else None
    if packet is not None and not (packet / items[0]["gold_file"]).is_file():
        raise SystemExit(f"packet missing {items[0]['gold_file']}")

    if args.check_offline_only:
        ok, detail = gpus_are_free(2)
        cache = Path(os.environ.get("HF_HOME", os.path.expanduser("~/.cache/huggingface")))
        # A usable snapshot has a model dir, not just a lock file.
        hits = list(cache.glob("hub/models--Qwen--Qwen3-8B/snapshots/*"))
        print(json.dumps({"gpus_free": ok, "gpu_detail": detail, "qwen_snapshots": [str(p) for p in hits]}))
        raise SystemExit(0 if ok and hits else 2)

    packed = [pack_item(it, packet) for it in items]
    out_path = Path(args.out)
    rows = load_rows(out_path)
    done = {r["item_id"] for r in rows if r.get("probs") is not None or r.get("status") == "unmeasured_no_logprobs"}
    ledger_path = Path(args.ledger) if args.ledger else out_path.parent / "spend_ledger.json"
    ledger = load_ledger(ledger_path)
    spent = float(ledger.get("spent_usd") or 0.0)

    if args.dry_run:
        rows = []
        for rec in packed:
            rows.append({
                "judge": "dry_run_cot", "model": "dry-run", "source": "dry_run",
                "item_id": rec["item_id"], "task": rec["task"], "split": rec["split"],
                "probs": [0.0, 0.0, 0.0, 0.0, 0.0, 1.0], "digit_mass": 1.0,
                "cost_usd": 0.0, "status": "DRY_RUN",
                "critique": "dry-run critique",
                "prompt_sha256": sha256_text(STAGE1_SYSTEM + rec["user1"]),
                "truncated": rec["truncated"],
                "usage": {"stage1": {}, "stage2": {}},
            })
        write_rows(out_path, rows)
        print(json.dumps({"status": "DRY_RUN", "n": len(rows), "cost_usd": 0}))
        return

    if args.backend == "vllm":
        ok, detail = gpus_are_free(2)
        if not ok:
            raise SystemExit(f"refusing to launch vLLM: {detail}")
        os.environ.setdefault("VLLM_USE_FLASHINFER_SAMPLER", "0")
        os.environ.setdefault("VLLM_ATTENTION_BACKEND", "FLASH_ATTN")
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        from vllm import LLM, SamplingParams
        llm = LLM(
            model,
            tensor_parallel_size=args.tp,
            dtype="bfloat16",
            max_model_len=16384,
            gpu_memory_utilization=0.9,
        )
        tok = llm.get_tokenizer()

        def render(system: str, user: str) -> str:
            msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
            try:
                return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
            except TypeError:
                return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)

        pending = [rec for rec in packed if rec["item_id"] not in done]
        if pending:
            chats = [render(STAGE1_SYSTEM, rec["user1"]) for rec in pending]
            s1 = llm.generate(chats, SamplingParams(max_tokens=STAGE1_MAX_TOKENS, temperature=0.0))
            critiques = []
            for rec, out in zip(pending, s1):
                critiques.append((rec, (out.outputs[0].text or "").strip()))
            chats2 = [render(RUBRIC, stage2_user(rec, critique)) for rec, critique in critiques]
            s2 = llm.generate(chats2, SamplingParams(max_tokens=1, temperature=0.0, logprobs=20))
            by_id = {r["item_id"]: r for r in rows}
            for (rec, critique), out in zip(critiques, s2):
                lp = out.outputs[0].logprobs[0] if out.outputs[0].logprobs else {}
                pairs = [(tok.convert_ids_to_tokens(tid), obj.logprob) for tid, obj in lp.items()]
                probs, mass = digit_probs_from_top(pairs)
                by_id[rec["item_id"]] = {
                    "judge": judge, "model": model, "source": "vllm",
                    "item_id": rec["item_id"], "task": rec["task"], "split": rec["split"],
                    "probs": None if probs is None else [float(x) for x in probs],
                    "digit_mass": mass, "cost_usd": 0.0,
                    "status": "measured" if probs is not None else "unmeasured_no_logprobs",
                    "critique": critique,
                    "prompt_sha256": sha256_text(STAGE1_SYSTEM + rec["user1"] + "\n" + critique),
                    "truncated": rec["truncated"],
                    "usage": {"stage1": {}, "stage2": {}},
                }
            rows = [by_id[it["item_id"]] for it in packed if it["item_id"] in by_id]
            write_rows(out_path, rows)
        print(json.dumps({
            "status": "VLLM", "n": len(rows), "cost_usd": 0.0,
            "measured": sum(r.get("probs") is not None for r in rows),
            "judge": judge,
        }))
        return

    if not args.api_key_file:
        raise SystemExit("API scoring needs --api-key-file")
    key = Path(args.api_key_file).read_text().strip()
    if not key:
        raise SystemExit("API key file is empty")
    by_id = {r["item_id"]: r for r in rows}
    pending = [rec for rec in packed if rec["item_id"] not in done]
    probe_costs: list[float] = []
    stopped = None
    for i, rec in enumerate(pending):
        max1 = STAGE1_GPT5_MAX_COMPLETION if model.startswith("gpt-5") else STAGE1_MAX_TOKENS
        max2 = STAGE2_GPT5_MAX_COMPLETION if model.startswith("gpt-5") else 1
        est = conservative_call_cost(model, len(STAGE1_SYSTEM) + len(rec["user1"]), max1)
        # Stage 2 estimate includes critique room
        est += conservative_call_cost(model, len(RUBRIC) + len(rec["user1"]) + 2000, max2)
        if not within_cap(spent, est, args.cap):
            stopped = "STOPPED_CAP"
            break
        payload1 = openai_chat(args.base_url, key, stage1_body(model, rec["user1"]))
        cost1, use1 = usage_cost(model, payload1.get("usage") or {})
        spent += cost1
        ledger["spent_usd"] = spent
        ledger["calls"] = int(ledger.get("calls") or 0) + 1
        ledger.setdefault("by_model", {}).setdefault(model, {"cost_usd": 0.0, "calls": 0})
        ledger["by_model"][model]["cost_usd"] += cost1
        ledger["by_model"][model]["calls"] += 1
        save_ledger(ledger_path, ledger)
        critique = extract_text(payload1)
        user2 = stage2_user(rec, critique)
        est2 = conservative_call_cost(model, len(RUBRIC) + len(user2), max2)
        if not within_cap(spent, est2, args.cap):
            stopped = "STOPPED_CAP_AFTER_STAGE1"
            # keep the critique but do not call stage 2; item stays unmeasured
            by_id[rec["item_id"]] = {
                "judge": judge, "model": model, "source": "api",
                "item_id": rec["item_id"], "task": rec["task"], "split": rec["split"],
                "probs": None, "digit_mass": 0.0, "cost_usd": cost1,
                "status": "unmeasured_cap_after_stage1", "critique": critique,
                "prompt_sha256": sha256_text(STAGE1_SYSTEM + rec["user1"]),
                "truncated": rec["truncated"],
                "usage": {"stage1": use1, "stage2": {}},
            }
            rows = [by_id[it["item_id"]] for it in packed if it["item_id"] in by_id]
            write_rows(out_path, rows)
            break
        payload2 = openai_chat(args.base_url, key, stage2_body(model, user2))
        cost2, use2 = usage_cost(model, payload2.get("usage") or {})
        spent += cost2
        ledger["spent_usd"] = spent
        ledger["calls"] = int(ledger.get("calls") or 0) + 1
        ledger["by_model"][model]["cost_usd"] += cost2
        ledger["by_model"][model]["calls"] += 1
        save_ledger(ledger_path, ledger)
        pairs = extract_pairs(payload2)
        probs, mass = digit_probs_from_top(pairs)
        item_cost = cost1 + cost2
        probe_costs.append(item_cost)
        by_id[rec["item_id"]] = {
            "judge": judge, "model": model, "source": "api",
            "item_id": rec["item_id"], "task": rec["task"], "split": rec["split"],
            "probs": None if probs is None else [float(x) for x in probs],
            "digit_mass": mass, "cost_usd": item_cost,
            "status": "measured" if probs is not None else "unmeasured_no_logprobs",
            "critique": critique,
            "prompt_sha256": sha256_text(STAGE1_SYSTEM + rec["user1"] + "\n" + critique),
            "truncated": rec["truncated"],
            "usage": {"stage1": use1, "stage2": use2},
        }
        rows = [by_id[it["item_id"]] for it in packed if it["item_id"] in by_id]
        write_rows(out_path, rows)
        if i + 1 == args.probe and pending:
            mean = sum(probe_costs) / max(len(probe_costs), 1)
            projected = spent + mean * (len(pending) - (i + 1))
            print(json.dumps({"status": "PROBE", "spent": spent, "projected_if_mean": projected, "cap": args.cap}), flush=True)

    measured = sum(r.get("probs") is not None for r in rows)
    print(json.dumps({
        "status": stopped or "API",
        "n": len(rows),
        "measured": measured,
        "cost_usd_ledger": spent,
        "cap": args.cap,
        "judge": judge,
    }))


if __name__ == "__main__":
    main()
