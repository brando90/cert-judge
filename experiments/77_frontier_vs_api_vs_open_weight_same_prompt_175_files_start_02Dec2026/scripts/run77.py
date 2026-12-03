#!/usr/bin/env python3
"""Exp 77: same-prompt judges (TTJ Exp 28 H4 zero-demo prompt, requests sha256 542bd9c4...) on 175 VeriBench files.

Lanes (one output JSONL per lane, resumable by id):
  api_verbal:<model>   OpenAI chat completions, H4 verbalized 6-class JSON (parse identical to TTJ Exp 28 parse_h4_json)
  api_native:<model>   OpenAI chat completions, same H4 prompt + single-digit suffix, first-token top logprobs -> 6-class
  grok_47              Grok CLI (grok-4.7, effort high, no tools), included plan, verbalized JSON
  vllm_verbal:<hf_id>  local vLLM (open-weight EXTRA arm), verbalized JSON
  vllm_native:<hf_id>  local vLLM (open-weight EXTRA arm), single digit with top-20 logprobs
The API key is read from a file into memory only; it is never printed or written.
"""
from __future__ import annotations
import argparse, concurrent.futures as cf, hashlib, json, math, os, subprocess, tempfile, threading, time, urllib.request, urllib.error
from pathlib import Path

REQ_SHA = "542bd9c42f45b3251d9a78e7732d55d33c4eec08c0221f87e9f620fa0b69ae77"
NATIVE_SUFFIX = ("\n\nIMPORTANT OUTPUT OVERRIDE FOR THIS RUN: do not output JSON. "
                 "Answer with ONLY the single digit final_score_0_5 (one of 0, 1, 2, 3, 4, 5) and nothing else.")
PRICES = {"gpt-4.1": {"input": 2.00, "output": 8.00, "cached": 0.50},
          "gpt-5.4": {"input": 2.50, "output": 15.00, "cached": 0.25},
          "gpt-5.4-mini": {"input": 0.75, "output": 4.50, "cached": 0.075}}
LOCK = threading.Lock()


def parse_h4_json(raw: str):
    """Verbatim logic of TTJ Exp 28 run_h4_frontier.parse_h4_json (same acceptance rule: |sum-1|<=0.05, renormalized)."""
    i = raw.find("{")
    if i < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(raw[i:])
        s = int(obj["final_score_0_5"]); dist = obj["score_distribution"]
        probs = [float(dist[str(k)]) for k in range(6)]; tot = sum(probs)
        if not (0 <= s <= 5) or any(p < 0 for p in probs) or abs(tot - 1.0) > 0.05:
            return None
        probs = [p / tot for p in probs]
        return {"final_score_0_5": s, "probs": probs, "expected_score": sum(k * p for k, p in enumerate(probs))}
    except Exception:
        return None


def digit_probs(pairs):
    """First-token top logprobs -> normalized 6-class probs over digits 0..5 (tokens stripped). None if no digit mass."""
    mass = [0.0] * 6
    for tok, lp in pairs:
        t = tok.strip()
        if len(t) == 1 and t in "012345":
            mass[int(t)] += math.exp(lp)
    tot = sum(mass)
    if tot <= 0:
        return None, 0.0
    return [m / tot for m in mass], tot


def price(model):
    for k in sorted(PRICES, key=len, reverse=True):
        if model.startswith(k):
            return PRICES[k]
    raise SystemExit(f"no price card for {model}")


def cost_of(model, usage):
    p = price(model); pt = int(usage.get("prompt_tokens") or 0); ct = int(usage.get("completion_tokens") or 0)
    cached = min(int((usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0), pt)
    return ((pt - cached) * p["input"] + cached * p["cached"] + ct * p["output"]) / 1e6, {"prompt_tokens": pt, "completion_tokens": ct, "cached_tokens": cached}


def openai_chat(key, body, retries=6):
    data = json.dumps(body).encode()
    for a in range(retries):
        req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=data,
                                     headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            if e.code in (429, 500, 502, 503, 504) and a < retries - 1:
                time.sleep(min(60, 3 * 2 ** a)); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
        except Exception as e:  # noqa: BLE001
            if a < retries - 1:
                time.sleep(min(60, 3 * 2 ** a)); continue
            raise RuntimeError(str(e)[:300])


def api_body(model, row, native):
    user = row["user"] + (NATIVE_SUFFIX if native else "")
    b = {"model": model, "messages": [{"role": "system", "content": row["system"]}, {"role": "user", "content": user}]}
    g5 = model.startswith("gpt-5")
    if native:
        b["logprobs"] = True; b["top_logprobs"] = 5 if g5 else 20
        if g5:
            b["reasoning_effort"] = "none"; b["max_completion_tokens"] = 16
        else:
            b["temperature"] = 0; b["max_tokens"] = 1
    else:
        if g5:
            b["reasoning_effort"] = "medium"; b["max_completion_tokens"] = 12000
        else:
            b["temperature"] = 0; b["max_tokens"] = 2000
    return b


class Ledger:
    def __init__(self, path, cap):
        self.path = Path(path); self.cap = cap
        self.d = json.loads(self.path.read_text()) if self.path.exists() else {"spent_usd": 0.0, "calls": 0, "by_lane": {}}

    def add(self, lane, c, tok):
        with LOCK:
            self.d["spent_usd"] += c; self.d["calls"] += 1
            e = self.d["by_lane"].setdefault(lane, {"usd": 0.0, "calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "cached_tokens": 0})
            e["usd"] += c; e["calls"] += 1
            for k in ("prompt_tokens", "completion_tokens", "cached_tokens"):
                e[k] += tok[k]
            tmp = self.path.with_suffix(".tmp"); tmp.write_text(json.dumps(self.d, indent=1)); tmp.replace(self.path)

    def ok(self):
        return self.d["spent_usd"] < self.cap


def do_api(lane, key, row, ledger):
    kind, model = lane.split(":", 1); native = kind == "api_native"
    payload = openai_chat(key, api_body(model, row, native))
    c, tok = cost_of(model, payload.get("usage") or {}); ledger.add(lane, c, tok)
    ch = payload["choices"][0]; text = ((ch.get("message") or {}).get("content") or "").strip()
    if native:
        top = ((ch.get("logprobs") or {}).get("content") or [{}])[0].get("top_logprobs") or []
        probs, m = digit_probs([(t["token"], t["logprob"]) for t in top])
        parsed = None if probs is None else {"probs": probs, "digit_mass": m, "argmax_text": text,
                                             "final_score_0_5": int(max(range(6), key=lambda k: probs[k])),
                                             "expected_score": sum(k * p for k, p in enumerate(probs))}
    else:
        parsed = parse_h4_json(text)
    return parsed, text, {**tok, "cost_usd": c, "model_returned": payload.get("model")}


def do_grok(row):
    env = {k: v for k, v in os.environ.items() if k not in {"ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "XAI_API_KEY"}}
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(["grok", "-p", "--model", "grok-4.7", "--effort", "high", "--tools", "", "--system-prompt-override", row["system"], row["user"]],
                           input="", capture_output=True, text=True, cwd=d, env=env, timeout=600)
    text = r.stdout.strip()
    if r.returncode != 0 or not text:
        raise RuntimeError(f"grok exit={r.returncode} stderr={r.stderr[-250:]}")
    return parse_h4_json(text), text, None


def run_remote(lane, rows, out, workers, key_file, cap, retries):
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            if l.strip():
                r = json.loads(l)
                if r.get("status") == "ok":
                    done.add(r["id"])
    todo = [r for r in rows if r["id"] not in done]
    print(f"[{lane}] {len(done)} done, {len(todo)} to run", flush=True)
    key = Path(key_file).read_text().strip() if lane.startswith("api_") else None
    ledger = Ledger(out.with_name(out.stem + "_spend.json"), cap) if key else None

    def one(row):
        t0 = time.time(); err = ""
        for a in range(retries + 1):
            if ledger and not ledger.ok():
                err = "SPEND_CAP_REACHED"; break
            try:
                parsed, text, usage = do_api(lane, key, row, ledger) if key else do_grok(row)
                if parsed is not None:
                    rec = {"id": row["id"], "task": row["task"], "set": row["set"], "lane": lane, "status": "ok", "parsed": parsed,
                           "raw_response": text[:20000], "usage": usage, "attempt": a + 1, "elapsed_seconds": round(time.time() - t0, 2), "requests_sha256": REQ_SHA}
                    with LOCK, out.open("a") as f:
                        f.write(json.dumps(rec) + "\n")
                    return "ok"
                err = f"unparsable: {text[:160]}"
            except Exception as e:  # noqa: BLE001
                err = str(e)[:300]
            time.sleep(2 * (a + 1))
        with LOCK, out.open("a") as f:
            f.write(json.dumps({"id": row["id"], "task": row["task"], "set": row["set"], "lane": lane, "status": "error", "error": err, "requests_sha256": REQ_SHA}) + "\n")
        return "error"

    n = {"ok": 0, "error": 0}
    with cf.ThreadPoolExecutor(workers) as ex:
        for i, s in enumerate(ex.map(one, todo)):
            n[s] += 1
            if (i + 1) % 10 == 0:
                print(f"[{lane}] {i+1}/{len(todo)} {n} spend={ledger.d['spent_usd']:.3f}" if ledger else f"[{lane}] {i+1}/{len(todo)} {n}", flush=True)
    print(f"[{lane}] FINISHED {n}", flush=True)


def run_vllm(lane, rows, out, tp, max_len, retry=False, max_tokens=0):
    from vllm import LLM, SamplingParams
    kind, model = lane.split(":", 1); native = kind == "vllm_native"
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    if retry:  # only ids without an ok row; appended; attempts: greedy with larger budget, then T=0.6 seeds 1, 2
        okids = {json.loads(l)["id"] for l in out.read_text().splitlines() if l.strip() and json.loads(l)["status"] == "ok"}
        rows = [r for r in rows if r["id"] not in okids]
        print(f"[{lane}] retry {len(rows)} ids", flush=True)
        if not rows:
            return
    llm = LLM(model=model, tensor_parallel_size=tp, max_model_len=max_len, trust_remote_code=True, seed=0, gpu_memory_utilization=0.88)
    tok = llm.get_tokenizer()
    prompts, keep = [], []
    for r in rows:
        msgs = [{"role": "system", "content": r["system"]}, {"role": "user", "content": r["user"] + (NATIVE_SUFFIX if native else "")}]
        kw = {"enable_thinking": False} if "qwen3" in model.lower() else {}
        try:
            p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **kw)
        except TypeError:
            p = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        n_tok = len(tok(p)["input_ids"])
        if n_tok > max_len - (8 if native else (max_tokens or (8192 if "gpt-oss" in model else 2048))):
            keep.append((r, None, f"prompt too long: {n_tok} tokens")); continue
        prompts.append(p); keep.append((r, len(prompts) - 1, ""))
    mt = max_tokens or (8192 if "gpt-oss" in model else 2048)
    sp = SamplingParams(max_tokens=1, temperature=0.0, logprobs=20) if native else SamplingParams(max_tokens=mt, temperature=0.0, seed=0)
    outs = llm.generate(prompts, sp)
    if retry and not native:
        for att, seed in ((2, 1), (3, 2)):
            bad = [j for j in range(len(prompts)) if parse_h4_json(outs[j].outputs[0].text.split("assistantfinal")[-1]) is None]
            if not bad:
                break
            o2 = llm.generate([prompts[j] for j in bad], SamplingParams(max_tokens=mt, temperature=0.6, seed=seed))
            for j, o in zip(bad, o2):
                outs[j] = o
    with out.open("a" if retry else "w") as f:
        for r, j, why in keep:
            rec = {"id": r["id"], "task": r["task"], "set": r["set"], "lane": lane, "requests_sha256": REQ_SHA}
            if j is None:
                rec.update(status="error", error=why)
            else:
                o = outs[j].outputs[0]; text = o.text
                if native:
                    lp = o.logprobs[0] if o.logprobs else {}
                    probs, m = digit_probs([(v.decoded_token or "", v.logprob) for v in lp.values()])
                    parsed = None if probs is None else {"probs": probs, "digit_mass": m, "final_score_0_5": int(max(range(6), key=lambda k: probs[k])),
                                                         "expected_score": sum(k * p for k, p in enumerate(probs))}
                else:
                    body = text.split("assistantfinal")[-1] if "assistantfinal" in text else text
                    parsed = parse_h4_json(body)
                rec.update(status="ok" if parsed else "error", parsed=parsed, raw_response=text[:20000], **({} if parsed else {"error": "unparsable"}))
            f.write(json.dumps(rec) + "\n")
    print(f"[{lane}] FINISHED ok={sum(1 for r,j,_ in keep if j is not None)} of {len(rows)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lane", required=True); ap.add_argument("--requests", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=6); ap.add_argument("--api-key-file", default="")
    ap.add_argument("--cap-usd", type=float, default=25.0); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--retries", type=int, default=2); ap.add_argument("--tp", type=int, default=1); ap.add_argument("--max-len", type=int, default=32768)
    ap.add_argument("--retry-failed", action="store_true"); ap.add_argument("--max-tokens", type=int, default=0)
    a = ap.parse_args()
    raw = Path(a.requests).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == REQ_SHA, "requests file sha256 mismatch"
    rows = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
    if a.limit:
        rows = rows[:2] + rows[-(a.limit - 2):] if a.limit > 2 else rows[:a.limit]  # smoke: old and new items
    if a.lane.startswith("vllm_"):
        run_vllm(a.lane, rows, a.out, a.tp, a.max_len, a.retry_failed, a.max_tokens)
    else:
        run_remote(a.lane, rows, a.out, a.workers, a.api_key_file, a.cap_usd, a.retries)


if __name__ == "__main__":
    main()
