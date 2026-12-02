#!/usr/bin/env python3
"""Experiment 72: $0 CPU re-score of frozen judge forecasts on refreshed VeriBench human ratings (N=316).

Scoring is deterministic CPU code. No model call, no API key, no prover run. Every forecast is read from a committed file.

Stages
  ratings   Build per-item rating histograms (de-identified) for N250 (committed 11-26-2026), N251 (committed 11-29-2026
            trustworthy-theorem-judges sync) and N_live (frozen snapshot CSV, or --live-fetch of the public sheets, read only).
            Writes per-rater COUNTS by rater id and per-item histograms. No rater names and no per-rater rows are written.
  analysis  Read ONLY the per-item histograms plus committed forecast files. Gate G0 first, then Panel A, Panel B,
            CI-width comparison, hypotheses H1-H5, tables and figure.
  all       ratings, then analysis (default).

Reused code (imported, never rewritten): experiments/69_proxy_target_proper_score/69b/scripts/common.py,
experiments/68_*/scripts/metrics.py, and the committed evaluators eval_69b.py, eval_69c.py, eval_71a.py.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import difflib
import hashlib
import io
import json
import math
import platform
import re
import subprocess
import sys
import urllib.request
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
RESULTS = EXP / "results"
EXP68_SCRIPTS = REPO / "experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts"
EXP69B_SCRIPTS = REPO / "experiments/69_proxy_target_proper_score/69b/scripts"
EXP69C_SCRIPTS = REPO / "experiments/69_proxy_target_proper_score/69c/scripts"
EXP71_SCRIPTS = REPO / "experiments/71_reasoning_and_ensemble_proper_score/scripts"
for _p in (EXP71_SCRIPTS, EXP69C_SCRIPTS, EXP69B_SCRIPTS, EXP68_SCRIPTS):
    sys.path.insert(0, str(_p))

import common as C  # noqa: E402  (69B: sealed split, item join on item_id, T06 item020 path fix)
import metrics as M  # noqa: E402  (68: proper scores, fitters, correlations)
import eval_69b as E69B  # noqa: E402
import eval_69c as E69C  # noqa: E402
import eval_71a as E71  # noqa: E402

B = 2000
SEED = 69
SNAPSHOTS = ("N250", "N251", "N_live")
SPLIT_NAME = {"train": "train", "val": "validation", "test": "test"}
LA = ZoneInfo("America/Los_Angeles")

TTJ_DEFAULT = REPO.parent / "trustworthy-theorem-judges"
P69B_FORECASTS = REPO / "experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl"
P71_DIR = REPO / "experiments/71_reasoning_and_ensemble_proper_score/results"
P71_COT = (P71_DIR / "forecasts_api_gpt_4_1_cot.jsonl", P71_DIR / "forecasts_api_gpt_5_4_cot.jsonl")
G0_TARGETS = {
    "eval_69b_all_measured": REPO / "experiments/69_proxy_target_proper_score/69b/results/eval_69b_all_measured.json",
    "eval_69c_all_measured": REPO / "experiments/69_proxy_target_proper_score/69c/results/eval_69c_all_measured.json",
    "eval_71a": P71_DIR / "eval_71a.json",
    "eval_71b_loto": P71_DIR / "eval_71b_loto.json",
    "eval_71b_sealed": P71_DIR / "eval_71b_sealed.json",
    "eval_71a_plus_71b_ensemble": P71_DIR / "eval_71a_plus_71b_ensemble.json",
}
G0_PRIMARY = ("eval_69b_all_measured", "eval_69c_all_measured", "eval_71a")

# SHA-256 pins from PREREG.md section 3 (full hash, or the prefix PREREG prints followed by "...").
PINS = [
    ("69b/scripts/common.py", "experiments/69_proxy_target_proper_score/69b/scripts/common.py", "92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b", "repo"),
    ("68/scripts/metrics.py", "experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts/metrics.py", "e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7", "repo"),
    ("69b forecasts_all_measured.jsonl", "experiments/69_proxy_target_proper_score/69b/results/forecasts_all_measured.jsonl", "679ca9e31632d83baead5c41a7f01790b9bbadfa043daf8f50e77fd990612b79", "repo"),
    ("71 forecasts_api_gpt_4_1_cot.jsonl", "experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_4_1_cot.jsonl", "774bcd5164467d6c0065d90f2d7fd18ec9de2a779a11ea6c6a52417a27faef99", "repo"),
    ("71 forecasts_api_gpt_5_4_cot.jsonl", "experiments/71_reasoning_and_ensemble_proper_score/results/forecasts_api_gpt_5_4_cot.jsonl", "3d89afd660643106a2999361df15762fa73927c81162c82911f538b67f4b979c", "repo"),
    ("eval_69b_all_measured.json", "experiments/69_proxy_target_proper_score/69b/results/eval_69b_all_measured.json", "a8d07e84", "repo"),
    ("eval_69c_all_measured.json", "experiments/69_proxy_target_proper_score/69c/results/eval_69c_all_measured.json", "7f3676aa", "repo"),
    ("eval_71a.json", "experiments/71_reasoning_and_ensemble_proper_score/results/eval_71a.json", "89b85a52", "repo"),
    ("ttj RAW_MANIFEST.json", "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/ratings/RAW_MANIFEST.json", "26884c226e5edf73842fdf61271ff7f80136c65b99fc4366749fa82c0eb7b7b0", "ttj"),
    ("ttj 27 judge_scores_h2_11-24-2026.csv", "experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026/data_11-24-2026/judge_scores_h2_11-24-2026.csv", "f659f35e6347b0eb589eb6f2c4b26b8be0d2d9032b1f242861659d481d8b8d03", "ttj"),
    ("ttj 27 h3_features_trainval_11-24-2026.csv", "experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026/results/h3_features_trainval_11-24-2026.csv", "2f2e6c5a", "ttj"),
    ("ttj 27 h3_features_test_11-24-2026.csv", "experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026/results/h3_features_test_11-24-2026.csv", "50ae8b64", "ttj"),
    ("ttj 28 h4_codex_astra", "experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/results/h4_codex_astra_11-26-2026.jsonl", "90a9a790", "ttj"),
    ("ttj 28 h4_agy_opus", "experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/results/h4_agy_opus_11-26-2026.jsonl", "9bdaa647", "ttj"),
    ("ttj 28 h4_agy_argon", "experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/results/h4_agy_argon_11-26-2026.jsonl", "3d7a096c", "ttj"),
]
PIN_GIT = {"cert-judge": "c44586a8706c19c4ab8a8f80bc362df3ee5a51ec", "trustworthy-theorem-judges": "0eacee05f3e0a707bb707d4dc01fe9617881b936"}

H2_FILE = "experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026/data_11-24-2026/judge_scores_h2_11-24-2026.csv"
H3_FILES = (
    "experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026/results/h3_features_trainval_11-24-2026.csv",
    "experiments/27_build_a_judge_that_beats_the_constant_forecast_on_held_out_tasks_old_new_ratings_start_24Nov2026/results/h3_features_test_11-24-2026.csv",
)
H4_DIR = "experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026/results"
H4_FILES = {
    "h4_codex_astra": "h4_codex_astra_11-26-2026.jsonl",
    "h4_agy_opus": "h4_agy_opus_11-26-2026.jsonl",
    "h4_agy_argon": "h4_agy_argon_11-26-2026.jsonl",
}
RATINGS_DIR_TTJ = "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/ratings"
PACKET_DIR_TTJ = "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/rating_task_packet/main_rating_task"
RATINGS_DIR_N250 = C.RATINGS

# Model and harness behind every forecast row (from the committed sources named in PREREG section 3).
JUDGE_INFO = {
    "api_gpt_4_1": "OpenAI gpt-4.1, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0)",
    "api_gpt_4_1_mini": "OpenAI gpt-4.1-mini, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0)",
    "api_gpt_5_4": "OpenAI gpt-5.4, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0)",
    "api_gpt_5_4_mini": "OpenAI gpt-5.4-mini, one-token digit-logprob read (69B scorer, OpenAI API, temperature 0)",
    "snap_qwen3_8b": "Qwen/Qwen3-8B, one-token digit-logprob read (69B scorer, vLLM on SNAP, temperature 0)",
    "api_gpt_4_1_cot": "OpenAI gpt-4.1, two-stage critique then digit-logprob (71B scorer, OpenAI API)",
    "api_gpt_5_4_cot": "OpenAI gpt-5.4, two-stage critique then digit-logprob (71B scorer, OpenAI API)",
    "H2_astra": "GPT-6 Astra (high reasoning), Codex CLI one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt",
    "H2_opus": "Claude Opus 5.5 (high), Claude Code one-turn, 3 repeats binned (alpha 0.5); Exp 25/27 H2 prompt",
    "H3_astra_native_probs": "GPT-6 Astra (high reasoning), Codex CLI one-turn, read-only, 4 rated train-task demonstrations; Exp 27 H3 verbalized 6-class probabilities",
    "h4_codex_astra": "OpenAI gpt-6-astra (high reasoning), Codex CLI one-turn, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities",
    "h4_agy_opus": "Anthropic claude-opus-5-5-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities",
    "h4_agy_argon": "Google gemini-4-argon-high via Antigravity agy CLI, zero-demo H4 prompt; Exp 28 verbalized 6-class probabilities",
    "edit_similarity_seqmatcher": "judge-free: difflib.SequenceMatcher ratio of gold vs candidate text, binned (no model)",
    "edit_similarity_levenshtein": "judge-free: Levenshtein.ratio of gold vs candidate text, binned (no model)",
    "length_ratio_capped": "judge-free: min(1, len(candidate)/len(gold)), binned (no model)",
    "seeded_random_uniform": "judge-free: numpy default_rng(69) uniform(0,1) per item (sorted item_id order), binned (no model)",
}
PANEL_A_JUDGES = ("api_gpt_4_1", "api_gpt_4_1_mini", "api_gpt_5_4", "api_gpt_5_4_mini", "snap_qwen3_8b", "api_gpt_4_1_cot", "api_gpt_5_4_cot")
PANEL_A_NATIVE5 = PANEL_A_JUDGES[:5]
PANEL_B_FRONTIER = ("H2_astra", "H2_opus", "H3_astra_native_probs", "h4_codex_astra", "h4_agy_opus", "h4_agy_argon")
PANEL_B_BASELINES = ("edit_similarity_seqmatcher", "edit_similarity_levenshtein", "length_ratio_capped", "seeded_random_uniform")
PANEL_B = PANEL_B_FRONTIER + PANEL_B_BASELINES
UNMEASURED = [
    {"judge": "snap_qwen3_8b_cot", "status": "UNMEASURED_OFFLINE_WEIGHTS_MISSING",
     "reason": "Qwen/Qwen3-8B weights were not loadable with HF_HUB_OFFLINE=1 on mercury2 when Experiment 71B ran; no forecast file exists; not scored here and not dropped silently."},
    {"judge": "exp67_P8_STRICT_B_gpt (Codex family)", "status": "NOT_RECOMPUTABLE_WITHOUT_NEW_CALLS",
     "reason": "Experiment 67 per-item outputs out_gpt.jsonl were never committed; rescoring on the 100 files needs new judge calls."},
    {"judge": "exp67_P8_STRICT_B_opus (Claude Opus family)", "status": "NOT_RECOMPUTABLE_WITHOUT_NEW_CALLS",
     "reason": "Experiment 67 per-item outputs out_opus.jsonl were never committed; rescoring on the 100 files needs new judge calls."},
    {"judge": "exp67_P8_STRICT_B_qwen (Qwen3-Coder family)", "status": "NOT_RECOMPUTABLE_WITHOUT_NEW_CALLS",
     "reason": "Experiment 67 per-item outputs out_qwen.jsonl were never committed; rescoring on the 100 files needs new judge calls."},
]


# ------------------------------------------------------------------ generic helpers
def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return jsonable(x.tolist())
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(jsonable(obj), indent=2, allow_nan=True) + "\n")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def width(block: dict) -> float:
    return float(block["hi"] - block["lo"])


def width_class(ratio: float) -> str:
    """PREREG section 4: exact rule for 'tighter'."""
    if not math.isfinite(ratio):
        return "undefined"
    if ratio <= 0.85:
        return "materially tighter"
    if ratio < 0.95:
        return "modestly tighter"
    if ratio <= 1.05:
        return "unchanged (task-limited)"
    return "wider"


def wins(block: dict) -> bool:
    """PREREG section 4: 'beats' = mean < 0 AND 95% CI hi < 0."""
    return bool(block["diff"] < 0 and block["hi"] < 0)


def reversal(block: dict) -> bool:
    """The opposite, significant direction: mean > 0 AND 95% CI lo > 0."""
    return bool(block["diff"] > 0 and block["lo"] > 0)


def split_delta(rhos: list[float]) -> float:
    """PREREG section 4: Delta_split_rho = max - min of rho over train, validation, test."""
    vals = [r for r in rhos if r is not None and math.isfinite(r)]
    return float(max(vals) - min(vals)) if len(vals) == 3 else float("nan")


def split_profile_improves(delta_old: float, delta_new: float, w_test_old: float, w_test_new: float, rho_test_new: float) -> bool:
    """PREREG section 4 rule for the 0.6/0.8/0.8 split jump."""
    if not all(math.isfinite(v) for v in (delta_old, delta_new, w_test_old, w_test_new, rho_test_new)):
        return False
    ratio = w_test_new / w_test_old if w_test_old > 0 else float("inf")
    return bool(delta_new < delta_old and ratio <= 0.85 and rho_test_new > 0)


# ------------------------------------------------------------------ ratings stage (the only code that sees raw rater rows)
def _committed_rows(ratings_dir: Path) -> list[dict]:
    """Reuse common.load_rating_rows (source_label == main, non-empty final_score_0_5) on another committed directory."""
    old = C.RATINGS
    C.RATINGS = Path(ratings_dir)
    try:
        rows = C.load_rating_rows()
    finally:
        C.RATINGS = old
    return rows


def _norm_rows(rows: list[dict]) -> tuple[list[dict], int]:
    """Drop rater A1 (Brando's own sheet, excluded by PREREG); return normalized rows and the dropped count."""
    out, dropped = [], 0
    for r in rows:
        rid = (r.get("rater_id") or r.get("rater") or "").strip()
        if rid == "A1":
            dropped += 1
            continue
        raw = r.get("final_score_0_5", r.get("score"))
        out.append({
            "rater_id": rid,
            "item_id": r["item_id"],
            "task_folder": r.get("task_folder", ""),
            "candidate_file": r["candidate_file"],
            "final_score_0_5": str(int(round(float(raw)))),
        })
    return out, dropped


def rows_from_snapshot(path: Path) -> list[dict]:
    with Path(path).open(newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh)]


def readme_extra_sheets(readme: Path, known: set[str]) -> list[dict]:
    """T30 is not in RAW_MANIFEST.json; its sheet id is in the experiment 09 README. Return it so it is fetched and logged, never dropped."""
    if not readme.exists():
        return []
    m = re.search(r"`(T30)`[^\n]*?https://docs\.google\.com/spreadsheets/d/([A-Za-z0-9_-]+)/", readme.read_text())
    return [{"rater_id": m.group(1), "spreadsheet_id": m.group(2), "packet": "native_main"}] if m and m.group(1) not in known else []


def fetch_live(raw_manifest: Path, fetcher=None, now: dt.datetime | None = None, readme: Path | None = None) -> tuple[list[dict], dict]:
    """Read-only public Google Sheets CSV export of the native_main sheets listed in RAW_MANIFEST.json (plus T30 from the README), in memory only."""
    manifest = json.loads(Path(raw_manifest).read_text())
    sheets = [f for f in manifest["files"] if f.get("packet") == "native_main"]
    sheets += readme_extra_sheets(readme or Path(raw_manifest).resolve().parents[1] / "README.md", {f["rater_id"] for f in sheets})

    def default_fetch(sheet_id: str) -> str:
        req = urllib.request.Request(f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv", headers={"User-Agent": "Mozilla/5.0"})
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")

    fetch = fetcher or default_fetch
    started = now or dt.datetime.now(dt.timezone.utc)
    rows, info = [], {}
    for sh in sheets:
        rid = sh["rater_id"]
        try:
            text = fetch(sh["spreadsheet_id"])
            parsed = list(csv.DictReader(io.StringIO(text)))
            n = 0
            for r in parsed:
                raw = (r.get("final_score_0_5") or "").strip()
                if raw == "" or not (r.get("item_id") or "").strip():
                    continue
                if r.get("source_label") not in (None, "", "main"):
                    continue
                try:
                    rows.append({"rater_id": rid, "item_id": r["item_id"].strip(), "task_folder": r.get("task_folder", ""),
                                 "candidate_file": (r.get("candidate_file") or "").strip(), "final_score_0_5": str(int(round(float(raw))))})
                    n += 1
                except ValueError:
                    continue
            info[rid] = {"rows": len(parsed), "scored": n, "error": None}
        except Exception as exc:  # noqa: BLE001  T30 returns HTTP 401: log it, never drop it silently
            info[rid] = {"rows": 0, "scored": 0, "error": str(exc)[:120]}
    return rows, {"sheets": info, "fetched_utc": started.strftime("%Y-%m-%dT%H:%M:%SZ")}


def fetch_stamp(fetched_utc: str) -> dict:
    t = dt.datetime.strptime(fetched_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    return {"fetched_utc": fetched_utc, "fetched_pst": t.astimezone(LA).strftime("%m-%d-%Y %H:%M:%S %Z")}


def hist_header() -> list[str]:
    return ["item_id", "task", "split", "candidate_file", "n_ratings"] + [f"c{k}" for k in range(6)]


def write_hist(path: Path, items: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(hist_header())
        for it in items:
            counts = [it["ratings"].count(k) for k in range(6)]
            w.writerow([it["item_id"], it["task"], SPLIT_NAME[it["split"]], it["candidate_file"], len(it["ratings"])] + counts)


def items_from_hist(path: Path) -> list[dict]:
    """Per-item histogram -> the item records the committed evaluators expect (ratings in ascending order)."""
    inv = {v: k for k, v in SPLIT_NAME.items()}
    items = []
    with Path(path).open(newline="") as fh:
        for row in csv.DictReader(fh):
            counts = [int(row[f"c{k}"]) for k in range(6)]
            ratings = [k for k in range(6) for _ in range(counts[k])]
            task = row["task"]
            if C.SPLIT[task] != inv[row["split"]]:
                raise ValueError(f"split mismatch for {row['item_id']}")
            items.append({"item_id": row["item_id"], "task": task, "split": C.SPLIT[task], "candidate_file": row["candidate_file"],
                          "gold_file": f"{task}/gold_lean/reference.lean", "ratings": ratings})
    return sorted(items, key=lambda it: it["item_id"])


def keyed_scores(rows: list[dict]) -> dict:
    return {(r["rater_id"], r["item_id"]): int(r["final_score_0_5"]) for r in rows}


def diff_snapshots(a: dict, b: dict) -> dict:
    common_keys = set(a) & set(b)
    return {"added": len(set(b) - set(a)), "removed": len(set(a) - set(b)),
            "score_edits_on_shared_cells": int(sum(1 for k in common_keys if a[k] != b[k])), "shared_cells": len(common_keys)}


def stage_ratings(args, ttj: Path) -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    r250, drop250 = _norm_rows(_committed_rows(RATINGS_DIR_N250))
    r251, drop251 = _norm_rows(_committed_rows(ttj / RATINGS_DIR_TTJ))
    if args.live_fetch:
        live_raw, info = fetch_live(ttj / RATINGS_DIR_TTJ / "RAW_MANIFEST.json")
        source = "live fetch of the public Google Sheets CSV export (read only, in memory)"
        snap_sha = None
        manifest_info = info["sheets"]
        stamp = fetch_stamp(info["fetched_utc"])
    else:
        snap = Path(args.snapshot)
        live_raw = rows_from_snapshot(snap)
        source = "frozen snapshot CSV shared by experiments 72, 73 and 74 (not committed; raw rows stay outside the repo)"
        snap_sha = sha256_file(snap)
        man = json.loads(Path(args.snapshot_manifest).read_text()) if args.snapshot_manifest else {}
        manifest_info = man.get("sheets", {})
        stamp = fetch_stamp(man["fetched_utc"]) if "fetched_utc" in man else {"fetched_utc": None, "fetched_pst": None}
    rlive, droplive = _norm_rows(live_raw)

    sets = {"N250": r250, "N251": r251, "N_live": rlive}
    receipt = {"snapshot_source": source, "snapshot_sha256": snap_sha, **stamp,
               "sheets_fetch_status": {k: {"scored": v.get("scored"), "error": v.get("error")} for k, v in manifest_info.items()},
               "unverified_sheets": sorted(k for k, v in manifest_info.items() if v.get("error")),
               "a1_rows_excluded": {"N250": drop250, "N251": drop251, "N_live": droplive}}
    counts = {}
    for name, rows in sets.items():
        items = C.items_from_ratings(rows)
        write_hist(RESULTS / f"ratings_item_hist_{name}.csv", items)
        per_rater = Counter(r["rater_id"] for r in rows)
        by_split = Counter()
        for it in items:
            by_split[SPLIT_NAME[it["split"]]] += len(it["ratings"])
        n_per_item = Counter(len(it["ratings"]) for it in items)
        counts[name] = {"total_ratings": len(rows), "n_items": len(items), "n_tasks": len({it["task"] for it in items}),
                        "per_rater_id_counts": dict(sorted(per_rater.items())), "ratings_by_split": dict(by_split),
                        "items_by_n_ratings": {str(k): v for k, v in sorted(n_per_item.items())}}
    counts["changes"] = {"N250_to_N251": diff_snapshots(keyed_scores(r250), keyed_scores(r251)),
                         "N251_to_N_live": diff_snapshots(keyed_scores(r251), keyed_scores(rlive)),
                         "N250_to_N_live": diff_snapshots(keyed_scores(r250), keyed_scores(rlive))}
    write_json(RESULTS / "rater_id_counts.json", counts)
    write_json(RESULTS / "rating_fetch_receipt.json", receipt)
    print("ratings stage:", {k: counts[k]["total_ratings"] for k in SNAPSHOTS}, receipt["fetched_pst"], receipt["fetched_utc"])


# ------------------------------------------------------------------ data containers
class Data:
    """One rating snapshot (N250, N251 or N_live) aligned to sorted item_id order."""

    def __init__(self, items: list[dict], name: str):
        self.name = name
        self.items = sorted(items, key=lambda it: it["item_id"])
        self.ids = [it["item_id"] for it in self.items]
        self.rl = [it["ratings"] for it in self.items]
        self.tasks = [it["task"] for it in self.items]
        self.t_arr = np.asarray(self.tasks)
        self.split = np.asarray([C.SPLIT[t] for t in self.tasks])
        self.human05 = np.asarray([float(np.mean(r)) for r in self.rl])
        self.n = len(self.items)
        self.all_tasks = sorted(set(self.tasks))
        self.test_tasks = list(dict.fromkeys(t for t in self.tasks if C.SPLIT[t] == "test"))
        self.n_ratings = int(sum(len(r) for r in self.rl))

    def idx(self, split: str) -> np.ndarray:
        return np.where(self.split == split)[0]


def per_task_vec(arr: np.ndarray, t_arr: np.ndarray, wanted: list[str]) -> np.ndarray:
    return np.asarray([float(arr[t_arr == w].mean()) for w in wanted])


# ------------------------------------------------------------------ forecasts (frozen, committed)
def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def load_panel_a(data: Data) -> tuple[dict, list[dict]]:
    """Return {judge: {probs (n,6), judge05}} for complete judges and a coverage log for every judge (failed rows are logged)."""
    rows = read_jsonl(P69B_FORECASTS) + read_jsonl(P71_COT[0]) + read_jsonl(P71_COT[1])
    by_judge: dict[str, dict] = {}
    log: dict[str, dict] = {}
    for r in rows:
        j = r["judge"]
        e = log.setdefault(j, {"judge": j, "model": r.get("model"), "source": r.get("source"), "rows": 0, "rows_without_probs": 0, "statuses": Counter()})
        e["rows"] += 1
        e["statuses"][str(r.get("status"))] += 1
        if r.get("probs") is None:
            e["rows_without_probs"] += 1
            continue
        by_judge.setdefault(j, {})[r["item_id"]] = np.asarray(r["probs"], dtype=float)
    out = {}
    cover = []
    for j in PANEL_A_JUDGES:
        have = by_judge.get(j, {})
        covered = sum(1 for i in data.ids if i in have)
        entry = dict(log.get(j, {"judge": j}))
        entry["statuses"] = dict(entry.get("statuses", {}))
        entry.update({"files_covered": covered, "files_total": data.n, "complete": covered == data.n, "description": JUDGE_INFO[j]})
        cover.append(entry)
        if covered == data.n:
            probs = np.vstack([have[i] for i in data.ids])
            out[j] = {"probs": probs, "judge05": probs @ np.arange(6), "scalar_fit": probs @ np.arange(6)}
    return out, cover


def load_panel_b(data: Data, ttj: Path) -> tuple[dict, list[dict]]:
    ids = data.ids
    cover: list[dict] = []
    out: dict[str, dict] = {}

    def add(name: str, probs: np.ndarray, scalar_01: np.ndarray, judge05: np.ndarray, note: str = "") -> None:
        out[name] = {"probs": probs, "judge05": judge05, "scalar_fit": scalar_01}
        cover.append({"judge": name, "files_covered": data.n, "files_total": data.n, "complete": True, "description": JUDGE_INFO[name], "note": note})

    def missing(name: str, covered: int, note: str) -> None:
        cover.append({"judge": name, "files_covered": covered, "files_total": data.n, "complete": False, "description": JUDGE_INFO[name], "note": note})

    # H2 (new set, 3 repeats each, binned alpha 0.5; scalar = median repeat / 5), as in Experiment 70 Study 4
    h2: dict[str, dict[str, list[float]]] = {}
    with (ttj / H2_FILE).open(newline="") as fh:
        for r in csv.DictReader(fh):
            if r["set"] == "new":
                h2.setdefault(r["judge"], {}).setdefault(r["item"], []).append(float(r["score_0to5"]) / 5.0)
    for name in ("H2_astra", "H2_opus"):
        smap = h2.get(name, {})
        covered = sum(1 for i in ids if i in smap)
        if covered < data.n:
            missing(name, covered, "NOT_COMPUTABLE: incomplete repeats")
            continue
        probs = np.vstack([M.binned_repeats_to_probs(smap[i], alpha=0.5) for i in ids])
        sc = np.asarray([float(np.median(smap[i])) for i in ids])
        add(name, probs, sc, 5.0 * sc, note="3 repeats per file")
    # H3 native probabilities (trainval and test files, native-heavy items only)
    h3p: dict[str, np.ndarray] = {}
    h3s: dict[str, float] = {}
    for rel in H3_FILES:
        with (ttj / rel).open(newline="") as fh:
            for r in csv.DictReader(fh):
                if r["item"].startswith("native-heavy"):
                    h3p[r["item"]] = M.validate_probs([float(r[f"p{k}"]) for k in range(6)])
                    h3s[r["item"]] = float(r["h3_score"]) / 5.0
    covered = sum(1 for i in ids if i in h3p)
    if covered == data.n:
        add("H3_astra_native_probs", np.vstack([h3p[i] for i in ids]), np.asarray([h3s[i] for i in ids]), 5.0 * np.asarray([h3s[i] for i in ids]),
            note="demonstrations drawn from train tasks (Exp 27 H3 prompt)")
    else:
        missing("H3_astra_native_probs", covered, "NOT_COMPUTABLE")
    # H4 (Experiment 28): verbalized 6-class probabilities; scalar for the ce_map fit = final_score_0_5 / 5
    for name, fname in H4_FILES.items():
        got: dict[str, dict] = {}
        n_bad = 0
        for r in read_jsonl(ttj / H4_DIR / fname):
            if r["id"].startswith("native-heavy"):
                p = (r.get("parsed") or {}).get("probs")
                if r.get("status") != "ok" or p is None:
                    n_bad += 1
                    continue
                got[r["id"]] = {"probs": M.validate_probs(p), "score": float(r["parsed"]["final_score_0_5"])}
        covered = sum(1 for i in ids if i in got)
        if covered == data.n:
            sc = np.asarray([got[i]["score"] / 5.0 for i in ids])
            add(name, np.vstack([got[i]["probs"] for i in ids]), sc, 5.0 * sc, note="final_score_0_5 used as the scalar")
        else:
            missing(name, covered, f"NOT_COMPUTABLE ({n_bad} rows without usable probs)")
    # Judge-free baselines from the packet files
    packet = ttj / PACKET_DIR_TTJ
    import Levenshtein  # noqa: WPS433  (installed in the experiment environment)
    seq, lev, ratio = [], [], []
    for it in data.items:
        task = it["task"]
        g = (packet / task / "gold_lean/reference.lean").read_text(encoding="utf-8", errors="replace")
        c = (packet / task / "agent_lean" / Path(it["candidate_file"]).name).read_text(encoding="utf-8", errors="replace")
        seq.append(difflib.SequenceMatcher(None, g, c).ratio())
        lev.append(float(Levenshtein.ratio(g, c)))
        ratio.append(min(1.0, len(c) / float(max(1, len(g)))))
    rand = np.random.default_rng(SEED).uniform(0.0, 1.0, size=data.n)
    for name, vec in (("edit_similarity_seqmatcher", seq), ("edit_similarity_levenshtein", lev), ("length_ratio_capped", ratio), ("seeded_random_uniform", rand)):
        v = np.asarray(vec, dtype=float)
        add(name, np.vstack([M.binned_repeats_to_probs([x], alpha=0.5) for x in v]), v, 5.0 * v)
    return out, cover


# ------------------------------------------------------------------ evaluation (uses metrics.py functions only)
def corr_block(x: np.ndarray, y: np.ndarray, tasks: np.ndarray, kind: str) -> dict:
    """Point estimate plus task-bootstrap 95% CI (B=2000, seed=69); finite_draws counts non-NaN draws."""
    fn = M.spearman_corr if kind == "spearman" else M.pearson_corr
    boot = M.task_cluster_bootstrap(list(tasks), lambda ii: fn(x[ii], y[ii]), draws=B, seed=SEED)
    lo, hi = boot["ci_lo"], boot["ci_hi"]
    return {"point": boot["point"], "lo": lo, "hi": hi,
            "width": (hi - lo) if (math.isfinite(lo) and math.isfinite(hi)) else float("nan"),
            "finite_draws": boot["finite_draws"], "draws": B, "n_tasks": boot["n_tasks"]}


def variant_report(probs: np.ndarray, judge05: np.ndarray, data: Data, idx: np.ndarray, task_list: list[str], const_probs: np.ndarray) -> dict:
    rl = [data.rl[i] for i in idx]
    L = M.per_item_losses(probs[idx], rl)
    Lc = M.per_item_losses(const_probs[idx], rl)
    t_sub = data.t_arr[idx]
    rps_t, ce_t, tvd_t = (per_task_vec(L[k], t_sub, task_list) for k in ("rps", "ce", "tvd"))
    c_rps, c_ce, c_tvd = (per_task_vec(Lc[k], t_sub, task_list) for k in ("rps", "ce", "tvd"))
    block = {}
    for key, a, b, seed in (("rps", rps_t, c_rps, SEED), ("ce", ce_t, c_ce, SEED + 1), ("tvd", tvd_t, c_tvd, SEED + 2)):
        m, lo, hi = E69B.boot_mean(a - b, seed)
        block[key] = {"diff": m, "lo": lo, "hi": hi, "draws": B, "finite_draws": B}
    agree = M.scalar_agreement_summary(judge05[idx], data.human05[idx])
    return {
        "rps": float(rps_t.mean()), "ce": float(ce_t.mean()), "tvd": float(tvd_t.mean()),
        "const_rps": float(c_rps.mean()), "const_ce": float(c_ce.mean()), "const_tvd": float(c_tvd.mean()),
        "mae_05": agree["mae_05"], "bias_05": agree["bias_05"], "judge_mean_05": agree["judge_mean_05"], "human_mean_05": agree["human_mean_05"],
        "vs_const": block, "beats_const_rps": wins(block["rps"]),
        "spearman": corr_block(judge05[idx], data.human05[idx], t_sub, "spearman"),
        "pearson": corr_block(judge05[idx], data.human05[idx], t_sub, "pearson"),
        "n_items": len(idx), "n_tasks": len(task_list),
        "per_task_rps": rps_t.tolist(), "per_task_const_rps": c_rps.tolist(), "tasks": list(task_list),
    }


def loto_eval(entry: dict, data: Data) -> dict:
    """25-task leave-one-task-out: raw forecast, ce_map and pearson_map fitted on the other 24 tasks, versus LOTO CONST."""
    probs, scalar, j05 = entry["probs"], entry["scalar_fit"], entry["judge05"]
    ce = np.zeros_like(probs)
    pe = np.zeros_like(probs)
    const = np.zeros_like(probs)
    for t in data.all_tasks:
        te = np.where(data.t_arr == t)[0]
        tr = np.where(data.t_arr != t)[0]
        trl = [data.rl[i] for i in tr]
        const[te] = M.fit_const(trl)(scalar[te])
        ce[te] = M.fit_ce_ordinal(scalar[tr], trl)(scalar[te])
        pe[te] = M.fit_pearson_gauss(scalar[tr], trl)(scalar[te])
    allidx = np.arange(data.n)
    out = {"const": variant_report(const, const @ np.arange(6), data, allidx, data.all_tasks, const)}
    for name, mat, j in (("raw", probs, j05), ("ce_map", ce, ce @ np.arange(6)), ("pearson_map", pe, pe @ np.arange(6))):
        out[name] = variant_report(mat, j, data, allidx, data.all_tasks, const)
    return out


def sealed_eval(entry: dict, data: Data) -> dict:
    """Sealed 10/5/10 split: maps and CONST fitted on the 10 train tasks, scored on the 10 test tasks."""
    probs, scalar, j05 = entry["probs"], entry["scalar_fit"], entry["judge05"]
    tr = data.idx("train")
    te = data.idx("test")
    trl = [data.rl[i] for i in tr]
    const = M.fit_const(trl)(np.zeros(data.n))
    ce = M.fit_ce_ordinal(scalar[tr], trl)(scalar)
    pe = M.fit_pearson_gauss(scalar[tr], trl)(scalar)
    out = {"const": variant_report(const, const @ np.arange(6), data, te, data.test_tasks, const)}
    for name, mat, j in (("raw", probs, j05), ("ce_map", ce, ce @ np.arange(6)), ("pearson_map", pe, pe @ np.arange(6))):
        out[name] = variant_report(mat, j, data, te, data.test_tasks, const)
    return out


def split_corr(j05: np.ndarray, data: Data) -> dict:
    """Spearman and Pearson of the raw judge score vs mean human rating on train / validation / test and pooled (task bootstrap)."""
    out = {}
    for key, idx in (("train", data.idx("train")), ("validation", data.idx("val")), ("test", data.idx("test")), ("all25", np.arange(data.n))):
        out[key] = {"spearman": corr_block(j05[idx], data.human05[idx], data.t_arr[idx], "spearman"),
                    "pearson": corr_block(j05[idx], data.human05[idx], data.t_arr[idx], "pearson"),
                    "n_tasks": len(set(data.t_arr[idx])), "n_items": len(idx)}
    for kind in ("spearman", "pearson"):
        out[f"delta_split_{kind}"] = split_delta([out[s][kind]["point"] for s in ("train", "validation", "test")])
    return out


def reconstruct_71a(res: dict, paths: list[Path], data: Data) -> dict:
    """Rebuild each 71A method's forecast matrix from the committed evaluator's own outputs so that per-task vectors are available."""
    by_judge, _ = E71.load_forecasts(paths)
    complete = {j: np.vstack([by_judge[j][i] for i in data.ids]) for j in sorted(by_judge) if all(i in by_judge[j] for i in data.ids)}
    cemap = {j: E71.ce_map_for(p, data.rl, data.tasks) for j, p in complete.items()}
    tr = data.idx("train")
    const = M.fit_const([data.rl[i] for i in tr])(np.zeros(data.n))
    te = data.idx("test")
    out = {}
    max_dev = 0.0
    for m in res["methods"]:
        name = m["method"]
        if name == "const":
            mat = const
        elif name == "ref_gpt41_cemap":
            mat = cemap["api_gpt_4_1"]
        elif "selected" in m and name.startswith("xjudge_"):
            j, kind = m["selected"].split(":")
            mat = complete[j] if kind == "native" else cemap[j]
        elif name == "ens_uniform_raw":
            mat = E71.mix_linear([complete[j] for j in m["judges"]], np.asarray(m["weights"]))
        elif name in ("ens_uniform_cemap", "ens_val_rps_simplex_cemap"):
            mat = E71.mix_linear([cemap[j] for j in m["judges"]], np.asarray(m["weights"]))
        elif name == "ens_logit_avg_cemap":
            mat = E71.mix_logit([cemap[j] for j in m["judges"]])
        else:
            raise KeyError(name)
        rep = variant_report(mat, mat @ np.arange(6), data, te, data.test_tasks, const)
        max_dev = max(max_dev, abs(rep["rps"] - m["test_rps"]), abs(rep["ce"] - m["test_ce"]), abs(rep["tvd"] - m["test_tvd"]))
        # the committed evaluator's own bootstrap CI (eval_71a seeds) is authoritative for vs CONST; keep it side by side
        rep["vs_const_rps_eval71a"] = m["vs_const_rps"]
        rep["selected"] = m.get("selected")
        out[name] = rep
    return {"methods": out, "max_dev_vs_eval71a_point_estimates": max_dev, "judges": list(complete)}


def run_snapshot(name: str, data: Data, ttj: Path) -> dict:
    a_entries, a_cover = load_panel_a(data)
    b_entries, b_cover = load_panel_b(data, ttj)
    rows_all = read_jsonl(P69B_FORECASTS)
    rows_cot = read_jsonl(P71_COT[0]) + read_jsonl(P71_COT[1])
    items = data.items
    res: dict = {"snapshot": name, "n_ratings": data.n_ratings, "n_items": data.n, "n_tasks": len(data.all_tasks),
                 "n_test_tasks": len(data.test_tasks), "coverage_panel_a": a_cover, "coverage_panel_b": b_cover}
    res["eval_69b"] = E69B.evaluate(rows_all, items)
    res["eval_69c"] = E69C.run(rows_all, items)
    res["eval_71b_loto"] = E69B.evaluate(rows_cot, items)
    res["eval_71b_sealed"] = E69C.run(rows_cot, items)
    p5 = [P69B_FORECASTS]
    p7 = [P69B_FORECASTS, P71_COT[0], P71_COT[1]]
    res["eval_71a_5"] = E71.run(p5, items)
    res["eval_71a_7"] = E71.run(p7, items)
    res["recon_71a_5"] = reconstruct_71a(res["eval_71a_5"], p5, data)
    res["recon_71a_7"] = reconstruct_71a(res["eval_71a_7"], p7, data)
    res["loto"] = {j: loto_eval(e, data) for j, e in {**a_entries, **b_entries}.items()}
    res["sealed"] = {j: sealed_eval(e, data) for j, e in {**a_entries, **b_entries}.items()}
    res["split_corr"] = {j: split_corr(e["judge05"], data) for j, e in {**a_entries, **b_entries}.items()}
    res["human_split_stats"] = {SPLIT_NAME[s]: {"n_items": int(len(data.idx(s))), "n_ratings": int(sum(len(data.rl[i]) for i in data.idx(s))),
                                                 "mean_rating": float(np.mean([r for i in data.idx(s) for r in data.rl[i]]))} for s in ("train", "val", "test")}
    return res


# ------------------------------------------------------------------ Gate G0
def compare_json(a, b, path: str = "") -> tuple[float, list[dict], int]:
    """Max absolute float difference, a list of non-float mismatches, and the number of float leaves compared."""
    max_diff, bad, n = 0.0, [], 0
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                bad.append({"path": f"{path}/{k}", "reason": "key missing"})
                continue
            d, bb, nn = compare_json(a[k], b[k], f"{path}/{k}")
            max_diff, n = max(max_diff, d), n + nn
            bad += bb
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            bad.append({"path": path, "reason": f"length {len(a)} vs {len(b)}"})
        for i, (x, y) in enumerate(zip(a, b)):
            d, bb, nn = compare_json(x, y, f"{path}[{i}]")
            max_diff, n = max(max_diff, d), n + nn
            bad += bb
    elif isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str) or a is None or b is None:
        if a != b:
            bad.append({"path": path, "reason": f"{a!r} vs {b!r}"})
    else:
        x, y = float(a), float(b)
        n += 1
        if math.isnan(x) and math.isnan(y):
            pass
        elif math.isnan(x) or math.isnan(y):
            bad.append({"path": path, "reason": "nan vs number"})
        else:
            max_diff = max(max_diff, abs(x - y))
    return max_diff, bad, n


def float_leaf_diffs(a, b, path: str = "") -> list[tuple[str, float, float]]:
    """All float leaves whose absolute difference exceeds 1e-12, as (path, computed, committed); used to attribute any G0 miss."""
    out: list[tuple[str, float, float]] = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) & set(b)):
            out += float_leaf_diffs(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        for i, (x, y) in enumerate(zip(a, b)):
            out += float_leaf_diffs(x, y, f"{path}[{i}]")
    elif not any(isinstance(v, (bool, str)) or v is None for v in (a, b)) and isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if not (math.isnan(a) or math.isnan(b)) and abs(float(a) - float(b)) > 1e-12:
            out.append((path, float(a), float(b)))
    return out


def ev_near_tie_diagnostic(rows: list[dict], items: list[dict], committed: dict) -> dict:
    """Why Spearman can differ at ~1e-4 between platforms: metrics._rank_array ties values by exact float equality, and the expected
    value np.dot(arange(6), q) can differ by 1 ULP (~4e-16) between BLAS builds, so two mathematically equal EVs may or may not tie.
    Reports, per 69B judge, the number of EV pairs closer than 1e-12 but not equal, and Spearman with such pairs merged (EV rounded to 12 dp)."""
    order = sorted(items, key=lambda it: it["item_id"])
    human = np.asarray([float(np.mean(it["ratings"])) for it in order])
    by: dict[str, dict] = {}
    for r in rows:
        if r.get("probs") is not None:
            by.setdefault(r["judge"], {})[r["item_id"]] = np.asarray(r["probs"], dtype=float)
    out = {}
    com = {j["judge"]: j for j in committed["judges"] if "spearman" in j}
    for judge, scored in sorted(by.items()):
        ev = np.asarray([float(np.dot(np.arange(6), scored[it["item_id"]])) for it in order])
        gaps = np.diff(np.sort(ev))
        out[judge] = {"ev_pairs_within_1e-12_but_not_equal": int(((gaps > 0) & (gaps < 1e-12)).sum()),
                      "max_such_gap": float(gaps[(gaps > 0) & (gaps < 1e-12)].max()) if ((gaps > 0) & (gaps < 1e-12)).any() else 0.0,
                      "spearman_exact_equality_ties": M.spearman_corr(ev, human),
                      "spearman_ev_rounded_12dp": M.spearman_corr(np.round(ev, 12), human),
                      "committed_spearman": com[judge]["spearman"] if judge in com else None}
    return out


def gate_g0(items250: list[dict], tag: str) -> dict:
    rows_all = read_jsonl(P69B_FORECASTS)
    rows_cot = read_jsonl(P71_COT[0]) + read_jsonl(P71_COT[1])
    p5 = [P69B_FORECASTS]
    p7 = [P69B_FORECASTS, P71_COT[0], P71_COT[1]]
    computed = {
        "eval_69b_all_measured": E69B.evaluate(rows_all, items250),
        "eval_69c_all_measured": E69C.run(rows_all, items250),
        "eval_71a": E71.run(p5, items250),
        "eval_71b_loto": E69B.evaluate(rows_cot, items250),
        "eval_71b_sealed": E69C.run(rows_cot, items250),
        "eval_71a_plus_71b_ensemble": E71.run(p7, items250),
    }
    out = {"tag": tag, "tolerance": 1e-12, "files": {}}
    for name, path in G0_TARGETS.items():
        committed = json.loads(path.read_text())
        mx, bad, n = compare_json(jsonable(computed[name]), committed)
        miss = float_leaf_diffs(jsonable(computed[name]), committed)
        non_sp = [m for m in miss if "spearman" not in m[0]]
        sp_only = [abs(m[1] - m[2]) for m in miss if "spearman" in m[0]]
        out["files"][name] = {"committed_file": str(path.relative_to(REPO)), "committed_sha256": sha256_file(path), "float_leaves": n,
                              "max_abs_float_diff": mx, "non_float_mismatches": bad[:20], "n_non_float_mismatches": len(bad),
                              "pass_1e-12": bool(mx <= 1e-12 and not bad), "primary_gate_file": name in G0_PRIMARY,
                              "n_float_leaves_over_1e-12": len(miss), "n_over_1e-12_that_are_spearman_leaves": len(miss) - len(non_sp),
                              "n_over_1e-12_not_spearman": len(non_sp),
                              "max_abs_diff_spearman_leaves": max(sp_only) if sp_only else 0.0,
                              "max_abs_diff_excluding_spearman_leaves": max([abs(m[1] - m[2]) for m in non_sp], default=0.0),
                              "leaves_over_1e-12": [{"path": m[0], "computed": m[1], "committed": m[2], "abs_diff": abs(m[1] - m[2])} for m in sorted(miss, key=lambda t: -abs(t[1] - t[2]))[:25]]}
    out["ev_near_tie_diagnostic_69b"] = ev_near_tie_diagnostic(rows_all, items250, json.loads(G0_TARGETS["eval_69b_all_measured"].read_text()))
    out["pass_primary_3_files"] = all(out["files"][n]["pass_1e-12"] for n in G0_PRIMARY)
    out["pass_all_6_files"] = all(v["pass_1e-12"] for v in out["files"].values())
    return out


def panel_b_parity_vs_exp70(res250: dict) -> dict:
    """Extra check (not a PREREG gate): Panel B point estimates on N250 versus Experiment 70 Study 4 (study4_native_main_bridge.csv)."""
    path = REPO / "experiments/70_proper_scoring_proxy_target_alignment_and_selection_start_26Nov2026/results/study4_native_main_bridge.csv"
    rename = {"H2_astra": "H2_astra", "H2_opus": "H2_opus", "H3_astra_native_probs": "H3_astra_native_probs",
              "edit_similarity": "edit_similarity_seqmatcher", "length_ratio_capped": "length_ratio_capped", "seeded_random_uniform": "seeded_random_uniform"}
    out, worst = {}, 0.0
    with path.open(newline="") as fh:
        for row in csv.DictReader(fh):
            mine = res250["loto"][rename[row["judge"]]]
            pairs = {"raw_rps": mine["raw"]["rps"], "raw_ce": mine["raw"]["ce"], "raw_tvd": mine["raw"]["tvd"], "raw_bias_05": mine["raw"]["bias_05"],
                     "raw_spearman": mine["raw"]["spearman"]["point"], "loto_ce_rps": mine["ce_map"]["rps"], "loto_ce_ce": mine["ce_map"]["ce"],
                     "loto_ce_tvd": mine["ce_map"]["tvd"], "loto_dRPS_vs_const": mine["ce_map"]["vs_const"]["rps"]["diff"]}
            d = {k: abs(float(row[k]) - v) for k, v in pairs.items()}
            out[row["judge"]] = {"max_abs_diff": max(d.values()), "per_field": d}
            worst = max(worst, max(d.values()))
    return {"max_abs_diff_all_fields": worst, "judges": out, "source": str(path.relative_to(REPO))}


def verify_pins(ttj: Path) -> dict:
    rows = []
    for label, rel, pin, where in PINS:
        path = (REPO if where == "repo" else ttj) / rel
        actual = sha256_file(path) if path.exists() else None
        rows.append({"file": label, "path": rel, "where": where, "pinned": pin, "actual_sha256": actual, "match": bool(actual and actual.startswith(pin))})
    git = {}
    for label, root in (("cert-judge", REPO), ("trustworthy-theorem-judges", ttj)):
        try:
            head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        except Exception as exc:  # noqa: BLE001
            head = f"unavailable: {exc}"
        git[label] = {"PREREG_pinned_commit": PIN_GIT[label], "checkout_HEAD": head}
    return {"all_match": all(r["match"] for r in rows), "files": rows, "git": git}


# ------------------------------------------------------------------ hypotheses and comparisons
def ci_rows(res: dict[str, dict]) -> list[dict]:
    """One row per method and family: dRPS-vs-CONST CI at N250/N251/N_live, widths and width ratios."""
    rows = []

    def add(family: str, method: str, n_tasks: int, blocks: dict[str, dict], in_c3: bool) -> None:
        w = {k: width(v) for k, v in blocks.items()}
        r250 = w["N_live"] / w["N250"] if w["N250"] > 0 else float("inf")
        r251 = w["N_live"] / w["N251"] if w["N251"] > 0 else float("inf")
        rows.append({"family": family, "method": method, "n_tasks": n_tasks,
                     **{f"diff_{k}": blocks[k]["diff"] for k in SNAPSHOTS}, **{f"lo_{k}": blocks[k]["lo"] for k in SNAPSHOTS},
                     **{f"hi_{k}": blocks[k]["hi"] for k in SNAPSHOTS}, **{f"width_{k}": w[k] for k in SNAPSHOTS},
                     "width_ratio_live_over_250": r250, "width_ratio_live_over_251": r251, "class_vs_250": width_class(r250), "class_vs_251": width_class(r251),
                     "in_C3_set": in_c3})

    judges = [j for j in PANEL_A_JUDGES + PANEL_B if j in res["N250"]["loto"]]
    for j in judges:
        for var in ("raw", "ce_map", "pearson_map"):
            blocks = {k: res[k]["loto"][j][var]["vs_const"]["rps"] for k in SNAPSHOTS}
            in_c3 = var == "ce_map" and (j in PANEL_A_JUDGES or j in PANEL_B_FRONTIER)
            add(f"loto25_{var}", j, 25, blocks, in_c3)
    for j in judges:
        for var in ("raw", "ce_map"):
            blocks = {k: res[k]["sealed"][j][var]["vs_const"]["rps"] for k in SNAPSHOTS}
            add(f"sealed10_single_{var}", j, 10, blocks, False)
    c3_methods = ("ref_gpt41_cemap", "xjudge_cemap_val_rps", "xjudge_cemap_val_ce", "xjudge_cemap_val_pearson", "ens_uniform_raw",
                  "ens_uniform_cemap", "ens_val_rps_simplex_cemap", "ens_logit_avg_cemap")
    for fam, key in (("sealed10_71a_5judge", "eval_71a_5"), ("sealed10_71a_7judge", "eval_71a_7")):
        for m in [x["method"] for x in res["N250"][key]["methods"]]:
            if m == "const":
                continue
            blocks = {k: eval71_block(res[k], key, m) for k in SNAPSHOTS}
            add(fam, m, 10, blocks, fam == "sealed10_71a_5judge" and m in c3_methods)
    return rows


def eval71_block(res_n: dict, key: str, method: str) -> dict:
    """The committed evaluator's own vs-CONST RPS block (eval_71a seeds), used for the headline H1/H2 numbers."""
    for m in res_n[key]["methods"]:
        if m["method"] == method:
            return m["vs_const_rps"]
    raise KeyError(method)


def hypotheses(res: dict[str, dict], rows: list[dict]) -> dict:
    live, r250 = res["N_live"], res["N250"]
    out: dict = {}
    # ---- C1
    c1_items = {}
    for m in ("ref_gpt41_cemap", "xjudge_cemap_val_rps"):
        blk = eval71_block(live, "eval_71a_5", m)
        c1_items[f"{m} (sealed test, 10 tasks, 71A 5-judge)"] = {"diff": blk["diff"], "lo": blk["lo"], "hi": blk["hi"], "beats_const": wins(blk)}
    for j in ("H3_astra_native_probs", "h4_codex_astra", "h4_agy_opus", "h4_agy_argon"):
        blk = live["loto"][j]["ce_map"]["vs_const"]["rps"]
        c1_items[f"{j} (LOTO ce_map, 25 tasks)"] = {"diff": blk["diff"], "lo": blk["lo"], "hi": blk["hi"], "beats_const": wins(blk)}
    c1 = all(v["beats_const"] for v in c1_items.values())
    c1_core = all(c1_items[k]["beats_const"] for k in c1_items if k.startswith(("ref_gpt41", "xjudge")))
    # ---- C2
    c2_rows = {}
    for panel_judge in PANEL_A_NATIVE5:
        arm = live["eval_69c"]["arms"][panel_judge]
        for lab, key in (("rps3_vs_pearson3", "rps3_minus_pearson3"), ("rps4_vs_pearson4", "rps4_minus_pearson4")):
            b = arm[key]
            c2_rows[f"{panel_judge}:{lab}"] = {"diff": b["diff"], "lo": b["lo"], "hi": b["hi"], "beats": wins(b), "reversal": reversal(b)}
    # xjudge proper-score selector versus Pearson selector (direct paired difference on the 10 test tasks)
    mrps = live["recon_71a_5"]["methods"]["xjudge_cemap_val_rps"]
    mpear = live["recon_71a_5"]["methods"]["xjudge_cemap_val_pearson"]
    d = np.asarray(mrps["per_task_rps"]) - np.asarray(mpear["per_task_rps"])
    mean, lo, hi = E69B.boot_mean(d, SEED + 3)
    blk = {"diff": mean, "lo": lo, "hi": hi}
    c2_rows["xjudge_cemap_val_rps_vs_xjudge_cemap_val_pearson"] = {**blk, "beats": wins(blk), "reversal": reversal(blk),
                                                                       "selected_rps": mrps["selected"], "selected_pearson": mpear["selected"]}
    n_reversals = sum(1 for v in c2_rows.values() if v["reversal"])
    c2 = n_reversals == 0
    # ---- C3
    c3_sets = {
        "all_C3_set": [r for r in rows if r["in_C3_set"]],
        "loto25_ce_map_only": [r for r in rows if r["in_C3_set"] and r["family"] == "loto25_ce_map"],
        "sealed10_71a5_only": [r for r in rows if r["in_C3_set"] and r["family"] == "sealed10_71a_5judge"],
    }
    c3_stats = {k: {"n": len(v), "median_width_ratio_live_over_250": float(np.median([r["width_ratio_live_over_250"] for r in v])),
                    "median_width_ratio_live_over_251": float(np.median([r["width_ratio_live_over_251"] for r in v]))} for k, v in c3_sets.items()}
    c3_med = c3_stats["all_C3_set"]["median_width_ratio_live_over_250"]
    c3 = c3_med <= 0.85
    if c1 and c2 and c3:
        verdict = "SUPPORTS"
    elif c1 and c2 and not c3:
        verdict = "PARTIALLY SUPPORTS (proper-score wins hold, but CIs remain bottlenecked by 10 test / 25 total tasks rather than rater depth)"
    elif not c1:
        verdict = "GOES AGAINST / REFUTES (C1 fails)"
    else:
        verdict = "NOT SUPPORTED (C1 holds, C2 fails: a Pearson-selection reversal exists)"
    out["supports_rule"] = {"C1": c1, "C1_core_ref_and_xjudge_only": c1_core, "C1_items": c1_items, "C2": c2, "C2_n_reversals": n_reversals, "C2_rows": c2_rows,
                            "C3": c3, "C3_stats": c3_stats, "verdict": verdict}

    # ---- H1
    h1_beats_const = {m: wins(eval71_block(live, "eval_71a_5", m)) for m in ("ref_gpt41_cemap", "xjudge_cemap_val_rps")}
    h1_sel = {j: wins(live["eval_69c"]["arms"][j]["rps3_minus_pearson3"]) for j in PANEL_A_NATIVE5}
    out["H1"] = {"holds": bool(all(h1_beats_const.values()) and all(h1_sel.values())), "beats_const": h1_beats_const, "rps3_beats_pearson3_by_judge": h1_sel,
                 "n_judges_rps3_beats_pearson3": int(sum(h1_sel.values())),
                 "values_N250": {m: eval71_block(r250, "eval_71a_5", m) for m in ("ref_gpt41_cemap", "xjudge_cemap_val_rps")},
                 "values_N_live": {m: eval71_block(live, "eval_71a_5", m) for m in ("ref_gpt41_cemap", "xjudge_cemap_val_rps")}}
    # ---- H2
    h2 = {}
    for m in ("ens_logit_avg_cemap", "ens_uniform_cemap"):
        b0, b1 = eval71_block(r250, "eval_71a_5", m), eval71_block(live, "eval_71a_5", m)
        crosses = b1["hi"] < 0
        closer = (b1["hi"] >= 0) and (b1["hi"] < b0["hi"])
        h2[m] = {"N250": b0, "N_live": b1, "crosses_hi_below_0": crosses, "hi_moves_closer_to_0": closer, "holds": bool(crosses or closer),
                 "N251": eval71_block(res["N251"], "eval_71a_5", m)}
    out["H2"] = {"holds": bool(all(v["holds"] for v in h2.values())), "methods": h2}
    # ---- H3
    ratios = [r["width_ratio_live_over_250"] for r in rows if r["in_C3_set"]]
    med = float(np.median(ratios))
    out["H3"] = {"holds": bool(0.86 <= med <= 1.05), "median_width_ratio_live_over_250": med, "n_cis": len(ratios),
                 "median_width_ratio_live_over_251": c3_stats["all_C3_set"]["median_width_ratio_live_over_251"],
                 "class_of_median": width_class(med), "by_subset": c3_stats,
                 "classes_all_C3_set": dict(Counter(r["class_vs_250"] for r in rows if r["in_C3_set"]))}
    # ---- H4 (three clauses)
    wide = []
    deltas = {}
    for j in PANEL_A_NATIVE5:
        for sp in ("train", "test"):
            wide.append(live["split_corr"][j][sp]["spearman"]["width"])
        deltas[j] = live["split_corr"][j]["delta_split_spearman"]
    med_w = float(np.median([w for w in wide if math.isfinite(w)]))
    n_big = int(sum(1 for v in deltas.values() if math.isfinite(v) and v >= 0.20))
    frontier = {}
    for j in ("H3_astra_native_probs", "h4_codex_astra", "h4_agy_opus", "h4_agy_argon"):
        e = live["loto"][j]["raw"]
        frontier[j] = {"spearman_25_tasks": e["spearman"]["point"], "rps": e["rps"], "ce": e["ce"], "tvd": e["tvd"],
                       "lower_rps_ce_tvd_than_every_69b_raw": all(e[k] < live["loto"][a]["raw"][k] for a in PANEL_A_NATIVE5 for k in ("rps", "ce", "tvd"))}
    clause3 = all(v["spearman_25_tasks"] >= 0.50 and v["lower_rps_ce_tvd_than_every_69b_raw"] for v in frontier.values())
    out["H4"] = {"holds": bool(med_w >= 0.35 and n_big >= 3 and clause3),
                 "clause_i_median_spearman_ci_width_on_10_task_splits_ge_0.35": {"value": med_w, "holds": bool(med_w >= 0.35)},
                 "clause_ii_delta_split_spearman_ge_0.20_on_most_69b_judges": {"n_judges": n_big, "of": len(deltas), "deltas": deltas, "holds": bool(n_big >= 3)},
                 "clause_iii_frontier_spearman_ge_0.50_and_lower_losses": {"by_judge": frontier, "holds": bool(clause3)}}
    # ---- H5
    h5 = {}
    for j in ("H3_astra_native_probs", "h4_codex_astra", "h4_agy_opus"):
        for var in ("raw", "ce_map"):
            row = {}
            for scope, store in (("loto25", live["loto"]), ("sealed_test10", live["sealed"])):
                e = store[j][var]
                a_raw = {a: store[a]["raw"] for a in PANEL_A_NATIVE5}
                row[scope] = {"rps": e["rps"], "ce": e["ce"], "tvd": e["tvd"], "vs_const_rps": e["vs_const"]["rps"],
                              "lower_than_all_5_69b_raw_on_rps_ce_tvd": all(e[k] < a_raw[a][k] for a in a_raw for k in ("rps", "ce", "tvd")),
                              "beats_const_rps": wins(e["vs_const"]["rps"])}
            h5[f"{j}:{var}"] = row
    all_lower = all(v[s]["lower_than_all_5_69b_raw_on_rps_ce_tvd"] for v in h5.values() for s in v)
    all_beat = all(v[s]["beats_const_rps"] for v in h5.values() for s in v)
    out["H5"] = {"holds": bool(all_lower and all_beat), "all_lower_than_69b_raw": all_lower, "all_beat_const_hi_below_0": all_beat, "detail": h5,
                 "ce_map_only_beat_const": bool(all(h5[k][s]["beats_const_rps"] for k in h5 if k.endswith(":ce_map") for s in h5[k]))}
    # ---- secondary: split-profile rule per 69B judge, and skill change rule
    prof = {}
    for j in PANEL_A_NATIVE5 + PANEL_A_JUDGES[5:] + PANEL_B_FRONTIER:
        e0, e1 = r250["split_corr"][j], live["split_corr"][j]
        prof[j] = {}
        for kind in ("spearman", "pearson"):
            d0, d1 = e0[f"delta_split_{kind}"], e1[f"delta_split_{kind}"]
            wt0, wt1 = e0["test"][kind]["width"], e1["test"][kind]["width"]
            prof[j][kind] = {"delta_N250": d0, "delta_N_live": d1, "delta_N251": res["N251"]["split_corr"][j][f"delta_split_{kind}"],
                             "test_width_N250": wt0, "test_width_N_live": wt1, "test_width_ratio": (wt1 / wt0) if wt0 and math.isfinite(wt0) else float("nan"),
                             "rho_test_N_live": e1["test"][kind]["point"],
                             "profile_improves": split_profile_improves(d0, d1, wt0, wt1, e1["test"][kind]["point"])}
    out["split_profile_rule"] = prof
    skill = {}
    for j in PANEL_A_JUDGES + PANEL_B:
        if j not in live["loto"]:
            continue
        a = np.asarray(live["loto"][j]["ce_map"]["per_task_rps"]) - np.asarray(live["loto"][j]["ce_map"]["per_task_const_rps"])
        b = np.asarray(r250["loto"][j]["ce_map"]["per_task_rps"]) - np.asarray(r250["loto"][j]["ce_map"]["per_task_const_rps"])
        m, lo, hi = E69B.boot_mean(a - b, SEED)
        skill[j] = {"mean": m, "lo": lo, "hi": hi, "skill_improves": bool(m < 0 and hi < 0)}
    out["skill_change_loto_ce_map_live_minus_250"] = skill
    return out


# ------------------------------------------------------------------ tables
def f4(x) -> str:
    return "n/a" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.4f}"


def f3(x) -> str:
    return "n/a" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.3f}"


def f2s(x) -> str:
    return "n/a" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:+.3f}"


def ci_txt(b: dict, fmt=f4) -> str:
    return f"{fmt(b['diff'])} [{fmt(b['lo'])}, {fmt(b['hi'])}]"


def corr_txt(b: dict) -> str:
    return f"{f3(b['point'])} [{f3(b['lo'])}, {f3(b['hi'])}] ({b['finite_draws']}/{b['draws']})"


def build_tables(res: dict[str, dict], rows: list[dict], hyp: dict) -> str:
    live = res["N_live"]
    L = []
    byfam = {}
    for r in rows:
        byfam.setdefault((r["family"], r["method"]), r)

    def width_cells(fam: str, method: str) -> str:
        r = byfam[(fam, method)]
        return f"{f4(r['width_N250'])} | {f4(r['width_N251'])} | {f4(r['width_N_live'])} | {f3(r['width_ratio_live_over_250'])} | {f3(r['width_ratio_live_over_251'])}"

    hdr_wide = ("| Method | RPS | CE | TVD | MAE | bias (judge - human) | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | "
                "CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |")
    sep_wide = "|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|"

    def loto_table(title: str, judges: list[str], var: str) -> None:
        L.append(f"### {title}")
        L.append("")
        L.append(hdr_wide)
        L.append(sep_wide)
        first = True
        for j in judges:
            if first:
                c = live["loto"][j]["const"]
                L.append(f"| CONST (LOTO, 24-task fit) | {f4(c['rps'])} | {f3(c['ce'])} | {f3(c['tvd'])} | {f3(c['mae_05'])} | {f2s(c['bias_05'])} | reference | - | - | - | - | - | - | - | - |")
                first = False
            e = live["loto"][j][var]
            L.append(f"| `{j}` {var} | {f4(e['rps'])} | {f3(e['ce'])} | {f3(e['tvd'])} | {f3(e['mae_05'])} | {f2s(e['bias_05'])} | {ci_txt(e['vs_const']['rps'])} | "
                     f"{'yes' if e['beats_const_rps'] else 'no'} | {corr_txt(e['spearman'])} | {corr_txt(e['pearson'])} | {width_cells('loto25_' + var, j)} |")
        L.append("")

    L.append("## Table 1. Panel A, 25-task LOTO, 100/100 files, 25/25 tasks (N=316 live ratings)")
    L.append("")
    L.append("RPS, CE (nats), TVD lower is better. CONST is refit on the other 24 tasks per fold. 2000 bootstrap draws over the 25 tasks, seed 69.")
    L.append("")
    loto_table("1a. raw forecasts", list(PANEL_A_JUDGES), "raw")
    loto_table("1b. ce_map (cumulative-logit map fit on the other 24 tasks)", list(PANEL_A_JUDGES), "ce_map")
    loto_table("1c. pearson_map (OLS line plus discretized Gaussian, fit on the other 24 tasks)", list(PANEL_A_JUDGES), "pearson_map")

    L.append("## Table 2. Panel A, sealed 10/5/10 split, 10 test tasks, forecasts mapped on the 10 train tasks only (N=316 live ratings)")
    L.append("")
    L.append("| Method | RPS | CE | TVD | MAE | bias | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |")
    L.append("|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|")
    c = live["sealed"][PANEL_A_JUDGES[0]]["const"]
    L.append(f"| CONST (train ratings only) | {f4(c['rps'])} | {f3(c['ce'])} | {f3(c['tvd'])} | {f3(c['mae_05'])} | {f2s(c['bias_05'])} | reference | - | - | - | - | - | - | - | - |")
    for j in PANEL_A_JUDGES:
        for var in ("raw", "ce_map"):
            e = live["sealed"][j][var]
            L.append(f"| `{j}` {var} | {f4(e['rps'])} | {f3(e['ce'])} | {f3(e['tvd'])} | {f3(e['mae_05'])} | {f2s(e['bias_05'])} | {ci_txt(e['vs_const']['rps'])} | "
                     f"{'yes' if e['beats_const_rps'] else 'no'} | {corr_txt(e['spearman'])} | {corr_txt(e['pearson'])} | {width_cells('sealed10_single_' + var, j)} |")
    L.append("")

    L.append("## Table 3. 69C Formulations 3 and 4 on the sealed split, 10 test tasks (RPS difference, selection by proper score versus Pearson)")
    L.append("")
    L.append("Each cell is mean [95% CI] of the paired task-level RPS difference on the 10 test tasks (negative favors the first arm). Wins use the PREREG rule (mean < 0 and CI hi < 0).")
    L.append("")
    L.append("| Judge | rps_3 picks | rps_4 picks | pearson_3 picks | pearson_4 picks | rps_3 - rps_4 | rps_3 - pearson_3 | win | rps_4 - pearson_4 | win |")
    L.append("|---|---|---|---|---|---|---|:---:|---|:---:|")
    for j in PANEL_A_NATIVE5:
        a = live["eval_69c"]["arms"][j]
        L.append(f"| `{j}` | {a['chosen']['rps_3']} | {a['chosen']['rps_4']} | {a['chosen']['pearson_3']} | {a['chosen']['pearson_4']} | {ci_txt(a['rps3_minus_rps4'])} | "
                 f"{ci_txt(a['rps3_minus_pearson3'])} | {'yes' if a['rps3_minus_pearson3']['wins'] else 'no'} | {ci_txt(a['rps4_minus_pearson4'])} | {'yes' if a['rps4_minus_pearson4']['wins'] else 'no'} |")
    L.append("")
    L.append("Same table for the two reasoning-first judges (71B scorer; evaluated by the committed 69C code):")
    L.append("")
    L.append("| Judge | rps_3 picks | rps_4 picks | pearson_3 picks | pearson_4 picks | rps_3 - rps_4 | rps_3 - pearson_3 | win | rps_4 - pearson_4 | win |")
    L.append("|---|---|---|---|---|---|---|:---:|---|:---:|")
    for j in PANEL_A_JUDGES[5:]:
        a = live["eval_71b_sealed"]["arms"][j]
        L.append(f"| `{j}` | {a['chosen']['rps_3']} | {a['chosen']['rps_4']} | {a['chosen']['pearson_3']} | {a['chosen']['pearson_4']} | {ci_txt(a['rps3_minus_rps4'])} | "
                 f"{ci_txt(a['rps3_minus_pearson3'])} | {'yes' if a['rps3_minus_pearson3']['wins'] else 'no'} | {ci_txt(a['rps4_minus_pearson4'])} | {'yes' if a['rps4_minus_pearson4']['wins'] else 'no'} |")
    L.append("")

    for fam, key, ekey, title in (("sealed10_71a_5judge", "recon_71a_5", "eval_71a_5", "Table 4. 71A cross-judge selectors and ensembles, 5 measured judges (sealed 10 test tasks)"),
                                  ("sealed10_71a_7judge", "recon_71a_7", "eval_71a_7", "Table 5. 71A+71B cross-judge selectors and ensembles, 7 measured judges (sealed 10 test tasks)")):
        L.append(f"## {title}")
        L.append("")
        L.append("The dRPS CI is the committed evaluator's own paired task bootstrap (eval_71a.py, B=2000, per-method seed). MAE, bias and correlations come from the reconstructed forecast matrix.")
        L.append("")
        L.append("| Method | selected / pool | RPS | CE | TVD | MAE | bias | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |")
        L.append("|---|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|")
        records = {x["method"]: x for x in live[ekey]["methods"]}
        for name, m in live[key]["methods"].items():
            rec = records[name]
            if name == "const":
                L.append(f"| `const` | train ratings only | {f4(rec['test_rps'])} | {f3(rec['test_ce'])} | {f3(rec['test_tvd'])} | {f3(m['mae_05'])} | {f2s(m['bias_05'])} | reference | - | - | - | - | - | - | - | - |")
                continue
            if name == "ens_logit_avg_cemap":
                sel = "log-opinion pool of ce_map forecasts"
            elif name.startswith("ens_"):
                sel = "weights " + ", ".join(f"{w:.2f}" for w in rec["weights"])
            else:
                sel = rec["selected"]
            blk = rec["vs_const_rps"]
            L.append(f"| `{name}` | {sel} | {f4(rec['test_rps'])} | {f3(rec['test_ce'])} | {f3(rec['test_tvd'])} | {f3(m['mae_05'])} | {f2s(m['bias_05'])} | {ci_txt(blk)} | "
                     f"{'yes' if wins(blk) else 'no'} | {corr_txt(m['spearman'])} | {corr_txt(m['pearson'])} | {width_cells(fam, name)} |")
        L.append("")

    L.append("## Table 6. Panel B, bridged frontier forecasts and judge-free baselines, 25-task LOTO, 100/100 files, 25/25 tasks (N=316 live ratings)")
    L.append("")
    loto_table("6a. raw", list(PANEL_B), "raw")
    loto_table("6b. ce_map", list(PANEL_B), "ce_map")

    L.append("## Table 7. Panel B, sealed 10/5/10 split, 10 test tasks (N=316 live ratings)")
    L.append("")
    L.append("| Method | RPS | CE | TVD | MAE | bias | dRPS vs CONST [95% CI] | beats CONST | Spearman [95% CI] (finite/draws) | Pearson [95% CI] (finite/draws) | CI width N=250 | N=251 | N=316 | width_ratio live/250 | live/251 |")
    L.append("|---|---:|---:|---:|---:|---:|---|:---:|---|---|---:|---:|---:|---:|---:|")
    for j in PANEL_B:
        for var in ("raw", "ce_map"):
            e = live["sealed"][j][var]
            L.append(f"| `{j}` {var} | {f4(e['rps'])} | {f3(e['ce'])} | {f3(e['tvd'])} | {f3(e['mae_05'])} | {f2s(e['bias_05'])} | {ci_txt(e['vs_const']['rps'])} | "
                     f"{'yes' if e['beats_const_rps'] else 'no'} | {corr_txt(e['spearman'])} | {corr_txt(e['pearson'])} | {width_cells('sealed10_single_' + var, j)} |")
    L.append("")

    L.append("## Table 8. Same methods, RPS / CE / TVD at the three rating snapshots (LOTO ce_map, 25 tasks)")
    L.append("")
    L.append("| Method | RPS N=250 | RPS N=251 | RPS N=316 | CE N=250 | CE N=251 | CE N=316 | TVD N=250 | TVD N=251 | TVD N=316 | CONST RPS N=250 | CONST RPS N=316 | dRPS vs CONST N=250 [CI] | N=316 [CI] |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|")
    for j in list(PANEL_A_JUDGES) + list(PANEL_B):
        e = {k: res[k]["loto"][j]["ce_map"] for k in SNAPSHOTS}
        L.append(f"| `{j}` ce_map | {f4(e['N250']['rps'])} | {f4(e['N251']['rps'])} | {f4(e['N_live']['rps'])} | {f3(e['N250']['ce'])} | {f3(e['N251']['ce'])} | {f3(e['N_live']['ce'])} | "
                 f"{f3(e['N250']['tvd'])} | {f3(e['N251']['tvd'])} | {f3(e['N_live']['tvd'])} | {f4(e['N250']['const_rps'])} | {f4(e['N_live']['const_rps'])} | "
                 f"{ci_txt(e['N250']['vs_const']['rps'])} | {ci_txt(e['N_live']['vs_const']['rps'])} |")
    L.append("")

    L.append("## Table 9. CI width of the dRPS-vs-CONST interval, N=250 versus N=251 versus N=316 live (PREREG rule: ratio <= 0.85 is materially tighter)")
    L.append("")
    L.append("| Family | Method | tasks | width N=250 | width N=251 | width N=316 | ratio live/250 | class | ratio live/251 | class | in C3 set |")
    L.append("|---|---|---:|---:|---:|---:|---:|---|---:|---|:---:|")
    for r in rows:
        if r["family"] in ("loto25_raw", "loto25_pearson_map", "sealed10_single_raw"):
            continue
        L.append(f"| {r['family']} | `{r['method']}` | {r['n_tasks']} | {f4(r['width_N250'])} | {f4(r['width_N251'])} | {f4(r['width_N_live'])} | {f3(r['width_ratio_live_over_250'])} | "
                 f"{r['class_vs_250']} | {f3(r['width_ratio_live_over_251'])} | {r['class_vs_251']} | {'yes' if r['in_C3_set'] else 'no'} |")
    L.append("")
    s = hyp["supports_rule"]["C3_stats"]
    L.append("Median width ratios (live/250 and live/251): " + "; ".join(f"{k}: n={v['n']}, {f3(v['median_width_ratio_live_over_250'])}, {f3(v['median_width_ratio_live_over_251'])}" for k, v in s.items()))
    L.append("")

    L.append("## Table 10. train / validation / test split correlations (the 0.6 / 0.8 / 0.8 check); raw judge score versus mean human rating, task bootstrap CIs")
    L.append("")
    L.append("Each cell is rho [95% CI] (finite draws of 2000). Delta = max - min of the three split rho. Tasks: train 10, validation 5, test 10; pooled 25.")
    L.append("")
    for kind, KIND in (("spearman", "Spearman"), ("pearson", "Pearson")):
        L.append(f"### {KIND}")
        L.append("")
        L.append("| Judge | N | train (10 tasks) | validation (5 tasks) | test (10 tasks) | Delta split | pooled 25 tasks | test CI width | test width_ratio live/250 |")
        L.append("|---|---|---|---|---|---:|---|---:|---:|")
        for j in list(PANEL_A_JUDGES) + list(PANEL_B_FRONTIER):
            w250 = res["N250"]["split_corr"][j]["test"][kind]["width"]
            for k in SNAPSHOTS:
                e = res[k]["split_corr"][j]
                lab = {"N250": "250", "N251": "251", "N_live": "316"}[k]
                ratio = f3(e["test"][kind]["width"] / w250) if k == "N_live" and w250 and math.isfinite(w250) else "-"
                L.append(f"| `{j}` | {lab} | {corr_txt(e['train'][kind])} | {corr_txt(e['validation'][kind])} | {corr_txt(e['test'][kind])} | {f3(e['delta_split_' + kind])} | "
                         f"{corr_txt(e['all25'][kind])} | {f3(e['test'][kind]['width'])} | {ratio} |")
        L.append("")
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ figure
def make_figure(res: dict[str, dict], rows: list[dict], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"N250": "#7f7f7f", "N251": "#1f77b4", "N_live": "#d95f02"}
    labels = {"N250": "N=250 (11-26-2026)", "N251": "N=251 (11-29-2026)", "N_live": "N=316 (12-01-2026)"}
    fig, axes = plt.subplots(2, 2, figsize=(15, 11))

    def forest(ax, entries, title):
        ys = np.arange(len(entries))
        for k, off in zip(SNAPSHOTS, (-0.25, 0.0, 0.25)):
            m = [e[k]["diff"] for _, e in entries]
            lo = [e[k]["lo"] for _, e in entries]
            hi = [e[k]["hi"] for _, e in entries]
            ax.errorbar(m, ys + off, xerr=[np.array(m) - np.array(lo), np.array(hi) - np.array(m)], fmt="o", ms=4, lw=1.4, color=colors[k], label=labels[k], capsize=2)
        ax.axvline(0.0, color="black", lw=1)
        ax.set_yticks(ys)
        ax.set_yticklabels([n for n, _ in entries], fontsize=8)
        ax.invert_yaxis()
        ax.set_xlabel("dRPS vs CONST (negative = better than the constant forecast)")
        ax.set_title(title, fontsize=10)
        ax.grid(True)

    sealed = [(m, {k: eval71_block(res[k], "eval_71a_5", m) for k in SNAPSHOTS})
              for m in [x["method"] for x in res["N250"]["eval_71a_5"]["methods"]] if m != "const"]
    forest(axes[0, 0], sealed, "71A (5 judges), sealed test, 10 tasks: dRPS vs CONST, 95% task-bootstrap CI")
    axes[0, 0].legend(fontsize=8, loc="lower right")
    loto = [(j, {k: res[k]["loto"][j]["ce_map"]["vs_const"]["rps"] for k in SNAPSHOTS}) for j in list(PANEL_A_JUDGES) + list(PANEL_B_FRONTIER)]
    forest(axes[0, 1], loto, "LOTO ce_map, 25 tasks: dRPS vs CONST, 95% CI")

    ax = axes[1, 0]
    c3 = [r for r in rows if r["in_C3_set"]]
    ratios = [r["width_ratio_live_over_250"] for r in c3]
    ratios251 = [r["width_ratio_live_over_251"] for r in c3]
    order = np.argsort(ratios)
    xs = np.arange(len(c3))
    ax.bar(xs - 0.2, np.array(ratios)[order], width=0.4, color=colors["N_live"], label="live / N=250")
    ax.bar(xs + 0.2, np.array(ratios251)[order], width=0.4, color=colors["N251"], label="live / N=251")
    ax.axhline(0.85, color="black", ls="--", lw=1, label="0.85 (materially tighter)")
    ax.axhline(1.0, color="gray", lw=1)
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{c3[i]['method']}" for i in order], rotation=90, fontsize=6)
    ax.set_ylabel("CI width ratio")
    ax.set_title("CI width ratio of dRPS-vs-CONST, C3 set (ce_map and ensembles)", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(True)

    ax = axes[1, 1]
    judges = list(PANEL_A_NATIVE5) + ["H3_astra_native_probs", "h4_codex_astra", "h4_agy_opus", "h4_agy_argon"]
    xs = np.arange(len(judges))
    for k, off in zip(SNAPSHOTS, (-0.27, 0.0, 0.27)):
        dl = [res[k]["split_corr"][j]["delta_split_spearman"] for j in judges]
        ax.bar(xs + off, dl, width=0.27, color=colors[k], label=labels[k])
    ax.axhline(0.20, color="black", ls="--", lw=1, label="0.20 (H4 threshold)")
    ax.set_xticks(xs)
    ax.set_xticklabels(judges, rotation=60, ha="right", fontsize=8)
    ax.set_ylabel("Delta split Spearman (max - min over train, validation, test)")
    ax.set_title("Split-to-split Spearman spread (the 0.6 / 0.8 / 0.8 check)", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(True)
    fig.suptitle("Experiment 72: frozen forecasts re-scored on N=250, 251 and 316 VeriBench ratings (scoring is CPU code, no model call)", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(path, dpi=140)
    plt.close(fig)


# ------------------------------------------------------------------ analysis stage
def _snapshot_worker(name: str, items: list[dict], ttj: str) -> dict:
    return run_snapshot(name, Data(items, name), Path(ttj))


def stage_g0(args) -> None:
    """Gate G0 only (rewrites results/gate_g0_report.json with per-leaf attribution; no other output changes)."""
    items = items_from_hist(RESULTS / "ratings_item_hist_N250.csv")
    g0 = gate_g0(items, "histogram-derived N250 items (ratings in ascending order within each item)")
    if not args.skip_g0_raw:
        g0["raw_committed_ratings_path"] = gate_g0(C.items_from_ratings(), "committed N250 rating CSVs read through common.items_from_ratings()")
    write_json(RESULTS / "gate_g0_report.json", g0)
    print("G0 primary pass:", g0["pass_primary_3_files"], {k: v["max_abs_float_diff"] for k, v in g0["files"].items()})


def stage_analysis(args, ttj: Path) -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    hist = {k: RESULTS / f"ratings_item_hist_{k}.csv" for k in SNAPSHOTS}
    items = {k: items_from_hist(p) for k, p in hist.items()}
    env = {"python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform()}
    import scipy
    import matplotlib
    import Levenshtein
    env.update({"scipy": scipy.__version__, "matplotlib": matplotlib.__version__, "Levenshtein": Levenshtein.__version__})
    pins = verify_pins(ttj)
    write_json(RESULTS / "sha256_pin_verification.json", {"environment": env, **pins})
    print("pins match:", pins["all_match"])

    # Gate G0 (reproduce the committed N250 numbers) is its own stage so that it can run beside the snapshot scoring: `--stage g0`.
    if not args.skip_g0:
        stage_g0(args)

    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    res = {}
    with ProcessPoolExecutor(max_workers=len(SNAPSHOTS), mp_context=mp.get_context("fork")) as pool:
        futs = {k: pool.submit(_snapshot_worker, k, items[k], str(ttj)) for k in SNAPSHOTS}
        for k in SNAPSHOTS:
            res[k] = futs[k].result()
            print("scored", k, "ratings", res[k]["n_ratings"], flush=True)
    # consistency checks
    extra = {"panel_b_vs_exp70_N250": panel_b_parity_vs_exp70(res["N250"]),
             "recon_71a_max_dev": {k: {"5": res[k]["recon_71a_5"]["max_dev_vs_eval71a_point_estimates"], "7": res[k]["recon_71a_7"]["max_dev_vs_eval71a_point_estimates"]} for k in SNAPSHOTS}}
    dev = 0.0
    for k in SNAPSHOTS:
        for j in PANEL_A_JUDGES[:5]:
            ctx = {m["method"]: m for m in res[k]["eval_71a_5"]["single_judge_context"]}
            for label, var in (("native", "raw"), ("ce_map", "ce_map"), ("pearson_map", "pearson_map")):
                m = ctx[f"single_{j}_{label}"]
                s = res[k]["sealed"][j][var]
                dev = max(dev, abs(m["test_rps"] - s["rps"]), abs(m["test_ce"] - s["ce"]), abs(m["test_tvd"] - s["tvd"]))
    extra["sealed_single_vs_71a_context_max_dev"] = dev
    write_json(RESULTS / "consistency_checks.json", extra)

    rows = ci_rows(res)
    hyp = hypotheses(res, rows)
    write_json(RESULTS / "hypotheses_H1_H5.json", hyp)
    keys = list(rows[0].keys())
    with (RESULTS / "ci_width_comparison.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows([jsonable(r) for r in rows])
    for k in SNAPSHOTS:
        slim = {kk: vv for kk, vv in res[k].items() if kk != "_entries"}
        write_json(RESULTS / f"eval_exp72_{k}.json", slim)
    # panel coverage and unmeasured log
    write_json(RESULTS / "coverage_and_unmeasured_log.json", {"panel_a": res["N_live"]["coverage_panel_a"], "panel_b": res["N_live"]["coverage_panel_b"], "unmeasured_or_not_recomputable": UNMEASURED,
                                                                "n_items": 100, "n_tasks": 25})
    tables = build_tables(res, rows, hyp)
    (RESULTS / "tables.md").write_text(tables)
    make_figure(res, rows, RESULTS / "comparison_exp72_N250_N251_N316.png")
    print("verdict:", hyp["supports_rule"]["verdict"])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=("ratings", "analysis", "g0", "all"), default="all")
    ap.add_argument("--snapshot", help="frozen N_live snapshot CSV (columns rater,item_id,task_folder,candidate_file,score)")
    ap.add_argument("--snapshot-manifest", help="manifest JSON beside the snapshot (fetched_utc, per-sheet status)")
    ap.add_argument("--live-fetch", action="store_true", help="fetch the 33 native_main public sheets read-only, in memory, instead of using --snapshot")
    ap.add_argument("--ttj-root", default=str(TTJ_DEFAULT))
    ap.add_argument("--skip-g0", action="store_true", help="analysis stage: do not run G0 inline (run `--stage g0` separately)")
    ap.add_argument("--skip-g0-raw", action="store_true", help="skip the second G0 pass that reads the committed raw rating CSVs")
    args = ap.parse_args()
    ttj = Path(args.ttj_root).resolve()
    if args.stage in ("ratings", "all"):
        if not args.live_fetch and not args.snapshot:
            ap.error("--snapshot (or --live-fetch) is required for the ratings stage")
        stage_ratings(args, ttj)
    if args.stage in ("analysis", "all"):
        stage_analysis(args, ttj)
    if args.stage == "g0":
        stage_g0(args)


if __name__ == "__main__":
    main()
