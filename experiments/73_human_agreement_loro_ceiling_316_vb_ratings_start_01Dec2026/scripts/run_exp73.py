#!/usr/bin/env python3
"""Experiment 73: human-human agreement, LORO ceiling and item-noise decomposition on N=250 / N=251 / live N=316.

Harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5. Every statistic below is deterministic CPU code
(numpy/scipy); no model call produced any score. Cost $0.

Reuses, unchanged and SHA-256 pinned (PREREG.md section 3):
  experiments/69_proxy_target_proper_score/69b/scripts/common.py  (item join: load_rating_rows, items_from_ratings, SPLIT)
  experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts/metrics.py
Privacy: only rater ids (T05, T08, ...) and aggregates are written. No rater names and no per-rater item-level rows.
The only item-level outputs are de-identified per-item histograms of scores 0..5 (no rater id column).

Usage (snapshot mode, the mode used for the reported run):
  python scripts/run_exp73.py --live-csv <snapshot.csv> --live-manifest <snapshot_manifest.json>
Histogram-only mode (reproduces every non-pairwise number from the committed histograms, no snapshot needed):
  python scripts/run_exp73.py --histogram-only
Optional live-fetch (read-only public Google Sheets CSV export; writes the fetched rows OUTSIDE the repo):
  python scripts/run_exp73.py --fetch-live /abs/path/outside/repo/ratings_live.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import subprocess
import sys
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
EXP_DIR = SCRIPT_DIR.parent
CJ_ROOT = EXP_DIR.parents[1]
TTJ_ROOT = CJ_ROOT.parent / "trustworthy-theorem-judges"
TTJ_RATINGS_N251 = TTJ_ROOT / "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/ratings"
E69 = CJ_ROOT / "experiments/69_proxy_target_proper_score"
E68 = CJ_ROOT / "experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026"
E70 = CJ_ROOT / "experiments/70_proper_scoring_proxy_target_alignment_and_selection_start_26Nov2026"
RATINGS_N250 = E69 / "data/cert-judge-data/ttj-exp09-live-sync-2026-11-26/ratings"

sys.path.insert(0, str(E69 / "69b/scripts"))
sys.path.insert(0, str(E68 / "scripts"))
import common as C  # noqa: E402
import metrics as M  # noqa: E402

PINS = {
    "common.py": (E69 / "69b/scripts/common.py", "92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b"),
    "metrics.py": (E68 / "scripts/metrics.py", "e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7"),
    "N251_RAW_MANIFEST.json": (TTJ_RATINGS_N251 / "RAW_MANIFEST.json", "26884c226e5edf73842fdf61271ff7f80136c65b99fc4366749fa82c0eb7b7b0"),
}
PIN_CJ_HEAD = "c44586a8706c19c4ab8a8f80bc362df3ee5a51ec"
PIN_TTJ_HEAD = "0eacee05f3e0a707bb707d4dc01fe9617881b936"

SEED = 69
DRAWS = 2000
ALPHA = 0.5
MIN_SHARED = 8
SPLIT_NAME = {"train": "train", "val": "validation", "test": "test"}
SPLITS = ["train", "validation", "test"]
SNAPS = ["N250", "N251", "N_live"]
RANGE_RESTRICT_SHARE5 = 0.70  # fixed before any live score was inspected: a pair is "range-restricted at 5" if either rater's share of 5 on the shared items is >= this
H1_RPS, H1_WITHIN1, H1_QWK = 0.12, 0.85, 0.55
LIVE_UNVERIFIED = "T30 logged as HTTP 401, unverified (no scores readable)"


# ----------------------------------------------------------------------------- small helpers
def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean(obj):
    """JSON-safe copy: NaN/inf -> None, numpy -> python."""
    if isinstance(obj, dict):
        return {str(k): clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return clean(obj.tolist())
    if isinstance(obj, (np.floating, float)):
        f = float(obj)
        return f if math.isfinite(f) else None
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    return obj


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(clean(obj), indent=1, sort_keys=False) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys: list[str] = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in keys})


def git_head(repo: Path) -> str | None:
    try:
        return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def git_is_ancestor(repo: Path, anc: str) -> bool | None:
    try:
        return subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", anc, "HEAD"], capture_output=True).returncode == 0
    except Exception:
        return None


def width_class(ratio: float) -> str:
    """PREREG section 4 rule for CI width_ratio = width(N_live) / width(base)."""
    if not math.isfinite(ratio):
        return "undefined"
    if ratio <= 0.85:
        return "materially tighter"
    if ratio < 0.95:
        return "modestly tighter"
    if ratio <= 1.05:
        return "unchanged"
    return "wider"


def shift_class(point: float, lo: float, hi: float) -> str:
    """PREREG section 4 rule: significant decrease iff hi < 0 (mean < 0), increase iff lo > 0 (mean > 0)."""
    if point < 0 and hi < 0:
        return "decrease"
    if point > 0 and lo > 0:
        return "increase"
    return "no significant shift"


# ----------------------------------------------------------------------------- datasets
class Dataset:
    """100 items; per item parallel lists of ratings (sorted by rater id), raters (or None) and attestations (or None)."""

    def __init__(self, name, item_ids, tasks, splits, rlists, raters=None, atts=None):
        self.name = name
        self.item_ids = list(item_ids)
        self.tasks = list(tasks)
        self.splits = list(splits)  # train / validation / test
        self.rlists = [list(map(int, r)) for r in rlists]
        self.raters = raters
        self.atts = atts
        self._cache: dict = {}

    @property
    def n(self) -> int:
        return len(self.item_ids)

    def n_ratings(self) -> int:
        return sum(len(r) for r in self.rlists)

    def drop_blank(self) -> "Dataset":
        if self.atts is None:
            raise ValueError("attestations unavailable")
        keep = []
        for i in range(self.n):
            ks = [j for j, a in enumerate(self.atts[i]) if a != ""]
            if ks:
                keep.append((i, ks))
        return Dataset(
            self.name + "_drop_blank",
            [self.item_ids[i] for i, _ in keep],
            [self.tasks[i] for i, _ in keep],
            [self.splits[i] for i, _ in keep],
            [[self.rlists[i][j] for j in ks] for i, ks in keep],
            [[self.raters[i][j] for j in ks] for i, ks in keep] if self.raters else None,
            [[self.atts[i][j] for j in ks] for i, ks in keep],
        )

    def index_of(self) -> dict:
        return {iid: k for k, iid in enumerate(self.item_ids)}


def _att_of(row: dict) -> str:
    for k, v in row.items():
        if k.startswith("ai_assisted"):
            return (v or "").strip().lower()
    return ""


def dataset_from_rows(name: str, rows: list[dict]) -> Dataset:
    """rows: dicts with rater_id, item_id, candidate_file, final_score_0_5 and optional att. Item join via common.items_from_ratings."""
    for r in rows:
        s = float(r["final_score_0_5"])
        if abs(s - round(s)) > 1e-9 or not 0 <= round(s) <= 5:
            raise ValueError(f"invalid score {r['final_score_0_5']!r}")
    items = C.items_from_ratings(rows)
    by_item: dict[str, dict[str, tuple[int, str]]] = defaultdict(dict)
    for r in rows:
        rid = r["rater_id"]
        if rid in by_item[r["item_id"]]:
            raise ValueError(f"duplicate rating for rater/item in {name}")
        by_item[r["item_id"]][rid] = (int(round(float(r["final_score_0_5"]))), r.get("att", _att_of(r)))
    ids, tasks, splits, rl, ra, at = [], [], [], [], [], []
    for it in items:  # already sorted by item_id
        d = by_item[it["item_id"]]
        order = sorted(d)
        rls = [d[k][0] for k in order]
        assert sorted(rls) == sorted(it["ratings"]), "join mismatch vs common.items_from_ratings"
        ids.append(it["item_id"])
        tasks.append(it["task"])
        splits.append(SPLIT_NAME[it["split"]])
        rl.append(rls)
        ra.append(order)
        at.append([d[k][1] for k in order])
    return Dataset(name, ids, tasks, splits, rl, ra, at)


def load_committed(name: str, path: Path) -> Dataset:
    old = C.RATINGS
    C.RATINGS = path
    try:
        rows = C.load_rating_rows()
    finally:
        C.RATINGS = old
    return dataset_from_rows(name, rows)


def load_live_snapshot(csv_path: Path, n251: Dataset) -> tuple[Dataset, dict]:
    """Snapshot columns rater,item_id,task_folder,candidate_file,score[,attestation].

    The frozen snapshot has no attestation column. Missing attestations are reconstructed (documented deviation):
    committed N251 attestation for every (rater,item) already present there (scores must be identical), T10 new rows
    blank and V04 new rows 'yes' as recorded in PREREG section 1 (T10 has 53 blank attestations; V04 16 yes).
    """
    raw = list(csv.DictReader(io.StringIO(csv_path.read_text(encoding="utf-8"))))
    has_att = bool(raw) and "attestation" in raw[0]
    n251_map: dict[tuple[str, str], tuple[int, str]] = {}
    for i, iid in enumerate(n251.item_ids):
        for rid, s, a in zip(n251.raters[i], n251.rlists[i], n251.atts[i]):
            n251_map[(rid, iid)] = (s, a)
    rows, meta = [], {"attestation_source": "snapshot column" if has_att else "reconstructed", "score_mismatch_vs_N251": 0,
                      "reconstructed_from_N251": 0, "reconstructed_from_PREREG_rater_rule": 0, "n251_rows_missing_in_live": 0}
    seen = set()
    for r in raw:
        rid = r["rater"].strip()
        if rid == "A1":
            continue
        s = int(round(float(r["score"])))
        key = (rid, r["item_id"])
        seen.add(key)
        if has_att:
            att = (r["attestation"] or "").strip().lower()
        elif key in n251_map:
            if n251_map[key][0] != s:
                meta["score_mismatch_vs_N251"] += 1
            att = n251_map[key][1]
            meta["reconstructed_from_N251"] += 1
        elif rid == "T10":
            att = ""
            meta["reconstructed_from_PREREG_rater_rule"] += 1
        elif rid == "V04":
            att = "yes"
            meta["reconstructed_from_PREREG_rater_rule"] += 1
        else:
            raise ValueError(f"cannot reconstruct attestation for new row of rater {rid}")
        rows.append({"rater_id": rid, "item_id": r["item_id"], "candidate_file": r["candidate_file"],
                     "final_score_0_5": str(s), "att": att})
    meta["n251_rows_missing_in_live"] = len(set(n251_map) - seen)
    return dataset_from_rows("N_live", rows), meta


def histogram_rows(ds: Dataset) -> list[dict]:
    out = []
    for i, iid in enumerate(ds.item_ids):
        c = Counter(ds.rlists[i])
        row = {"item_id": iid, "task_folder": ds.tasks[i], "split": ds.splits[i], "m_ratings": len(ds.rlists[i])}
        row.update({f"n{k}": c.get(k, 0) for k in range(6)})
        out.append(row)
    return out


def dataset_from_histogram(name: str, path: Path) -> Dataset:
    ids, tasks, splits, rl = [], [], [], []
    for r in csv.DictReader(open(path, encoding="utf-8")):
        ids.append(r["item_id"])
        tasks.append(r["task_folder"])
        splits.append(r["split"])
        rl.append([k for k in range(6) for _ in range(int(r[f"n{k}"]))])
    return Dataset(name, ids, tasks, splits, rl)


def fetch_live(out_csv: Path) -> dict:
    """Read-only public Google Sheets CSV export of every native_main sheet in the N251 RAW_MANIFEST.json.

    Writes rater,item_id,task_folder,candidate_file,score,attestation to out_csv (must be outside the repo)."""
    out_csv = out_csv.resolve()
    if CJ_ROOT.resolve() in out_csv.parents:
        raise SystemExit("refusing to write per-rater rows inside the repo")
    man = json.loads((TTJ_RATINGS_N251 / "RAW_MANIFEST.json").read_text())
    entries = [e for e in man["files"] if "__native_main_" in e.get("filename", "")]
    now = datetime.now(timezone.utc)
    rows, status = [], {}
    for e in entries:
        rid = e["rater_id"]
        if rid == "A1":
            continue
        try:
            req = urllib.request.Request(f"https://docs.google.com/spreadsheets/d/{e['spreadsheet_id']}/export?format=csv",
                                         headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                text = resp.read().decode("utf-8-sig")
            n = 0
            for r in csv.DictReader(io.StringIO(text)):
                s = (r.get("final_score_0_5") or "").strip()
                if s in {"0", "1", "2", "3", "4", "5"}:
                    rows.append({"rater": rid, "item_id": r["item_id"], "task_folder": r.get("task_folder", ""),
                                 "candidate_file": r.get("candidate_file", ""), "score": int(s), "attestation": _att_of(r)})
                    n += 1
            status[rid] = {"scored": n, "error": None}
        except Exception as exc:  # logged, never dropped silently
            status[rid] = {"scored": 0, "error": f"{type(exc).__name__}: {str(exc)[:60]}"}
    write_csv(out_csv, rows)
    return {"fetched_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "fetched_pst": now.astimezone(ZoneInfo("America/Los_Angeles")).strftime("%m-%d-%Y %H:%M:%S %Z"),
            "sheets": status, "total_non_a1": len(rows)}


# ----------------------------------------------------------------------------- per-item arrays
def per_item(ds: Dataset) -> dict:
    """Per-item LORO (via metrics.leave_one_rater_out_ceiling on one item), LOTO CONST, and noise decomposition arrays."""
    if "pi" in ds._cache:
        return ds._cache["pi"]
    n = ds.n
    s_arr = np.full((n, 5), np.nan)  # rps ce tvd brier mae
    e_arr = np.full((n, 4), np.nan)  # rps tvd brier mae
    for i, r in enumerate(ds.rlists):
        if len(r) >= 2:
            res = M.leave_one_rater_out_ceiling([r], None, alpha=ALPHA, draws=10, seed=SEED)
            s_arr[i] = [res["smoothed"][k] for k in ("rps", "ce", "tvd", "brier", "mae_05")]
            e_arr[i] = [res["empirical"][k] for k in ("rps", "tvd", "brier", "mae_05")]
    # LOTO constant forecast (fitted on all other tasks' ratings, Laplace 0.5), as in Experiment 70
    t_arr = np.asarray(ds.tasks)
    preds = np.zeros((n, 6))
    for t in sorted(set(ds.tasks)):
        te = np.where(t_arr == t)[0]
        tr = np.where(t_arr != t)[0]
        preds[te] = M.fit_const([ds.rlists[i] for i in tr], alpha=ALPHA)(np.zeros(len(te)))
    cl = M.per_item_losses(preds, ds.rlists)
    cmae = np.array([np.mean(np.abs(float(np.dot(M.CATEGORIES, preds[i])) - np.asarray(r, dtype=float))) for i, r in enumerate(ds.rlists)])
    const = {"rps": cl["rps"], "ce": cl["ce"], "tvd": cl["tvd"], "brier": cl["brier"], "mae": cmae}
    # noise decomposition through metrics.rps_decomp (empirical disagreement floor term; q = p_hat so dist_err = 0)
    m = np.array([len(r) for r in ds.rlists], dtype=float)
    disag = np.empty(n)
    for i, r in enumerate(ds.rlists):
        p = M.empirical_dist(r)
        tot, dist_err, d = M.rps_decomp(p, r)
        assert abs(dist_err) < 1e-12 and abs(tot - d) < 1e-12
        disag[i] = d
    with np.errstate(divide="ignore", invalid="ignore"):
        unb = np.where(m >= 2, disag * m / (m - 1.0), np.nan)
        se = np.array([np.std(r, ddof=1) / math.sqrt(len(r)) if len(r) >= 2 else np.nan for r in ds.rlists])
    share5 = np.array([np.mean(np.asarray(r) == 5) for r in ds.rlists])
    out = {"loro_s": s_arr, "loro_e": e_arr, "const": const, "m": m, "disag": disag, "disag_unb": unb, "se": se, "share5": share5}
    ds._cache["pi"] = out
    return out


def ci_of(tasks, arr, draws=DRAWS, seed=SEED):
    """Mean + task-cluster bootstrap CI of a 1-d per-item array (NaN items dropped first)."""
    arr = np.asarray(arr, dtype=float)
    ok = np.isfinite(arr)
    tt = [t for t, k in zip(tasks, ok) if k]
    a = arr[ok]
    b = M.task_cluster_bootstrap(tt, lambda ii: float(np.mean(a[ii])), draws=draws, seed=seed)
    return {"value": b["point"], "ci_lo": b["ci_lo"], "ci_hi": b["ci_hi"], "width": b["ci_hi"] - b["ci_lo"], "n_items": int(ok.sum()), "n_tasks": b["n_tasks"]}


def summarize(ds: Dataset, split: str | None = None, draws: int = DRAWS) -> dict:
    """LORO (empirical + Laplace-smoothed) and LOTO CONST summary, overall or for one split (tasks of that split)."""
    pi = per_item(ds)
    idx = [i for i in range(ds.n) if split is None or ds.splits[i] == split]
    elig = [i for i in idx if len(ds.rlists[i]) >= 2]
    tasks_all = [ds.tasks[i] for i in idx]
    res = {"n_items": len(idx), "n_tasks": len(set(tasks_all)), "n_ratings": sum(len(ds.rlists[i]) for i in idx),
           "n_items_loro": len(elig), "share5": float(np.mean([y == 5 for i in idx for y in ds.rlists[i]]))}
    lor = M.leave_one_rater_out_ceiling([ds.rlists[i] for i in elig], [ds.tasks[i] for i in elig], alpha=ALPHA, draws=draws, seed=SEED)
    res["loro_smoothed"] = {k: {"value": lor["smoothed"][k], "ci_lo": lor["smoothed_ci"]["ci_lo"][j], "ci_hi": lor["smoothed_ci"]["ci_hi"][j],
                                "width": lor["smoothed_ci"]["ci_hi"][j] - lor["smoothed_ci"]["ci_lo"][j]}
                            for j, k in enumerate(("rps", "ce", "tvd", "brier", "mae_05"))}
    res["loro_empirical"] = {k: {"value": lor["empirical"][k], "ci_lo": lor["empirical_ci"]["ci_lo"][j], "ci_hi": lor["empirical_ci"]["ci_hi"][j],
                                 "width": lor["empirical_ci"]["ci_hi"][j] - lor["empirical_ci"]["ci_lo"][j]}
                             for j, k in enumerate(("rps", "tvd", "brier", "mae_05"))}
    res["loro_empirical"]["ce"] = {"value": None, "note": "undefined (unsmoothed held-out forecast has zero mass on some held-out scores)"}
    res["loro_single_draw_spearman"] = {"mean_of_500_draws": lor["loro_single_draw_spearman_mean"],
                                         "draw_band_p025_p975": lor["loro_single_draw_spearman_p025_p975"],
                                         "note": "mean and 2.5-97.5 percent band over 500 single-held-out-rater draws, not a task bootstrap CI"}
    # gap = smoothed - empirical LORO RPS, per-item (same eligible items), task bootstrap CI
    gap = pi["loro_s"][:, 0] - pi["loro_e"][:, 0]
    res["loro_gap_rps"] = ci_of([ds.tasks[i] for i in elig], gap[elig], draws=draws)
    # LOTO CONST over all idx items (items with >=1 rating)
    res["const_loto"] = {}
    for k in ("rps", "ce", "tvd", "brier", "mae"):
        res["const_loto"][k] = ci_of(tasks_all, pi["const"][k][idx], draws=draws)
    return res


def paired_diff(ds_a: Dataset, ds_b: Dataset, fn_a, fn_b, idx_filter=None, draws=DRAWS, ratio=False) -> dict:
    """Paired task-level difference stat(ds_a) - stat(ds_b) on the items present and finite in both; same task resamples."""
    ia, ib = ds_a.index_of(), ds_b.index_of()
    common = [iid for iid in ds_a.item_ids if iid in ib]
    va = np.array([fn_a(ds_a, ia[iid]) for iid in common], dtype=float)
    vb = np.array([fn_b(ds_b, ib[iid]) for iid in common], dtype=float)
    ok = np.isfinite(va) & np.isfinite(vb)
    if idx_filter is not None:
        ok &= np.array([idx_filter(ds_a, ia[iid]) for iid in common])
    tasks = [ds_a.tasks[ia[iid]] for iid, k in zip(common, ok) if k]
    va, vb = va[ok], vb[ok]
    if ratio:
        stat = lambda ii: np.array([np.mean(va[ii]) - np.mean(vb[ii]), np.mean(va[ii]) / np.mean(vb[ii]) if np.mean(vb[ii]) != 0 else np.nan])  # noqa: E731
        b = M.task_cluster_bootstrap(tasks, stat, draws=draws, seed=SEED)
        return {"diff": b["point"][0], "ci_lo": b["ci_lo"][0], "ci_hi": b["ci_hi"][0], "ratio": b["point"][1],
                "ratio_ci_lo": b["ci_lo"][1], "ratio_ci_hi": b["ci_hi"][1], "mean_a": float(va.mean()), "mean_b": float(vb.mean()),
                "n_items": int(len(va)), "n_tasks": b["n_tasks"], "verdict": shift_class(b["point"][0], b["ci_lo"][0], b["ci_hi"][0])}
    b = M.task_cluster_bootstrap(tasks, lambda ii: float(np.mean(va[ii]) - np.mean(vb[ii])), draws=draws, seed=SEED)
    return {"diff": b["point"], "ci_lo": b["ci_lo"], "ci_hi": b["ci_hi"], "mean_a": float(va.mean()), "mean_b": float(vb.mean()),
            "n_items": int(len(va)), "n_tasks": b["n_tasks"], "verdict": shift_class(b["point"], b["ci_lo"], b["ci_hi"])}


# accessor factories for paired_diff
def acc(group, key, col=None):
    def f(ds, i):
        v = per_item(ds)[group]
        v = v[key] if isinstance(v, dict) else v
        return float(v[i, col]) if col is not None else float(v[i])
    return f


def acc_gap(ds, i):
    pi = per_item(ds)
    return float(pi["loro_s"][i, 0] - pi["loro_e"][i, 0])


# ----------------------------------------------------------------------------- pairwise human-human
def pair_stats(a: np.ndarray, b: np.ndarray, tasks: list[str]) -> dict:
    n = len(a)
    q = lambda x: (np.eye(6)[x] + ALPHA) / (1.0 + 6 * ALPHA)  # noqa: E731  Laplace(0.5) smoothed point mass
    pm = lambda x: np.eye(6)[x]  # noqa: E731
    rps_pm = float(np.mean([M.rps_item(pm(x), [y]) for x, y in zip(a, b)]))
    tvd_pm = float(np.mean([M.tvd_item(pm(x), [y]) for x, y in zip(a, b)]))
    # Laplace(0.5) forecasts, symmetrised over both directions (A predicts B, B predicts A)
    def sym(fn):
        return float(0.5 * (np.mean([fn(q(x), [y]) for x, y in zip(a, b)]) + np.mean([fn(q(y), [x]) for x, y in zip(a, b)])))
    ce_l, rps_l, tvd_l = sym(M.ce_item), sym(M.rps_item), sym(M.tvd_item)
    af, bf = a.astype(float), b.astype(float)
    icc = M.icc_two_way(af, bf, "A")
    qwk = M.quadratic_weighted_kappa(af, bf)
    if n < 3:
        sp = pe = "UNDEFINED_N<3"
    elif np.ptp(af) == 0 or np.ptp(bf) == 0:
        sp = pe = "UNDEFINED_CONST"
    else:
        sp, pe = M.spearman_corr(af, bf), M.pearson_corr(af, bf)
    rps_ci = M.task_cluster_bootstrap(tasks, lambda ii: float(np.mean(np.abs(af[ii] - bf[ii])) / 5.0), draws=DRAWS, seed=SEED) if n >= MIN_SHARED else None
    return {
        "n_items": n, "n_tasks": len(set(tasks)),
        "RPS": rps_pm, "RPS_ci_lo": rps_ci["ci_lo"] if rps_ci else None, "RPS_ci_hi": rps_ci["ci_hi"] if rps_ci else None,
        "CE": ce_l, "TVD": tvd_pm, "RPS_laplace": rps_l, "TVD_laplace": tvd_l,
        "MAE_05": float(np.mean(np.abs(af - bf))), "bias_05": float(np.mean(af - bf)),
        "ICC_A1": icc if math.isfinite(icc) else "UNDEFINED_CONST",
        "QWK": qwk if math.isfinite(qwk) else "UNDEFINED_CONST",
        "within1": float(np.mean(np.abs(af - bf) <= 1.0)), "exact": float(np.mean(a == b)),
        "share5_A": float(np.mean(a == 5)), "share5_B": float(np.mean(b == 5)),
        "Spearman": sp, "Pearson": pe,
    }


def pairwise(ds: Dataset) -> tuple[list[dict], list[dict]]:
    """Every rater pair with >= MIN_SHARED shared scored items (main) and every non-empty pair below it (completeness)."""
    m: dict[str, dict[str, int]] = defaultdict(dict)
    for i, iid in enumerate(ds.item_ids):
        for rid, s in zip(ds.raters[i], ds.rlists[i]):
            m[rid][iid] = s
    raters = sorted(m)
    main, small = [], []
    for x in range(len(raters)):
        for y in range(x + 1, len(raters)):
            ra, rb = raters[x], raters[y]
            shared = sorted(set(m[ra]) & set(m[rb]))
            if not shared:
                small.append({"snapshot": ds.name, "rater_a": ra, "rater_b": rb, "n_shared": 0})
                continue
            a = np.array([m[ra][i] for i in shared])
            b = np.array([m[rb][i] for i in shared])
            tasks = [ds.tasks[ds.item_ids.index(i)] for i in shared]
            st = pair_stats(a, b, tasks)
            row = {"snapshot": ds.name, "rater_a": ra, "rater_b": rb, **st}
            if len(shared) >= MIN_SHARED:
                main.append(row)
            else:
                small.append({"snapshot": ds.name, "rater_a": ra, "rater_b": rb, "n_shared": len(shared), "RPS": st["RPS"], "MAE_05": st["MAE_05"],
                              "within1": st["within1"], "Spearman": st["Spearman"], "Pearson": st["Pearson"]})
    return main, small


def rater_counts(ds: Dataset) -> list[dict]:
    c = Counter(r for rs in ds.raters for r in rs)
    att = defaultdict(Counter)
    for i in range(ds.n):
        for r, a in zip(ds.raters[i], ds.atts[i]):
            att[r][a or "blank"] += 1
    return [{"snapshot": ds.name, "rater_id": r, "scored_rows": c[r], "attestation_counts": dict(att[r])} for r in sorted(c)]


def depth_table(ds: Dataset) -> dict:
    m = Counter(len(r) for r in ds.rlists)
    return {"n_items": ds.n, "n_ratings": ds.n_ratings(), "mean_raters_per_item": ds.n_ratings() / ds.n,
            "items_by_n_raters": {int(k): v for k, v in sorted(m.items())},
            "items_ge2": sum(v for k, v in m.items() if k >= 2), "items_ge3": sum(v for k, v in m.items() if k >= 3),
            "items_exactly2": m.get(2, 0)}


# ----------------------------------------------------------------------------- Gate G0
def gate_g0(n250: Dataset) -> dict:
    ref = json.loads((E70 / "results/study1_human_cohorts.json").read_text())["native_main"]
    s = summarize(n250)
    pw, _ = pairwise(n250)
    qwk = next(p["QWK"] for p in pw if p["rater_a"] == "T05" and p["rater_b"] == "T08")
    checks = {
        "LORO_empirical_RPS": (s["loro_empirical"]["rps"]["value"], ref["loro_ceiling"]["empirical"]["rps"], 0.0580),
        "LORO_smoothed_RPS": (s["loro_smoothed"]["rps"]["value"], ref["loro_ceiling"]["smoothed"]["rps"], None),
        "LOTO_CONST_RPS": (s["const_loto"]["rps"]["value"], ref["const_loto"]["rps"]["val"], 0.0698),
        "LOTO_CONST_CE": (s["const_loto"]["ce"]["value"], ref["const_loto"]["ce"]["val"], None),
        "T05_T08_QWK": (qwk, next(p["qwk"] for p in ref["pairwise_agreement"] if p["rater_a"] == "T05" and p["rater_b"] == "T08"), 0.7571),
        "LORO_single_draw_Spearman": (s["loro_single_draw_spearman"]["mean_of_500_draws"], ref["loro_ceiling"]["loro_single_draw_spearman_mean"], 0.5098),
        "LORO_empirical_RPS_CI_lo": (s["loro_empirical"]["rps"]["ci_lo"], ref["loro_ceiling"]["empirical_ci"]["ci_lo"][0], None),
        "LORO_empirical_RPS_CI_hi": (s["loro_empirical"]["rps"]["ci_hi"], ref["loro_ceiling"]["empirical_ci"]["ci_hi"][0], None),
    }
    out, ok = {}, True
    for k, (got, full, pub) in checks.items():
        d_full = abs(got - full)
        d_pub = abs(round(got, 4) - pub) if pub is not None else None
        passed = d_full <= 1e-6 and (d_pub is None or d_pub <= 1e-9)
        ok &= passed
        out[k] = {"measured": got, "exp70_json_full_precision": full, "exp70_published_4dp": pub, "abs_diff_vs_json": d_full,
                  "abs_diff_vs_published_4dp_after_rounding": d_pub, "pass_1e-6": passed}
    return {"gate": "G0", "tolerance": 1e-6, "status": "PASS" if ok else "FAIL", "checks": out,
            "n_ratings": n250.n_ratings(), "reference": "experiments/70_*/results/study1_human_cohorts.json (Study 1, native_main) and published 4-dp values"}


# ----------------------------------------------------------------------------- main analysis
def analyse(snaps: dict[str, Dataset], with_pairs: dict[str, bool], draws: int = DRAWS) -> dict:
    out: dict = {"snapshots": {}, "paired": {}, "width_ratio": [], "noise": {}, "attestation": {}}
    for name, ds in snaps.items():
        entry = {"depth": depth_table(ds), "overall": summarize(ds, None, draws), "strata": {sp: summarize(ds, sp, draws) for sp in SPLITS}}
        h = Counter(y for r in ds.rlists for y in r)
        entry["score_histogram_0_5"] = {str(k): h.get(k, 0) for k in range(6)}
        entry["share_score_5"] = h.get(5, 0) / sum(h.values())
        out["snapshots"][name] = entry
    # width ratios (PREREG section 4): width(N_live) / width(base)
    rows = []
    for scope in ["overall"] + SPLITS:
        for label, grp, key in [("LORO empirical RPS", "loro_empirical", "rps"), ("LORO smoothed RPS", "loro_smoothed", "rps"),
                                ("LORO smoothed CE", "loro_smoothed", "ce"), ("LORO smoothed TVD", "loro_smoothed", "tvd"),
                                ("LOTO CONST RPS", "const_loto", "rps"), ("LOTO CONST CE", "const_loto", "ce"),
                                ("LOTO CONST TVD", "const_loto", "tvd"), ("LORO gap (smoothed - empirical RPS)", "loro_gap_rps", None)]:
            def pick(name):
                s = out["snapshots"][name]["overall"] if scope == "overall" else out["snapshots"][name]["strata"][scope]
                return s[grp] if key is None else s[grp][key]
            w = {n: pick(n)["width"] for n in SNAPS}
            v = {n: pick(n)["value"] for n in SNAPS}
            row = {"scope": scope, "n_tasks": out["snapshots"]["N_live"]["overall" if scope == "overall" else "strata"][scope]["n_tasks"] if scope != "overall" else 25,
                   "statistic": label, **{f"value_{n}": v[n] for n in SNAPS}, **{f"width_{n}": w[n] for n in SNAPS},
                   "width_ratio_live_over_N250": w["N_live"] / w["N250"], "class_vs_N250": width_class(w["N_live"] / w["N250"]),
                   "width_ratio_live_over_N251": w["N_live"] / w["N251"], "class_vs_N251": width_class(w["N_live"] / w["N251"])}
            rows.append(row)
    out["width_ratio"] = rows
    # paired cross-snapshot differences (task-level paired bootstrap)
    L = snaps["N_live"]
    specs = [
        ("LORO empirical RPS", acc("loro_e", None, 0), None), ("LORO smoothed RPS", acc("loro_s", None, 0), None),
        ("LORO smoothed CE", acc("loro_s", None, 1), None), ("LORO smoothed TVD", acc("loro_s", None, 2), None),
        ("LORO gap (smoothed - empirical RPS)", acc_gap, "ratio"),
        ("LOTO CONST RPS", acc("const", "rps"), None), ("LOTO CONST CE", acc("const", "ce"), None), ("LOTO CONST TVD", acc("const", "tvd"), None),
        ("empirical disagreement floor (rps_decomp)", acc("disag", None), None),
        ("unbiased m/(m-1) disagreement floor", acc("disag_unb", None), None),
        ("within-item standard error s_i/sqrt(m_i)", acc("se", None), None),
    ]
    paired = []
    for base in ("N250", "N251"):
        for label, fn, mode in specs:
            for scope in ["overall"] + SPLITS:
                filt = None if scope == "overall" else (lambda ds, i, sc=scope: ds.splits[i] == sc)
                r = paired_diff(L, snaps[base], fn, fn, idx_filter=filt, draws=draws, ratio=(mode == "ratio"))
                paired.append({"contrast": f"N_live - {base}", "statistic": label, "scope": scope, **r})
    out["paired"] = paired
    # updated items and score-5 share
    upd = {}
    for base in ("N250", "N251"):
        bi = snaps[base].index_of()
        items = [i for i, iid in enumerate(L.item_ids) if len(L.rlists[i]) > len(snaps[base].rlists[bi[iid]])]
        new_ratings = []
        for i in items:
            old = Counter(snaps[base].rlists[bi[L.item_ids[i]]])
            cur = Counter(L.rlists[i])
            for k, c in (cur - old).items():
                new_ratings += [k] * c
        allr_live = [y for i in items for y in L.rlists[i]]
        allr_base = [y for i in items for y in snaps[base].rlists[bi[L.item_ids[i]]]]
        upd[base] = {"n_items_updated": len(items), "n_new_ratings": len(new_ratings),
                     "share5_live_all_ratings_on_updated_items": float(np.mean(np.asarray(allr_live) == 5)),
                     "share5_base_ratings_on_same_items": float(np.mean(np.asarray(allr_base) == 5)),
                     "share5_new_ratings_only": float(np.mean(np.asarray(new_ratings) == 5)) if new_ratings else None,
                     "share5_live_overall": out["snapshots"]["N_live"]["share_score_5"],
                     "share5_live_items_not_updated": float(np.mean(np.asarray([y for i in range(L.n) if i not in set(items) for y in L.rlists[i]]) == 5)),
                     "item_idx": items}
    # noise decomposition table
    noise = {}
    for name in SNAPS:
        pi = per_item(snaps[name])
        ok = np.isfinite(pi["se"])
        noise[name] = {"mean_empirical_disagreement": float(np.mean(pi["disag"])), "mean_unbiased_disagreement_m_ge2": float(np.nanmean(pi["disag_unb"])),
                       "mean_within_item_SE": float(np.nanmean(pi["se"])), "n_items_m_ge2": int(ok.sum()), "mean_raters_per_item": float(np.mean(pi["m"]))}
        for base in ("N250", "N251"):
            if name == "N_live":
                items = upd[base]["item_idx"]
                bi = snaps[base].index_of()
                pib = per_item(snaps[base])
                noise[name][f"on_updated_items_vs_{base}"] = {
                    "n_items": len(items),
                    "live_mean_disag": float(np.mean(pi["disag"][items])), "base_mean_disag": float(np.mean([pib["disag"][bi[L.item_ids[i]]] for i in items])),
                    "live_mean_unbiased_disag": float(np.nanmean(pi["disag_unb"][items])), "base_mean_unbiased_disag": float(np.nanmean([pib["disag_unb"][bi[L.item_ids[i]]] for i in items])),
                    "live_mean_SE": float(np.nanmean(pi["se"][items])), "base_mean_SE": float(np.nanmean([pib["se"][bi[L.item_ids[i]]] for i in items])),
                    "live_mean_m": float(np.mean(pi["m"][items])), "base_mean_m": float(np.mean([pib["m"][bi[L.item_ids[i]]] for i in items]))}
    for base in ("N250", "N251"):
        bi = snaps[base].index_of()
        items = upd[base]["item_idx"]
        sel = set(L.item_ids[i] for i in items)
        for label, fn in [("empirical disagreement floor (rps_decomp)", acc("disag", None)), ("within-item standard error s_i/sqrt(m_i)", acc("se", None)),
                          ("unbiased m/(m-1) disagreement floor", acc("disag_unb", None))]:
            r = paired_diff(L, snaps[base], fn, fn, idx_filter=lambda ds, i, sel=sel: ds.item_ids[i] in sel, draws=draws)
            out["paired"].append({"contrast": f"N_live - {base}", "statistic": label, "scope": "updated_items", **r})
    out["noise"] = {"by_snapshot": noise, "updated_items": {b: {k: v for k, v in u.items() if k != "item_idx"} for b, u in upd.items()}}
    out["_updated_idx"] = {b: u["item_idx"] for b, u in upd.items()}
    return out


def attestation_sensitivity(snaps: dict[str, Dataset], draws: int = DRAWS, live_drop: Dataset | None = None) -> dict:
    out = {}
    for name in SNAPS:
        ds = snaps[name]
        if name == "N_live" and live_drop is not None:
            dd = live_drop
        elif ds.atts is not None:
            dd = ds.drop_blank()
        else:
            continue
        sa, sd = summarize(ds, None, draws), summarize(dd, None, draws)
        ia, ib = ds.index_of(), dd.index_of()
        elig = lambda d, i: float(len(d.rlists[i]) >= 2)  # noqa: E731
        d_emp = paired_diff(dd, ds, acc("loro_e", None, 0), acc("loro_e", None, 0), draws=draws)
        d_sm = paired_diff(dd, ds, acc("loro_s", None, 0), acc("loro_s", None, 0), draws=draws)
        d_const = paired_diff(dd, ds, acc("const", "rps"), acc("const", "rps"), draws=draws)
        blank_rows = sum(1 for i in range(ds.n) for a in (ds.atts[i] if ds.atts else []) if a == "") if ds.atts else None
        out[name] = {
            "n_ratings_all": ds.n_ratings(), "n_ratings_drop_blank": dd.n_ratings(), "n_blank_rows": blank_rows,
            "n_items_all": ds.n, "n_items_drop_blank": dd.n, "n_items_loro_all": sa["n_items_loro"], "n_items_loro_drop_blank": sd["n_items_loro"],
            "n_tasks_drop_blank": sd["n_tasks"], "share5_all": sa["share5"], "share5_drop_blank": sd["share5"],
            "all": {"loro_empirical_rps": sa["loro_empirical"]["rps"], "loro_smoothed_rps": sa["loro_smoothed"]["rps"],
                    "loto_const_rps": sa["const_loto"]["rps"], "loto_const_ce": sa["const_loto"]["ce"], "loto_const_tvd": sa["const_loto"]["tvd"]},
            "drop_blank": {"loro_empirical_rps": sd["loro_empirical"]["rps"], "loro_smoothed_rps": sd["loro_smoothed"]["rps"],
                           "loto_const_rps": sd["const_loto"]["rps"], "loto_const_ce": sd["const_loto"]["ce"], "loto_const_tvd": sd["const_loto"]["tvd"]},
            "delta_drop_minus_all": {
                "loro_empirical_rps": sd["loro_empirical"]["rps"]["value"] - sa["loro_empirical"]["rps"]["value"],
                "loro_smoothed_rps": sd["loro_smoothed"]["rps"]["value"] - sa["loro_smoothed"]["rps"]["value"],
                "loto_const_rps": sd["const_loto"]["rps"]["value"] - sa["const_loto"]["rps"]["value"],
                "loto_const_ce": sd["const_loto"]["ce"]["value"] - sa["const_loto"]["ce"]["value"],
                "loto_const_tvd": sd["const_loto"]["tvd"]["value"] - sa["const_loto"]["tvd"]["value"]},
            "paired_on_common_items": {"loro_empirical_rps": d_emp, "loro_smoothed_rps": d_sm, "loto_const_rps": d_const},
        }
    return out


# ----------------------------------------------------------------------------- hypotheses and verdict
def decide(res: dict, pw_live: list[dict] | None, att: dict) -> dict:
    snaps = res["snapshots"]
    live, n250 = snaps["N_live"]["overall"], snaps["N250"]["overall"]
    wr = {r["statistic"]: r for r in res["width_ratio"] if r["scope"] == "overall"}
    pr = {(p["contrast"], p["statistic"], p["scope"]): p for p in res["paired"]}
    v: dict = {}
    # ---- C1 / H1 on live pairwise
    if pw_live is not None:
        idx = {(p["rater_a"], p["rater_b"]): p for p in pw_live}
        get = lambda x, y: idx.get((x, y)) or idx.get((y, x))  # noqa: E731
        c1 = []
        for new in ("T10", "V04"):
            for old in ("T05", "T08"):
                p = get(new, old)
                if p is None:
                    c1.append({"pair": f"{new}-{old}", "status": "NOT_EVALUABLE"})
                    continue
                c1.append({"pair": f"{new}-{old}", "n_items": p["n_items"], "RPS": p["RPS"], "RPS_laplace": p["RPS_laplace"], "within1": p["within1"],
                           "pass": bool(p["RPS"] <= H1_RPS and p["within1"] >= H1_WITHIN1),
                           "pass_if_RPS_laplace": bool(p["RPS_laplace"] <= H1_RPS and p["within1"] >= H1_WITHIN1)})
        v["C1_pairs"] = c1
        v["C1"] = all(x.get("pass") for x in c1)
        v["C1_if_RPS_laplace"] = all(x.get("pass_if_RPS_laplace") for x in c1)
        h1 = []
        for new in ("T10", "V04"):
            for old in ("T05", "T08", "T12"):
                p = get(new, old)
                if p is None or p["n_items"] < MIN_SHARED:
                    h1.append({"pair": f"{new}-{old}", "status": "NOT_EVALUABLE (<8 shared items)", "n_items": None if p is None else p["n_items"]})
                    continue
                restricted = max(p["share5_A"], p["share5_B"]) >= RANGE_RESTRICT_SHARE5
                qwk = p["QWK"] if isinstance(p["QWK"], float) else float("nan")
                base_ok = p["RPS"] <= H1_RPS and p["within1"] >= H1_WITHIN1
                strict = base_ok and (qwk >= H1_QWK)
                h1.append({"pair": f"{new}-{old}", "n_items": p["n_items"], "RPS": p["RPS"], "within1": p["within1"], "QWK": p["QWK"],
                           "range_restricted_at_5": bool(restricted), "pass_strict": bool(strict), "pass_with_range_restriction_clause": bool(base_ok and (qwk >= H1_QWK or restricted))})
        v["H1_pairs"] = h1
        ev = [x for x in h1 if "pass_strict" in x]
        v["H1_strict"] = all(x["pass_strict"] for x in ev) if ev else None
        v["H1"] = all(x["pass_with_range_restriction_clause"] for x in ev) if ev else None
    # ---- C2 / H2
    gap = pr[("N_live - N250", "LORO gap (smoothed - empirical RPS)", "overall")]
    emp_w = wr["LORO empirical RPS"]
    gap250 = snaps["N250"]["overall"]["loro_smoothed"]["rps"]["value"] - snaps["N250"]["overall"]["loro_empirical"]["rps"]["value"]
    gap_live = live["loro_smoothed"]["rps"]["value"] - live["loro_empirical"]["rps"]["value"]
    gap251 = snaps["N251"]["overall"]["loro_smoothed"]["rps"]["value"] - snaps["N251"]["overall"]["loro_empirical"]["rps"]["value"]
    v["gap"] = {"N250": gap250, "N251": gap251, "N_live": gap_live, "gap_ratio_live_over_N250": gap_live / gap250, "gap_ratio_live_over_N251": gap_live / gap251,
                "paired_diff_vs_N250": {k: gap[k] for k in ("diff", "ci_lo", "ci_hi", "ratio", "ratio_ci_lo", "ratio_ci_hi")}}
    v["C2_gap_clause"] = bool(gap_live / gap250 <= 0.85 and gap["ci_hi"] < 0)
    v["C2_width_clause"] = bool(emp_w["width_ratio_live_over_N250"] <= 0.85)
    v["C2"] = v["C2_gap_clause"] or v["C2_width_clause"]
    emp_live = live["loro_empirical"]["rps"]["value"]
    v["H2"] = bool(v["C2_gap_clause"] and 0.045 <= emp_live <= 0.080)
    v["H2_parts"] = {"gap_shrinks_ge15pct_with_ci_hi_lt0": v["C2_gap_clause"], "empirical_LORO_RPS_in_[0.045,0.080]": bool(0.045 <= emp_live <= 0.080), "empirical_LORO_RPS_live": emp_live}
    # ---- C3 / H4 (const part)
    a = att["N_live"]["delta_drop_minus_all"]
    v["C3"] = bool(abs(a["loto_const_rps"]) < 0.015 and abs(a["loro_empirical_rps"]) < 0.015)
    v["C3_values"] = {"delta_loto_const_rps": a["loto_const_rps"], "delta_loro_empirical_rps": a["loro_empirical_rps"], "n_drop_blank": att["N_live"]["n_ratings_drop_blank"]}
    # ---- H3
    se = pr[("N_live - N250", "within-item standard error s_i/sqrt(m_i)", "overall")]
    v["H3_se"] = {"diff": se["diff"], "ci_lo": se["ci_lo"], "ci_hi": se["ci_hi"], "mean_live": se["mean_a"], "mean_N250": se["mean_b"], "verdict": se["verdict"]}
    v["H3_width_ratio_empirical_LORO_RPS"] = emp_w["width_ratio_live_over_N250"]
    v["H3_se_decreases"] = bool(se["verdict"] == "decrease")
    v["H3_width_gt_0.80"] = bool(emp_w["width_ratio_live_over_N250"] > 0.80)
    v["H3"] = v["H3_se_decreases"] and v["H3_width_gt_0.80"]
    # ---- H4
    s5 = snaps["N_live"]["share_score_5"]
    v["H4_share5_live"] = s5
    v["H4_share5_ge_65"] = bool(s5 >= 0.65)
    v["H4_const_delta_lt_0.015"] = bool(abs(a["loto_const_rps"]) < 0.015)
    v["H4"] = v["H4_share5_ge_65"] and v["H4_const_delta_lt_0.015"]
    # ---- overall
    clauses = [v.get("C1"), v["C2"], v["C3"]]
    n_ok = sum(bool(c) for c in clauses)
    v["clauses"] = {"C1": v.get("C1"), "C2": v["C2"], "C3": v["C3"]}
    v["overall"] = "NOT_EVALUATED (no live pairwise data in this mode)" if v.get("C1") is None else "SUPPORTS" if n_ok == 3 else ("PARTIALLY SUPPORTS" if n_ok >= 1 else "REFUTES")
    v["overall_rule_note"] = "PREREG fixes SUPPORTS = C1 and C2 and C3. It does not say how to split PARTIALLY SUPPORTS from REFUTES; operationalisation used here: none of C1, C2, C3 holds -> REFUTES, otherwise PARTIALLY SUPPORTS."
    return v


# ----------------------------------------------------------------------------- figure
def make_figure(snaps: dict[str, Dataset], res: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    col = {"N250": "#0072B2", "N251": "#8C8C8C", "N_live": "#D55E00"}
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.2))
    # (A) rater depth shift
    ax = axes[0]
    ks = list(range(2, 1 + max(int(k) for n in SNAPS for k in res["snapshots"][n]["depth"]["items_by_n_raters"]) + 1))
    w = 0.26
    for j, n in enumerate(SNAPS):
        d = res["snapshots"][n]["depth"]["items_by_n_raters"]
        ax.bar(np.array(ks) + (j - 1) * w, [d.get(k, d.get(str(k), 0)) for k in ks], width=w, color=col[n], label=f"{n} ({res['snapshots'][n]['depth']['n_ratings']} ratings)")
    ax.set_xlabel("ratings per item (rater depth)")
    ax.set_ylabel("number of items (of 100)")
    ax.set_title("A. Rater-depth shift")
    ax.set_xticks(ks)
    ax.grid(True)
    ax.legend(frameon=False)
    # (B) per-item disagreement N250 vs live
    ax = axes[1]
    p0, p1 = per_item(snaps["N250"]), per_item(snaps["N_live"])
    upd = np.zeros(snaps["N_live"].n, dtype=bool)
    upd[res["_updated_idx"]["N250"]] = True
    ax.scatter(p0["disag"][~upd], p1["disag"][~upd], s=44, alpha=0.7, color="#8C8C8C", edgecolor="white", linewidth=0.6, label=f"items without new ratings ({int((~upd).sum())})")
    ax.scatter(p0["disag"][upd], p1["disag"][upd], s=44, alpha=0.7, color="#D55E00", edgecolor="white", linewidth=0.6, label=f"items with new ratings ({int(upd.sum())})")
    mx = float(max(p0["disag"].max(), p1["disag"].max())) * 1.05
    ax.plot([0, mx], [0, mx], color="black", linewidth=1, linestyle="--", label="y = x")
    ax.set_xlabel("per-item empirical disagreement floor, N250 (rps_decomp)")
    ax.set_ylabel("same, live N=316")
    ax.set_title("B. Per-item rater disagreement")
    ax.grid(True)
    ax.legend(frameon=False, loc="upper left")
    # (C) LORO and CONST with task-bootstrap CIs
    ax = axes[2]
    stats = [("LORO empirical RPS", "loro_empirical", "rps"), ("LORO smoothed RPS", "loro_smoothed", "rps"), ("LOTO CONST RPS", "const_loto", "rps")]
    for j, n in enumerate(SNAPS):
        xs = np.arange(len(stats)) + (j - 1) * 0.22
        vals = [res["snapshots"][n]["overall"][g][k]["value"] for _, g, k in stats]
        lo = [res["snapshots"][n]["overall"][g][k]["ci_lo"] for _, g, k in stats]
        hi = [res["snapshots"][n]["overall"][g][k]["ci_hi"] for _, g, k in stats]
        ax.errorbar(xs, vals, yerr=[np.array(vals) - np.array(lo), np.array(hi) - np.array(vals)], fmt="o", color=col[n], capsize=4, markersize=8, linewidth=2, label=n)
    ax.set_xticks(range(len(stats)))
    ax.set_xticklabels([s[0] for s in stats], rotation=12)
    ax.set_ylabel("RPS (lower is better), 95% task-bootstrap CI (B=2000, seed 69)")
    ax.set_title("C. LORO ceiling and CONST, 25 tasks")
    ax.grid(True)
    ax.legend(frameon=False)
    fig.suptitle("Experiment 73. harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5; deterministic CPU statistics, no model call", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ----------------------------------------------------------------------------- driver
def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--live-csv", type=Path, help="frozen live snapshot CSV (rater,item_id,task_folder,candidate_file,score[,attestation]); never committed")
    ap.add_argument("--live-manifest", type=Path, help="snapshot manifest JSON (fetched_utc, per-sheet counts)")
    ap.add_argument("--histogram-only", action="store_true", help="read live data from the committed de-identified histograms; skips live pairwise")
    ap.add_argument("--fetch-live", type=Path, help="fetch the live public CSVs now (read-only) into this path outside the repo, then analyse it")
    ap.add_argument("--hist-dir", type=Path, help="directory holding the item_score_histograms_*.csv for --histogram-only (default: --out)")
    ap.add_argument("--out", type=Path, default=EXP_DIR / "results")
    ap.add_argument("--draws", type=int, default=DRAWS)
    args = ap.parse_args(argv)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    run_utc = datetime.now(timezone.utc)

    # pins
    pins = {}
    for k, (p, sha) in PINS.items():
        got = sha256_file(p)
        pins[k] = {"expected": sha, "measured": got, "match": got == sha}
        if got != sha:
            raise SystemExit(f"SHA-256 pin mismatch for {k}")
    pins["cert_judge_head_now"] = git_head(CJ_ROOT)
    pins["cert_judge_pinned_head_is_ancestor"] = git_is_ancestor(CJ_ROOT, PIN_CJ_HEAD)
    pins["ttj_head"] = {"expected": PIN_TTJ_HEAD, "measured": git_head(TTJ_ROOT), "match": git_head(TTJ_ROOT) == PIN_TTJ_HEAD}

    n250 = load_committed("N250", RATINGS_N250)
    n251 = load_committed("N251", TTJ_RATINGS_N251)
    g0 = gate_g0(n250)
    write_json(out / "gate_g0.json", g0)
    if g0["status"] != "PASS":
        print("Gate G0 FAILED", file=sys.stderr)
        return 2

    fetch_meta = None
    live_drop = None
    live_meta: dict = {}
    if args.fetch_live:
        fetch_meta = fetch_live(args.fetch_live)
        args.live_csv = args.fetch_live
    if args.histogram_only:
        live = dataset_from_histogram("N_live", (args.hist_dir or out) / "item_score_histograms_N_live.csv")
        live_drop = dataset_from_histogram("N_live_drop_blank", (args.hist_dir or out) / "item_score_histograms_N_live_drop_blank.csv")
        live_meta = {"mode": "histogram-only", "attestation_source": "committed de-identified histogram of non-blank-attestation ratings"}
    else:
        if not args.live_csv:
            raise SystemExit("need --live-csv (or --histogram-only / --fetch-live)")
        live, rec = load_live_snapshot(args.live_csv, n251)
        live_meta = {"mode": "snapshot", "snapshot_sha256": sha256_file(args.live_csv), **rec}
        if live_meta["score_mismatch_vs_N251"] or live_meta["n251_rows_missing_in_live"]:
            print("WARNING: live snapshot disagrees with N251", live_meta, file=sys.stderr)
    manifest = None
    if args.live_manifest and args.live_manifest.exists():
        mm = json.loads(args.live_manifest.read_text())
        pst = datetime.strptime(mm["fetched_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(ZoneInfo("America/Los_Angeles"))
        sheets = mm["sheets"]
        manifest = {"fetched_utc": mm["fetched_utc"], "fetched_pst": pst.strftime("%m-%d-%Y %H:%M:%S %Z"),
                    "manifest_sha256": sha256_file(args.live_manifest), "total_non_a1": mm["total_non_a1"],
                    "sheets_total": len(sheets), "sheets_ok": sum(1 for s in sheets.values() if not s["error"]),
                    "sheets_with_error": {k: s["error"] for k, s in sheets.items() if s["error"]},
                    "scored_rows_by_rater": {k: s["scored"] for k, s in sheets.items() if s["scored"]}, "unverified_note": LIVE_UNVERIFIED}
    if fetch_meta:
        manifest = fetch_meta
    live_meta["manifest"] = manifest

    snaps = {"N250": n250, "N251": n251, "N_live": live}
    res = analyse(snaps, {}, args.draws)
    drop_live_for_att = live_drop
    att = attestation_sensitivity(snaps, args.draws, live_drop=drop_live_for_att)

    pw_all, small_all, counts = {}, {}, []
    for name in SNAPS:
        ds = snaps[name]
        if ds.raters is None:
            continue
        pw_all[name], small_all[name] = pairwise(ds)
        counts += rater_counts(ds)
    verdict = decide(res, pw_all.get("N_live"), att)

    # outputs
    for name, rows in pw_all.items():
        write_csv(out / f"pairwise_{name}.csv", rows)
    write_csv(out / "pairwise_completeness_lt8_shared.csv", [r for n in small_all for r in small_all[n]])
    write_csv(out / "rater_counts.csv", [{**c, "attestation_counts": json.dumps(c["attestation_counts"], sort_keys=True)} for c in counts])
    write_csv(out / "width_ratios.csv", res["width_ratio"])
    write_csv(out / "paired_differences.csv", res["paired"])
    flat = []
    for n in SNAPS:
        for scope, s in [("overall", res["snapshots"][n]["overall"])] + [(sp, res["snapshots"][n]["strata"][sp]) for sp in SPLITS]:
            row = {"snapshot": n, "scope": scope, "n_items": s["n_items"], "n_tasks": s["n_tasks"], "n_ratings": s["n_ratings"], "share_score_5": s["share5"]}
            for g in ("loro_empirical", "loro_smoothed", "const_loto"):
                for k, d in s[g].items():
                    if d.get("value") is not None:
                        row[f"{g}_{k}"] = d["value"]
                        row[f"{g}_{k}_ci_lo"] = d["ci_lo"]
                        row[f"{g}_{k}_ci_hi"] = d["ci_hi"]
            row["loro_single_draw_spearman_mean"] = s["loro_single_draw_spearman"]["mean_of_500_draws"]
            flat.append(row)
    write_csv(out / "loro_const_by_snapshot_and_split.csv", flat)
    write_csv(out / "noise_decomposition.csv", [{"snapshot": n, **{k: v for k, v in d.items() if not isinstance(v, dict)}} for n, d in res["noise"]["by_snapshot"].items()])
    att_rows = []
    for n, a in att.items():
        for variant in ("all", "drop_blank"):
            for k, d in a[variant].items():
                att_rows.append({"snapshot": n, "variant": variant, "statistic": k, "value": d["value"], "ci_lo": d["ci_lo"], "ci_hi": d["ci_hi"], "n_ratings": a["n_ratings_all" if variant == "all" else "n_ratings_drop_blank"]})
    write_csv(out / "attestation_sensitivity.csv", att_rows)
    for name in SNAPS:
        write_csv(out / f"item_score_histograms_{name}.csv", histogram_rows(snaps[name]))
    if live.atts is not None:
        write_csv(out / "item_score_histograms_N_live_drop_blank.csv", histogram_rows(live.drop_blank()))
    write_json(out / "verdicts.json", verdict)

    summary = {
        "experiment": 73, "harness": "Claude Code subagent for ub9sc", "model": "claude-sonnet-5-5",
        "statement": "all statistics are deterministic CPU code, no model call produced any score; $0 spend",
        "run_utc": run_utc.strftime("%Y-%m-%dT%H:%M:%SZ"), "run_pst": run_utc.astimezone(ZoneInfo("America/Los_Angeles")).strftime("%m-%d-%Y %H:%M:%S %Z"),
        "bootstrap": {"draws": args.draws, "seed": SEED, "unit": "task (25 tasks); strata train 10 / validation 5 / test 10"},
        "python": sys.version.split()[0], "numpy": np.__version__, "pins": pins, "gate_g0": g0, "live": live_meta,
        "snapshots": res["snapshots"], "width_ratio": res["width_ratio"], "paired": res["paired"], "noise": res["noise"],
        "attestation_sensitivity": att, "verdicts": verdict,
        "pairwise_main_counts": {n: len(r) for n, r in pw_all.items()},
        "rater_counts": counts,
    }
    try:
        import scipy
        summary["scipy"] = scipy.__version__
        import matplotlib
        summary["matplotlib"] = matplotlib.__version__
    except Exception:
        pass
    write_json(out / "summary.json", summary)
    make_figure(snaps, res, out / "fig_exp73_rater_depth_item_disagreement_loro_ci.png")
    print("Gate G0:", g0["status"], "| overall:", verdict["overall"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
