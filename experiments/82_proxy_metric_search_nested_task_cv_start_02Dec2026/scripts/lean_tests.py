#!/usr/bin/env python3
"""Exp 82 (12-02-2026): label-free visible-test pass fraction of the 100 rated VeriBench candidate files.

Deterministic CPU code plus Lean v4.22.0 / Mathlib 79e94a09; no model call, reads no human rating values
(only the item_id -> candidate_file join from the histogram CSV's identifier columns).

For each candidate file: one `lake env lean --json <copy>` run (900 s timeout) in a Lean project with the same toolchain
and Mathlib revision as the rating packet. test_pass_frac = fraction of the candidate's `example` declarations with no
Lean error message inside the declaration's line range. Zero examples -> compile_ok. Timeout or a file-level error
before the first example (for example a failed import) -> 0, logged.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
WORK = EXP.parents[2]  # .../work_E82
HIST = EXP.parent / "72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N_live.csv"
PACKET = WORK / "ttj/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/rating_task_packet/main_rating_task"
COMPILE_JSON = WORK / "ttj/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/support/LEAN_COMPILE_STATUS_MAIN_PACKET.json"
LEAN_PROJECT = Path("/lfs/skampere1/0/brando9/rl4cv_e09/lean_runtime")  # lean4 v4.22.0, mathlib 79e94a09 (see AMENDMENTS)
EX_RE = re.compile(r"^(\s*)(?:@\[[^\]]*\]\s*)?example\b")


def example_ranges(lines: list[str]) -> list[tuple[int, int]]:
    """1-indexed inclusive line ranges of every `example` declaration."""
    out = []
    for i, ln in enumerate(lines):
        m = EX_RE.match(ln)
        if not m:
            continue
        ind = len(m.group(1))
        j = i + 1
        while j < len(lines):
            s = lines[j]
            if s.strip() and (len(s) - len(s.lstrip())) <= ind:
                break
            j += 1
        out.append((i + 1, j))  # line j (1-indexed) is the last line of the decl
    return out


def run_one(rel: str, timeout: int) -> dict:
    src = PACKET / rel
    text = src.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    ranges = example_ranges(lines)
    tmpd = Path(tempfile.mkdtemp(prefix="e82lean_", dir="/tmp"))
    f = tmpd / "Cand.lean"
    shutil.copy(src, f)
    t0 = time.time()
    status, msgs = "ok", []
    try:
        p = subprocess.run(["lake", "env", "lean", "--json", str(f)], cwd=LEAN_PROJECT, capture_output=True, text=True, timeout=timeout)
        for ln in p.stdout.splitlines():
            ln = ln.strip()
            if ln.startswith("{"):
                try:
                    msgs.append(json.loads(ln))
                except json.JSONDecodeError:
                    pass
        rc = p.returncode
    except subprocess.TimeoutExpired:
        status, rc = "timeout", None
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)
    errs = [m for m in msgs if m.get("severity") == "error"]
    err_lines = [int(m.get("pos", {}).get("line", 0)) for m in errs]
    n_ex = len(ranges)
    first_ex = ranges[0][0] if ranges else None
    import_fail = any("unknown module" in str(m.get("data", "")) or "unknown package" in str(m.get("data", "")) for m in errs)
    passed = sum(1 for (a, b) in ranges if not any(a <= L <= b for L in err_lines))
    return {"candidate_file": rel, "status": status, "returncode": rc, "seconds": round(time.time() - t0, 1),
            "n_examples": n_ex, "n_examples_passed": passed if status == "ok" else 0,
            "n_errors": len(errs), "import_fail": import_fail,
            "early_error_before_first_example": bool(first_ex and any(L < first_ex for L in err_lines)),
            "first_error": (str(errs[0].get("data", ""))[:200].replace("\n", " ") if errs else "")}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=12)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    with HIST.open(newline="") as fh:
        rows = [(r["item_id"], r["candidate_file"]) for r in csv.DictReader(fh)]  # identifier columns only
    rows.sort()
    if args.limit:
        rows = rows[: args.limit]
    comp = {r["file"]: bool(r["compiles"]) for r in json.loads(COMPILE_JSON.read_text())["rows"]}
    uniq = sorted({c for _, c in rows})
    with ThreadPoolExecutor(args.jobs) as ex:
        res = dict(zip(uniq, ex.map(lambda r: run_one(r, args.timeout), uniq)))
    out = EXP / "results" / ("lean_test_pass.csv" if not args.limit else "lean_test_pass_smoke.csv")
    keys = ["item_id", "candidate_file", "compile_ok_packet", "compile_ok_here", "n_examples", "n_examples_passed", "test_pass_frac", "rule", "status", "returncode", "seconds", "n_errors", "import_fail", "early_error_before_first_example", "first_error"]
    with out.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for iid, rel in rows:
            r = res[rel]
            cok_here = int(r["status"] == "ok" and r["n_errors"] == 0)
            cok = int(comp.get(rel, False))
            if r["status"] != "ok" or r["import_fail"]:
                frac, rule = 0.0, "timeout_or_import_fail_0"
            elif r["n_examples"] == 0:
                frac, rule = float(cok), "no_examples_compile_ok"
            elif r["early_error_before_first_example"]:
                frac, rule = 0.0, "file_level_error_before_examples_0"
            else:
                frac, rule = r["n_examples_passed"] / r["n_examples"], "fraction"
            w.writerow({"item_id": iid, "candidate_file": rel, "compile_ok_packet": cok, "compile_ok_here": cok_here, "test_pass_frac": round(frac, 6), "rule": rule,
                        **{k: r[k] for k in keys if k in r and k not in ("candidate_file",)}})
            print(iid, rel, r["status"], r["n_examples"], r["n_examples_passed"], r["n_errors"], r["seconds"], flush=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
