#!/usr/bin/env python3
"""12-03-2026 Exp 86 forecast runner: fresh frontier-judge calls for the 13-configuration panel.

No outcome scoring happens here; ratings are never read. One JSONL per configuration in forecasts/,
resumable: a (config, item_id, prompt_sha256, seed) key with status ok is never re-called.
Harnesses (all no tools where the CLI allows it; keys/tokens read inside this process only, never printed):
  codex  : Codex CLI `codex exec`, CODEX_HOME=~/.codex-stanford (ChatGPT plan), gpt-6-astra, reasoning high
  claude : Claude Code CLI `claude -p --tools ''`, Stanford (su) subscription OAuth token, claude-opus-5-5, effort high
  agy    : Antigravity CLI `agy -p`, models gemini-4-carbon-high / gemini-4-neon-high / claude-sonnet-5-5-high
  grok   : Grok CLI `grok -p --tools ''`, grok-4.7, effort high
  gw     : Stanford AI API gateway (pay-per-call, counted), claude-fable-5-1, reasoning_effort medium (EXTRA arm X_fable_PF only)
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from prompts86 import EXP, build_all
from parse86 import parse

LOCK = threading.Lock()
SEED = 86
CONFIGS = {
    # id: (model, harness, style)
    "C01_astra_PF": ("gpt-6-astra", "codex", "PF"),
    "C02_astra_RS": ("gpt-6-astra", "codex", "RS"),
    "C03_astra_COT": ("gpt-6-astra", "codex", "COT"),
    "C04_opus_PF": ("claude-opus-5-5", "claude", "PF"),
    "C05_opus_RS": ("claude-opus-5-5", "claude", "RS"),
    "C06_opus_PW": ("claude-opus-5-5", "claude", "PW"),
    "C07_carbon_PF": ("gemini-4-carbon-high", "agy", "PF"),
    "C08_carbon_COT": ("gemini-4-carbon-high", "agy", "COT"),
    "C09_neon_PF": ("gemini-4-neon-high", "agy", "PF"),
    "C10_neon_PW": ("gemini-4-neon-high", "agy", "PW"),
    "C11_sonnet_PF": ("claude-sonnet-5-5-high", "agy", "PF"),
    "C12_grok_PF": ("grok-4.7", "grok", "PF"),
    "C13_sonnet_RS": ("claude-sonnet-5-5-high", "agy", "RS"),
    # EXTRA arm, never in the gate: 40 sealed-test files only (run with --splits test)
    "X_fable_PF": ("claude-fable-5-1", "gw", "PF"),
}
FABLE_PRICE = (10.0e-6, 50.0e-6)  # USD per input / output token (Anthropic list price, claude-api skill 2026-10-06 cache)
DROP_ENV = {"ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "XAI_API_KEY", "CLAUDECODE", "CLAUDE_CODE_CHILD_SESSION",
            "CLAUDE_CODE_SESSION_ID", "CLAUDE_PID", "CLAUDE_CODE_MESSAGING_SOCKET", "CLAUDE_CODE_MESSAGING_TOKEN",
            "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_EXECPATH", "CLAUDE_EFFORT", "CLAUDE_CODE_SESSION_ATTENDED"}


def clean_env():
    return {k: v for k, v in os.environ.items() if k not in DROP_ENV}


def call_cli(model, harness, prompt, timeout):
    env = clean_env()
    usage = None
    with tempfile.TemporaryDirectory() as empty:
        if harness == "codex":
            env["CODEX_HOME"] = os.environ.get("E86_CODEX_HOME", str(Path.home() / ".codex"))
            cmd = ["codex", "--ask-for-approval", "never", "exec", "--json", "--skip-git-repo-check", "--sandbox", "read-only",
                   "--model", model, "-c", 'web_search="disabled"', "-c", 'forced_login_method="chatgpt"', "-c", 'model_reasoning_effort="high"', "-"]
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=empty, env=env, timeout=timeout)
            text = ""
            for line in r.stdout.splitlines():
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                if ev.get("type") == "item.completed" and (ev.get("item") or {}).get("type") == "agent_message":
                    text = ev["item"].get("text", "")
                elif ev.get("type") == "turn.completed":
                    usage = ev.get("usage")
        elif harness == "claude":
            env.pop("CLAUDE_CODE_OAUTH_TOKEN", None)
            cmd = ["claude-personal-318", "-p", "--model", model, "--effort", "high", "--tools", "", "--output-format", "json"]
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=empty, env=env, timeout=timeout)
            text = ""
            try:
                d = json.loads(r.stdout)
                text = d.get("result") or ""
                usage = d.get("usage")
                if d.get("is_error"):
                    text = ""
            except ValueError:
                pass
            if "usage credits" in (r.stdout + r.stderr).lower():
                raise RuntimeError("STOP: claude CLI asks for usage credits; refusing to continue")
        elif harness == "agy":
            raise RuntimeError("STOP: Antigravity lane disabled by re-lane instruction")
            if len(prompt.encode()) > 131000:
                raise RuntimeError("prompt exceeds single-argv limit for agy")
            cmd = ["agy", "--dangerously-skip-permissions", "--model", model, f"-p={prompt}"]
            r = subprocess.run(cmd, input="", capture_output=True, text=True, cwd=empty, env=env, timeout=timeout)
            text = r.stdout.strip()
        elif harness == "grok":
            cmd = ["grok", "-p", prompt, "--model", model, "--effort", "high", "--tools", ""]
            r = subprocess.run(cmd, input="", capture_output=True, text=True, cwd=empty, env=env, timeout=timeout)
            text = r.stdout.strip()
        else:
            raise ValueError(harness)
    if r.returncode != 0 or not text:
        raise RuntimeError(f"{harness} exit={r.returncode} stderr_tail={r.stderr[-200:]!r}")
    return text, usage


class GW:
    """Stanford gateway, counted. Key read from file inside the process; never logged."""
    URL = "https://aiapi-prod.stanford.edu/v1/chat/completions"

    def __init__(self, ledger_path, cap):
        self.key = (Path.home() / "keys/stanford_stair_bm_gateway_key.txt").read_text().strip()
        self.path = Path(ledger_path); self.cap = cap
        self.d = json.loads(self.path.read_text()) if self.path.exists() else {"spent_usd_est": 0.0, "calls": 0, "prompt_tokens": 0, "completion_tokens": 0}

    def ok(self):
        return self.d["spent_usd_est"] < self.cap

    def call(self, model, system, user, timeout):
        body = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                "max_tokens": 16000, "reasoning_effort": "medium"}
        req = urllib.request.Request(self.URL, data=json.dumps(body).encode(), headers={"Authorization": "Bearer " + self.key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                d = json.loads(resp.read())
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"gateway HTTP {e.code}")
        u = d.get("usage") or {}
        pt, ct = int(u.get("prompt_tokens") or 0), int(u.get("completion_tokens") or 0)
        cost = pt * FABLE_PRICE[0] + ct * FABLE_PRICE[1]
        with LOCK:
            self.d["spent_usd_est"] += cost; self.d["calls"] += 1; self.d["prompt_tokens"] += pt; self.d["completion_tokens"] += ct
            tmp = self.path.with_suffix(".tmp"); tmp.write_text(json.dumps(self.d, indent=1)); tmp.replace(self.path)
        return (d["choices"][0]["message"].get("content") or ""), {"prompt_tokens": pt, "completion_tokens": ct, "cost_usd_est": cost}


def run(cfg, rows, workers, retries, timeout, cap):
    model, harness, style = CONFIGS[cfg]
    out = EXP / "forecasts" / f"{cfg}.jsonl"
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            r = json.loads(l)
            if r.get("status") == "ok":
                done.add((r["item_id"], r["prompt_sha256"], r["seed"]))
    todo = [r for r in rows if (r["item_id"], r["prompt_sha256"], SEED) not in done]
    print(f"[{cfg}] {len(rows) - len(todo)} cached, {len(todo)} to call", flush=True)
    gw = GW(EXP / "logs/gateway_ledger.json", cap) if harness == "gw" else None
    stop = threading.Event()

    def one(row):
        if stop.is_set():
            return "skipped"
        t0 = time.time(); err = ""
        for a in range(retries + 1):
            if gw and not gw.ok():
                err = "SPEND_CAP_REACHED"; stop.set(); break
            try:
                if gw:
                    text, usage = gw.call(model, row["system"], row["user"], timeout)
                else:
                    text, usage = call_cli(model, harness, row["system"] + "\n\n" + row["user"], timeout)
                parsed = parse(style, text)
                if parsed is not None:
                    rec = {"config": cfg, "model": model, "harness": harness, "style": style, "item_id": row["item_id"], "task": row["task"],
                           "prompt_sha256": row["prompt_sha256"], "seed": SEED, "status": "ok", "parsed": parsed, "raw_response": text[:30000],
                           "lane": ("personal-codex" if harness == "codex" else "personal-claude" if harness == "claude" else harness), "usage": usage, "attempt": a + 1, "elapsed_seconds": round(time.time() - t0, 1),
                           "date": datetime.now(ZoneInfo("America/Los_Angeles")).isoformat(timespec="seconds")}
                    with LOCK, out.open("a") as f:
                        f.write(json.dumps(rec) + "\n")
                    return "ok"
                err = f"unparsable: {text[-160:]!r}"
            except subprocess.TimeoutExpired:
                err = "timeout"
            except Exception as e:  # noqa: BLE001
                err = str(e)[:300]
                if err.startswith("STOP"):
                    stop.set(); break
            time.sleep(min(60, 5 * 2 ** a))
        with LOCK, out.open("a") as f:
            f.write(json.dumps({"config": cfg, "model": model, "harness": harness, "style": style, "item_id": row["item_id"], "task": row["task"],
                                "prompt_sha256": row["prompt_sha256"], "seed": SEED, "status": "error", "error": err,
                                "date": datetime.now(ZoneInfo("America/Los_Angeles")).isoformat(timespec="seconds")}) + "\n")
        return "error"

    n = {"ok": 0, "error": 0, "skipped": 0}
    with cf.ThreadPoolExecutor(workers) as ex:
        for i, s in enumerate(ex.map(one, todo)):
            n[s] += 1
            if (i + 1) % 5 == 0 or i + 1 == len(todo):
                extra = f" gw_spend_est={gw.d['spent_usd_est']:.3f}" if gw else ""
                print(f"[{cfg}] {i + 1}/{len(todo)} {n}{extra} {time.strftime('%H:%M:%S')}", flush=True)
    print(f"[{cfg}] FINISHED {n}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", required=True, help="comma list of config ids")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--cap-usd", type=float, default=20.0)
    ap.add_argument("--items", default="", help="comma list of item ids (pilot); default all 100")
    ap.add_argument("--splits", default="", help="restrict to splits, e.g. train (pilot)")
    a = ap.parse_args()
    allp = build_all()
    for cfg in a.configs.split(","):
        rows = allp[CONFIGS[cfg][2]]
        if a.items:
            keep = set(a.items.split(",")); rows = [r for r in rows if r["item_id"] in keep]
        if a.splits:
            keep = set(a.splits.split(",")); rows = [r for r in rows if r["split"] in keep]
        run(cfg, rows, a.workers, a.retries, a.timeout, a.cap_usd)


if __name__ == "__main__":
    assert not (EXP / "results/frozen_forecasts.json").exists(), "Forecasts frozen; inference closed"
    main()
