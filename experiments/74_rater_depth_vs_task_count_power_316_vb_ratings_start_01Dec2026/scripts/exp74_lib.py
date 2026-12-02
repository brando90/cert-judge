#!/usr/bin/env python3
"""Experiment 74 library: cohorts, frames, task bootstraps (one-stage and two-stage), variance decomposition,
task-count scaling and power, and repeated 5-fold task CV for Formulations 3 and 4.

CPU only, no model call. The join, split and metric code is imported, not rewritten:
experiments/69_proxy_target_proper_score/69b/scripts/common.py and
experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts/metrics.py.
Splits are named train, validation (code identifier `val` in common.py) and test.
No rater name and no per-rater item row is ever written by this module.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # small matrices: single thread is ~20x faster than oversubscribed BLAS

import csv
import glob
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm, rankdata

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = HERE.parents[2]
TTJ = REPO.parent / "trustworthy-theorem-judges"
E69B = REPO / "experiments/69_proxy_target_proper_score/69b"
E68 = REPO / "experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026"
E71 = REPO / "experiments/71_reasoning_and_ensemble_proper_score"
E69_RATINGS = REPO / "experiments/69_proxy_target_proper_score/data/cert-judge-data/ttj-exp09-live-sync-2026-11-26/ratings"
for _p in (E69B / "scripts", E68 / "scripts", E71 / "scripts"):
    sys.path.insert(0, str(_p))
import common as C69  # noqa: E402  (experiment 69B join, split, rating loader)
import metrics as M  # noqa: E402  (experiment 68 canonical metrics)
from eval_71a import mix_logit  # noqa: E402  (experiment 71A logarithmic pool)

B_DEFAULT = 2000
SEED = 69
ARANGE6 = np.arange(6, dtype=float)

JUDGES6 = ["api_gpt_4_1", "api_gpt_5_4", "snap_qwen3_8b", "api_gpt_4_1_cot", "H3_astra_native_probs", "h4_codex_astra"]
B69_POOL = ["api_gpt_4_1", "api_gpt_4_1_mini", "api_gpt_5_4", "api_gpt_5_4_mini", "snap_qwen3_8b"]
ENS = "ens_logit_avg_cemap"
CE_MAP_JUDGES = JUDGES6 + ["api_gpt_4_1_mini", "api_gpt_5_4_mini"]
ARMS = [f"{j}:{k}" for j in JUDGES6 for k in ("native", "ce_map")] + [ENS]
PRIMARY_ARMS = [
    "api_gpt_4_1:ce_map", "api_gpt_5_4:ce_map", "snap_qwen3_8b:ce_map", "api_gpt_4_1_cot:ce_map",
    ENS, "H3_astra_native_probs:native", "h4_codex_astra:native",
]
H1_ARMS = ["api_gpt_4_1:ce_map", ENS, "H3_astra_native_probs:native"]
METRICS = ("rps", "ce", "tvd", "spearman", "pearson")
LINEAR = ("rps", "ce")
K_GRID_EMP = [5, 10, 15, 20, 25]
K_GRID_PROJ = [35, 50, 75]
K_FIG_PROJ = [30, 35, 40, 45, 50, 55, 60, 75]
Z975 = 1.959963984540054
Z80 = 0.8416212335729143


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# --------------------------------------------------------------------------- ratings

def rows_snapshot(path: Path) -> list[dict]:
    """Frozen live snapshot (columns rater,item_id,task_folder,candidate_file,score) in the common.py row format."""
    rows = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            if r["rater"] == "A1":
                continue
            rows.append({"item_id": r["item_id"], "candidate_file": r["candidate_file"],
                         "final_score_0_5": str(r["score"]), "rater_id": r["rater"], "source_label": "main"})
    return rows


def rows_n250() -> list[dict]:
    """N=250 committed CSVs, loaded by experiment 69B's own loader."""
    rows = C69.load_rating_rows()
    for r in rows:
        assert r["rater_id"] != "A1"
    return [dict(r) for r in rows]


def rows_n251(ttj_dir: Path | None = None) -> list[dict]:
    """N=251 committed CSVs in trustworthy-theorem-judges experiment 09 (same rule as common.load_rating_rows; A1 excluded)."""
    base = (ttj_dir or TTJ) / "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/ratings"
    rows = []
    for path in sorted(glob.glob(str(base / "*native_main*.csv"))):
        with open(path) as fh:
            for row in csv.DictReader(fh):
                if row.get("source_label") != "main" or row.get("rater_id") == "A1":
                    continue
                if (row.get("final_score_0_5") or "").strip() == "":
                    continue
                rows.append(dict(row))
    return rows


def fetch_live_rows(readme: Path, timeout: int = 30):
    """OPTIONAL live mode: read-only public Google Sheets CSV export of every sheet listed in the experiment 09 README.

    Returns (rows, manifest). Not used in the default run (the frozen snapshot is used so experiments 72, 73 and 74 share data).
    """
    import concurrent.futures
    import datetime
    import io
    import re
    import urllib.request

    text = Path(readme).read_text()
    sheets = []
    for line in text.splitlines():
        m = re.match(r"^\|\s*`([A-Z]\d+)`\s*\|\s*([^|]+?)\s*\|.*?https://docs\.google\.com/spreadsheets/d/([A-Za-z0-9_-]+)/", line)
        if m:
            sheets.append((m.group(1), m.group(3)))
    m = re.search(r"`(T30)`\s*([^(*]+)\*?\*?\s*\(.*?https://docs\.google\.com/spreadsheets/d/([A-Za-z0-9_-]+)/", text)
    if m and all(s[0] != "T30" for s in sheets):
        sheets.append(("T30", m.group(3)))

    def get(item):
        rid, sid = item
        try:
            req = urllib.request.Request(f"https://docs.google.com/spreadsheets/d/{sid}/export?format=csv",
                                         headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")
            return rid, list(csv.DictReader(io.StringIO(raw))), None
        except Exception as exc:  # recorded, never dropped silently
            return rid, [], str(exc)[:80]

    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        res = list(ex.map(get, sheets))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows, man = [], {"fetched_utc": now, "sheets": {}}
    for rid, srows, err in res:
        n = 0
        for r in srows:
            s = (r.get("final_score_0_5") or "").strip()
            if s != "" and rid != "A1":
                rows.append({"item_id": r["item_id"], "candidate_file": r.get("candidate_file", ""),
                             "final_score_0_5": str(int(round(float(s)))), "rater_id": rid, "source_label": "main"})
                n += 1
        man["sheets"][rid] = {"rows": len(srows), "scored": n, "error": err}
    man["total_non_a1"] = len(rows)
    return rows, man


def single_rater_random(rows: list[dict], raters=("T05", "T08"), seed: int = SEED) -> list[dict]:
    """N=100 single rater per item: one of T05/T08 chosen at random per item (seeded)."""
    by_item: dict[str, dict[str, dict]] = {}
    for r in rows:
        if r["rater_id"] in raters:
            by_item.setdefault(r["item_id"], {})[r["rater_id"]] = r
    rng = np.random.default_rng(seed)
    out = []
    for item_id in sorted(by_item):
        pick = raters[int(rng.integers(0, len(raters)))]
        out.append(by_item[item_id][pick])
    return out


def make_cohort_rows(n250: list[dict], n251: list[dict], live: list[dict]) -> dict[str, list[dict]]:
    return {
        "N100_single_random": single_rater_random(n250),
        "N100_single_T05": [r for r in n250 if r["rater_id"] == "T05"],
        "N100_single_T08": [r for r in n250 if r["rater_id"] == "T08"],
        "N200_T05_T08": [r for r in n250 if r["rater_id"] in ("T05", "T08")],
        "N250": n250,
        "N251": n251,
        "N316_live": live,
    }


class Cohort:
    """100 items, 25 tasks, integer ratings per item (rater ids discarded after the join)."""

    def __init__(self, name: str, rows: list[dict]):
        self.name = name
        items = C69.items_from_ratings([dict(r) for r in rows])
        self.n = len(items)
        self.item_ids = [it["item_id"] for it in items]
        self.task = [it["task"] for it in items]
        self.tasks = sorted(set(self.task))
        tp = {t: k for k, t in enumerate(self.tasks)}
        self.tpos = np.array([tp[t] for t in self.task])
        self.split = ["validation" if it["split"] == "val" else it["split"] for it in items]
        self.ratings = [it["ratings"] for it in items]
        self.counts = np.array([M.rating_counts(r) for r in self.ratings])
        self.m = self.counts.sum(1)
        self.phat = self.counts / self.m[:, None]
        self.human_mean = np.array([float(np.mean(r)) for r in self.ratings])
        self.n_ratings = int(self.m.sum())
        self.rater_id_counts = {}
        for r in rows:
            self.rater_id_counts[r["rater_id"]] = self.rater_id_counts.get(r["rater_id"], 0) + 1

    def idx_split(self, name: str) -> np.ndarray:
        return np.array([i for i, s in enumerate(self.split) if s == name])

    def idx_tasks(self, task_names) -> np.ndarray:
        s = set(task_names)
        return np.array([i for i, t in enumerate(self.task) if t in s])

    def histogram_rows(self) -> list[dict]:
        """De-identified per-item histogram of scores 0..5 (no rater id)."""
        return [{"item_id": self.item_ids[i], "task": self.task[i], **{f"n{y}": int(self.counts[i, y]) for y in range(6)}}
                for i in range(self.n)]


# --------------------------------------------------------------------------- forecasts

def norm_probs(P: np.ndarray) -> np.ndarray:
    P = np.clip(np.asarray(P, float), 0.0, None)
    return P / P.sum(axis=1, keepdims=True)


def load_forecasts(item_ids: list[str], ttj_dir: Path | None = None) -> dict[str, np.ndarray]:
    ttj = ttj_dir or TTJ
    raw: dict[str, dict[str, list[float]]] = {}
    for line in (E69B / "results/forecasts_all_measured.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("probs") is not None and r.get("status", "measured") == "measured":
                raw.setdefault(r["judge"], {})[r["item_id"]] = r["probs"]
    for line in (E71 / "results/forecasts_api_gpt_4_1_cot.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("probs") is not None:
                raw.setdefault(r["judge"], {})[r["item_id"]] = r["probs"]
    e27 = glob.glob(str(ttj / "experiments/27_*/results"))[0]
    for name in ("h3_features_trainval_11-24-2026.csv", "h3_features_test_11-24-2026.csv"):
        with open(Path(e27) / name) as fh:
            for r in csv.DictReader(fh):
                if r["item"].startswith("native-heavy"):
                    raw.setdefault("H3_astra_native_probs", {})[r["item"]] = [float(r[f"p{k}"]) for k in range(6)]
    e28 = glob.glob(str(ttj / "experiments/28_*/results/h4_codex_astra_11-26-2026.jsonl"))[0]
    for line in Path(e28).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r["id"].startswith("native-heavy") and r["status"] == "ok":
                raw.setdefault("h4_codex_astra", {})[r["id"]] = r["parsed"]["probs"]
    out = {}
    for j in JUDGES6 + ["api_gpt_4_1_mini", "api_gpt_5_4_mini"]:
        missing = [i for i in item_ids if i not in raw.get(j, {})]
        if missing:
            raise SystemExit(f"judge {j}: {len(missing)} items unmeasured; refusing to drop silently")
        out[j] = norm_probs(np.vstack([raw[j][i] for i in item_ids]))
    return out


# --------------------------------------------------------------------------- fitting

def fit_arms(coh: Cohort, fc: dict[str, np.ndarray], fit_idx) -> tuple[dict[str, np.ndarray], np.ndarray]:
    """All arms and CONST fitted on `fit_idx` items (ratings of this cohort); returns n x 6 matrices for every item."""
    fit_idx = list(fit_idx)
    rl = [coh.ratings[i] for i in fit_idx]
    ev = {j: fc[j] @ ARANGE6 for j in CE_MAP_JUDGES}
    ce = {j: M.fit_ce_ordinal(ev[j][fit_idx], rl)(ev[j]) for j in CE_MAP_JUDGES}
    arms = {}
    for j in JUDGES6:
        arms[f"{j}:native"] = fc[j]
        arms[f"{j}:ce_map"] = ce[j]
    arms[ENS] = mix_logit([ce[j] for j in B69_POOL])
    const = M.fit_const(rl)(np.zeros(coh.n))
    return arms, const


def rating_tables(Q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per-rating RPS and CE tables R[i,y], E[i,y] from the canonical metric functions (single rating y)."""
    n = len(Q)
    R, E = np.empty((n, 6)), np.empty((n, 6))
    for i in range(n):
        for y in range(6):
            R[i, y] = M.rps_item(Q[i], [y])
            E[i, y] = M.ce_item(Q[i], [y])
    return R, E


# --------------------------------------------------------------------------- weighted correlation helpers

def weighted_rank_matrix(x: np.ndarray, W: np.ndarray) -> np.ndarray:
    """Average ranks of x within the multiset where item i appears W[b,i] times (rows b)."""
    u, inv = np.unique(x, return_inverse=True)
    oh = np.zeros((len(x), len(u)))
    oh[np.arange(len(x)), inv] = 1.0
    G = W @ oh
    cum = np.cumsum(G, axis=1) - G
    rg = cum + (G + 1.0) / 2.0
    return rg[:, inv]


def weighted_pearson(a: np.ndarray, b: np.ndarray, W: np.ndarray) -> np.ndarray:
    a = np.broadcast_to(a, W.shape)
    b = np.broadcast_to(b, W.shape)
    sw = W.sum(1)
    ma = (W * a).sum(1) / sw
    mb = (W * b).sum(1) / sw
    da, db = a - ma[:, None], b - mb[:, None]
    num = (W * da * db).sum(1)
    den = np.sqrt((W * da * da).sum(1) * (W * db * db).sum(1))
    with np.errstate(all="ignore"):
        out = num / den
    out[den <= 1e-300] = np.nan
    return out


def rowcorr(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a = a - a.mean(1, keepdims=True)
    b = b - b.mean(1, keepdims=True)
    num = (a * b).sum(1)
    den = np.sqrt((a * a).sum(1) * (b * b).sum(1))
    with np.errstate(all="ignore"):
        out = num / den
    out[den <= 1e-300] = np.nan
    return out


def summ(draws: np.ndarray, point: float) -> dict:
    d = np.asarray(draws, float)
    fin = d[np.isfinite(d)]
    if len(fin) == 0:
        return {"point": point, "lo": float("nan"), "hi": float("nan"), "width": float("nan"), "var": float("nan"), "n_finite": 0}
    lo, hi = np.percentile(fin, [2.5, 97.5])
    return {"point": float(point), "lo": float(lo), "hi": float(hi), "width": float(hi - lo),
            "var": float(np.var(fin, ddof=1)), "n_finite": int(len(fin))}


# --------------------------------------------------------------------------- frames

class Frame:
    """One evaluation frame: out-of-sample forecasts for the evaluated items ('test' = 10 sealed test tasks, 'loto' = 25 folds)."""

    def __init__(self, coh: Cohort, kind: str, Q: dict[str, np.ndarray], C: np.ndarray, idx: np.ndarray):
        self.coh, self.kind, self.idx = coh, kind, np.asarray(idx)
        self.nI = len(self.idx)
        tp = coh.tpos[self.idx]
        uniq = sorted(set(tp.tolist()))
        remap = {t: k for k, t in enumerate(uniq)}
        self.tk = np.array([remap[t] for t in tp])
        self.K = len(uniq)
        sizes = np.bincount(self.tk)
        if len(set(sizes.tolist())) != 1:
            raise ValueError("tasks must have equal item counts for the vectorised bootstrap")
        self.s = int(sizes[0])
        self.W = np.zeros((self.K, self.nI))
        for i, k in enumerate(self.tk):
            self.W[k, i] = 1.0 / sizes[k]
        self.items_by_task = np.array([np.where(self.tk == k)[0] for k in range(self.K)])
        self.phat = coh.phat[self.idx]
        self.m = coh.m[self.idx]
        self.counts = coh.counts[self.idx]
        self.hm = coh.human_mean[self.idx]
        self.Qe = {a: Q[a][self.idx] for a in Q}
        self.Ce = C[self.idx]
        self.tabs = {a: rating_tables(self.Qe[a]) for a in self.Qe}
        self.ctab = rating_tables(self.Ce)
        self.ev = {a: self.Qe[a] @ ARANGE6 for a in self.Qe}
        self._star = None
        self._picks = None

    # ---- observed per-item differences vs CONST
    def tvd_items(self, Q: np.ndarray) -> np.ndarray:
        return 0.5 * np.abs(Q - self.phat).sum(1)

    def dtab(self, arm: str, metric: str) -> np.ndarray:
        i = 0 if metric == "rps" else 1
        return self.tabs[arm][i] - self.ctab[i]

    def d_items(self, arm: str, metric: str) -> np.ndarray:
        if metric in LINEAR:
            return (self.phat * self.dtab(arm, metric)).sum(1)
        return self.tvd_items(self.Qe[arm]) - self.tvd_items(self.Ce)

    def d_tasks(self, arm: str, metric: str) -> np.ndarray:
        return self.W @ self.d_items(arm, metric)

    def point_corr(self, arm: str, kind: str) -> float:
        fn = M.spearman_corr if kind == "spearman" else M.pearson_corr
        return float(fn(self.ev[arm], self.hm))

    def point_corr_items(self, arm: str, kind: str, items) -> float:
        fn = M.spearman_corr if kind == "spearman" else M.pearson_corr
        return float(fn(self.ev[arm][items], self.hm[items]))

    # ---- shared random numbers (common random numbers across arms and metrics)
    def picks(self, B: int, seed: int = SEED) -> np.ndarray:
        if self._picks is None or self._picks.shape[0] != B:
            self._picks = np.random.default_rng(seed).integers(0, self.K, size=(B, self.K))
        return self._picks

    def star(self, B: int, seed: int = SEED) -> np.ndarray:
        """Rater resampling: each item's m_i ratings redrawn with replacement from its own ratings, as phat* (B x nI x 6)."""
        if self._star is None or self._star.shape[0] != B:
            rng = np.random.default_rng([seed, 1])
            st = np.empty((B, self.nI, 6))
            for i in range(self.nI):
                st[:, i, :] = rng.multinomial(int(self.m[i]), self.phat[i], size=B) / self.m[i]
            self._star = st
        return self._star

    def task_counts(self, picks: np.ndarray) -> np.ndarray:
        B = picks.shape[0]
        Wt = np.zeros((B, self.K))
        for k in range(self.K):
            Wt[:, k] = (picks == k).sum(1)
        return Wt[:, self.tk]

    # ---- analysis
    def analyze(self, arms: list[str], B: int = B_DEFAULT, two_stage: bool = True, seed: int = SEED,
                metrics=METRICS) -> dict:
        picks = self.picks(B, seed)
        star = self.star(B, seed) if two_stage else None
        Wi = self.task_counts(picks)
        sel = self.items_by_task[picks].reshape(B, -1)  # (B, K*s) item positions
        out = {}
        y_rank_two = y_rank_only = None
        if two_stage and ("spearman" in metrics):
            ystar = star @ ARANGE6
            y_rank_only = rankdata(ystar, axis=1)
            y_rank_two = rankdata(np.take_along_axis(ystar, sel, 1), axis=1)
        ry_obs = weighted_rank_matrix(self.hm, Wi) if "spearman" in metrics else None
        for arm in arms:
            res = {}
            for metric in metrics:
                if metric in ("rps", "ce", "tvd"):
                    res[metric] = self._linear_like(arm, metric, picks, star, two_stage, B)
                else:
                    res[metric] = self._corr(arm, metric, picks, star, Wi, sel, ry_obs, y_rank_two, y_rank_only, two_stage)
            out[arm] = res
        return out

    def _decomp(self, v_tot, v_w, method, s_w1=None):
        v_w_c = min(v_w, v_tot)
        v_b = max(v_tot - v_w_c, 0.0)
        return {"v_total": float(v_tot), "v_within": float(v_w_c), "v_between": float(v_b),
                "share_within": float(v_w_c / v_tot) if v_tot > 0 else float("nan"),
                "share_between": float(v_b / v_tot) if v_tot > 0 else float("nan"),
                "method": method, "v_within_m1": None if s_w1 is None else float(s_w1)}

    def _linear_like(self, arm, metric, picks, star, two_stage, B):
        dobs = self.d_items(arm, metric)
        dk = self.W @ dobs
        one = summ(dk[picks].mean(1), dk.mean())
        res = {"point": float(dk.mean()), "one": one, "two": None, "rater_only_var": None}
        if metric in LINEAR:
            D = self.dtab(arm, metric)
            # unbiased within-item variance of per-rating differences (items with m>=2); m=1 items use the pooled value
            s2 = np.full(self.nI, np.nan)
            for i in range(self.nI):
                if self.m[i] >= 2:
                    ys = [y for y in range(6) for _ in range(int(self.counts[i, y]))]
                    s2[i] = np.var(D[i, ys], ddof=1)
            pooled = float(np.nanmean(s2)) if np.isfinite(s2).any() else float("nan")
            s2 = np.where(np.isfinite(s2), s2, pooled)
            v_w_obs = float((self.W ** 2 @ (s2 / self.m)).sum() / self.K ** 2)
            s_w1 = float((self.W ** 2 @ s2).sum() / self.K ** 2)
            v_tot = float(np.var(dk, ddof=1) / self.K)
            res["decomp"] = self._decomp(v_tot, v_w_obs, "analytic_law_of_total_variance", s_w1)
        if two_stage:
            if metric in LINEAR:
                vstar = np.einsum("bij,ij->bi", star, self.dtab(arm, metric))
            else:
                vstar = 0.5 * np.abs(self.Qe[arm][None] - star).sum(-1) - 0.5 * np.abs(self.Ce[None] - star).sum(-1)
            tm = vstar @ self.W.T
            res["two"] = summ(np.take_along_axis(tm, picks, 1).mean(1), dk.mean())
            ro = tm.mean(1)
            res["rater_only_var"] = float(np.var(ro, ddof=1))
            if metric not in LINEAR:
                res["decomp"] = self._decomp(one["var"], float(np.var(ro, ddof=1)), "bootstrap_plugin_rater_only")
            res["boot_share_within"] = float(1.0 - one["var"] / res["two"]["var"]) if res["two"]["var"] > 0 else float("nan")
        return res

    def _corr(self, arm, metric, picks, star, Wi, sel, ry_obs, y_rank_two, y_rank_only, two_stage):
        x = self.ev[arm]
        point = self.point_corr(arm, metric)
        if metric == "spearman":
            rx = weighted_rank_matrix(x, Wi)
            one_draws = weighted_pearson(rx, ry_obs, Wi)
        else:
            one_draws = weighted_pearson(x, self.hm, Wi)
        one = summ(one_draws, point)
        res = {"point": point, "one": one, "two": None, "rater_only_var": None}
        if two_stage:
            ystar = star @ ARANGE6
            xs = x[sel]
            if metric == "spearman":
                rxs = rankdata(xs, axis=1)
                two_d = rowcorr(rxs, y_rank_two)
                ro_d = rowcorr(np.broadcast_to(rankdata(x), (len(ystar), len(x))).copy(), y_rank_only)
            else:
                two_d = rowcorr(xs, np.take_along_axis(ystar, sel, 1))
                ro_d = rowcorr(np.broadcast_to(x, (len(ystar), len(x))).copy(), ystar)
            res["two"] = summ(two_d, point)
            res["rater_only_var"] = float(np.nanvar(ro_d, ddof=1))
            res["decomp"] = self._decomp(one["var"], res["rater_only_var"], "bootstrap_plugin_rater_only")
            res["boot_share_within"] = float(1.0 - one["var"] / res["two"]["var"]) if res["two"]["var"] > 0 else float("nan")
        return res

    # ---- task-count subsets
    def subset_corr_draws(self, arm: str, metric: str, subset: np.ndarray, picks: np.ndarray) -> np.ndarray:
        items = self.items_by_task[subset].reshape(-1)
        Wt = np.zeros((picks.shape[0], len(subset)))
        for k in range(len(subset)):
            Wt[:, k] = (picks == k).sum(1)
        Wi = np.repeat(Wt, self.s, axis=1)
        x, y = self.ev[arm][items], self.hm[items]
        if metric == "spearman":
            return weighted_pearson(weighted_rank_matrix(x, Wi), weighted_rank_matrix(y, Wi), Wi)
        return weighted_pearson(x, y, Wi)


def build_frames(coh: Cohort, fc: dict[str, np.ndarray]) -> dict[str, Frame]:
    """'test': arms and CONST fitted on the train tasks (this cohort's ratings), scored on the 10 sealed test tasks.
    'loto': for each of the 25 tasks, arms and CONST fitted on the other 24 tasks, scored on the held-out task."""
    train, test = coh.idx_split("train"), coh.idx_split("test")
    arms, const = fit_arms(coh, fc, train)
    frames = {"test": Frame(coh, "test", arms, const, test)}
    Q = {a: np.zeros((coh.n, 6)) for a in ARMS}
    C = np.zeros((coh.n, 6))
    for k in range(len(coh.tasks)):
        hold = np.where(coh.tpos == k)[0]
        fit = np.where(coh.tpos != k)[0]
        arms_k, const_k = fit_arms(coh, fc, fit)
        for a in ARMS:
            Q[a][hold] = arms_k[a][hold]
        C[hold] = const_k[hold]
    frames["loto"] = Frame(coh, "loto", Q, C, np.arange(coh.n))
    return frames


# --------------------------------------------------------------------------- projections

def width_ratio_m(dec: dict, m_new: float, m_obs: float) -> float:
    """Predicted CI width ratio width(m_new)/width(observed) when only the per-item rater count changes."""
    v_w = dec["v_within"]
    v_b = dec["v_between"]
    v_tot = v_b + v_w
    if dec.get("v_within_m1") is not None:
        v_w_new = dec["v_within_m1"] / m_new
    else:
        v_w_new = v_w * m_obs / m_new
    return float(math.sqrt((v_b + v_w_new) / v_tot)) if v_tot > 0 else float("nan")


def width_floor_ratio(dec: dict) -> float:
    v_tot = dec["v_between"] + dec["v_within"]
    return float(math.sqrt(dec["v_between"] / v_tot)) if v_tot > 0 else float("nan")


# --------------------------------------------------------------------------- task-count scaling and power

def kscale(frame: Frame, arms: list[str], metrics, S: int = 200, B: int = B_DEFAULT, seed: int = SEED,
           corr_arms: list[str] | None = None, S_corr: int | None = None) -> dict:
    """Empirical task-subset curves on the 25 LOTO tasks: for each K, S random subsets of K tasks, one-stage task bootstrap CI each."""
    out: dict = {a: {m: {} for m in metrics} for a in arms}
    dks = {(a, m): frame.d_tasks(a, m) for a in arms for m in ("rps", "ce", "tvd") if m in metrics}
    corr_arms = corr_arms if corr_arms is not None else arms
    S_corr = S_corr or S
    for K in K_GRID_EMP:
        n_sub = 1 if K == frame.K else S
        rng = np.random.default_rng([seed, K])
        subsets = [np.arange(frame.K)] if K == frame.K else [rng.choice(frame.K, size=K, replace=False) for _ in range(n_sub)]
        pk = [np.random.default_rng([seed, K, s]).integers(0, K, size=(B, K)) for s in range(len(subsets))]
        for a in arms:
            for m in metrics:
                if m in ("rps", "ce", "tvd"):
                    dk = dks[(a, m)]
                    lo, hi, pt = [], [], []
                    for sub, p in zip(subsets, pk):
                        v = dk[sub]
                        d = v[p].mean(1)
                        l, h = np.percentile(d, [2.5, 97.5])
                        lo.append(l); hi.append(h); pt.append(v.mean())
                else:
                    if a not in corr_arms:
                        continue
                    lo, hi, pt = [], [], []
                    ns = min(len(subsets), S_corr)
                    for sub, p in zip(subsets[:ns], pk[:ns]):
                        d = frame.subset_corr_draws(a, m, sub, p)
                        d = d[np.isfinite(d)]
                        l, h = np.percentile(d, [2.5, 97.5])
                        lo.append(l); hi.append(h)
                        items = frame.items_by_task[sub].reshape(-1)
                        pt.append(frame.point_corr_items(a, m, items))
                lo, hi = np.array(lo), np.array(hi)
                w = hi - lo
                out[a][m][K] = {"n_subsets": int(len(w)), "mean_width": float(w.mean()), "median_width": float(np.median(w)),
                                "p10_width": float(np.percentile(w, 10)), "p90_width": float(np.percentile(w, 90)),
                                "mean_point": float(np.mean(pt)) if len(pt) else float("nan"),
                                "power_ci_hi_lt0": float((hi < 0).mean())}
    return out


def fit_beta(curve: dict) -> float:
    Ks = np.array(K_GRID_EMP, float)
    w = np.array([curve[K]["mean_width"] for K in K_GRID_EMP])
    return float(np.polyfit(np.log(Ks), np.log(w), 1)[0])


def power_normal(mu: float, se: float) -> float:
    """P(mu_hat + 1.96 se < 0) when mu_hat ~ N(mu, se)."""
    if se <= 0:
        return float(mu < 0)
    return float(norm.cdf(-mu / se - Z975))


def planning_projection(width_k25: float, mu: float, K_list: list[int]) -> list[dict]:
    """Planning projection (NOT measured): width scales as 1/sqrt(K) from the measured 25-task width; normal power."""
    out = []
    for K in K_list:
        w = width_k25 * math.sqrt(25.0 / K)
        se = w / (2 * Z975)
        out.append({"K": K, "width": w, "power": power_normal(mu, se)})
    return out


def k_star_power(width_k25: float, mu: float) -> float:
    """Continuous K needed for 80% power of CI hi < 0 under the 1/sqrt(K) law (inf if the effect is not below 0)."""
    if mu >= 0:
        return float("inf")
    se25 = width_k25 / (2 * Z975)
    return float((Z975 + Z80) ** 2 * se25 ** 2 * 25.0 / mu ** 2)


# --------------------------------------------------------------------------- repeated 5-fold task CV (Formulations 3 and 4)

CV_JUDGES = JUDGES6 + [ENS]


def _cands_for(judge: str, coh: Cohort, fc, ce_maps, pe_maps, const) -> dict[str, np.ndarray]:
    if judge == ENS:
        return {"ens_cemap": mix_logit([ce_maps[j] for j in B69_POOL]), "const": const}
    return {"native": fc[judge], "ce_map": ce_maps[judge], "pearson_map": pe_maps[judge], "const": const}


def _fit_all(coh: Cohort, fc, fit_idx):
    rl = [coh.ratings[i] for i in fit_idx]
    ce_maps, pe_maps = {}, {}
    for j in CE_MAP_JUDGES:
        ev = fc[j] @ ARANGE6
        ce_maps[j] = M.fit_ce_ordinal(ev[fit_idx], rl)(ev)
        if j in JUDGES6:
            pe_maps[j] = M.fit_pearson_gauss(ev[fit_idx], rl)(ev)
    const = M.fit_const(rl)(np.zeros(coh.n))
    return ce_maps, pe_maps, const


def _item_losses(mat: np.ndarray, coh: Cohort) -> dict[str, np.ndarray]:
    return {"rps": np.array([M.rps_item(mat[i], coh.ratings[i]) for i in range(coh.n)]),
            "ce": np.array([M.ce_item(mat[i], coh.ratings[i]) for i in range(coh.n)]),
            "tvd": np.array([M.tvd_item(mat[i], coh.ratings[i]) for i in range(coh.n)])}


def _select(cands: dict, losses: dict, coh: Cohort, task_sel: np.ndarray, objective: str) -> str:
    """Selection among candidates on the tasks in task_sel (equal weight per task). Ties follow experiment 69C."""
    items = np.where(np.isin(coh.tpos, task_sel))[0]
    if objective == "pearson":
        scores = []
        for name, mat in cands.items():
            rho = M.pearson_corr((mat @ ARANGE6)[items], coh.human_mean[items])
            scores.append((-999.0 if np.isnan(rho) else rho, name))
        return max(scores)[1]
    best_name, best_val = None, 1e9
    for name in cands:
        l = losses[name][objective]
        val = float(np.mean([l[coh.tpos == k].mean() for k in task_sel]))
        if val < best_val or (val == best_val and (best_name is None or name < best_name)):
            best_name, best_val = name, val
    return best_name


CV_ARMS = [f"{o}_{f}" for o in ("rps", "ce", "pearson") for f in ("3", "4", "4_20")] + ["const_15"]


def cv_folds(nT: int, r: int, folds: int = 5, seed0: int = SEED):
    """Repeat r: seeded permutation (default_rng(69 + r)) of the tasks into disjoint folds; per outer test fold f the next fold
    is the validation set and the remaining folds are the train set (15 train / 5 validation / 5 test for 25 tasks)."""
    perm = np.random.default_rng(seed0 + r).permutation(nT)
    fold_tasks = perm.reshape(folds, nT // folds)
    out = []
    for f in range(folds):
        test = fold_tasks[f]
        val = fold_tasks[(f + 1) % folds]
        train = np.concatenate([fold_tasks[g] for g in range(folds) if g not in (f, (f + 1) % folds)])
        out.append((train, val, test))
    return out


def cv_run(coh: Cohort, fc, R: int = 5, folds: int = 5, seed0: int = SEED) -> dict:
    """R repeats x 5 folds. Per outer test fold (5 tasks): 5 tasks validation (next fold), 15 train.
    Formulation 4 fits and selects on the 15 train tasks (4_20: fits and selects on all 20 non-test tasks);
    Formulation 3 fits on the 15 train tasks and selects on the 5 validation tasks."""
    nT = len(coh.tasks)
    out_loss = {j: {a: {m: np.full((R, nT), np.nan) for m in ("rps", "ce", "tvd")} for a in CV_ARMS} for j in CV_JUDGES}
    chosen = {j: {a: {} for a in CV_ARMS} for j in CV_JUDGES}
    for r in range(R):
        for f, (train, val, test) in enumerate(cv_folds(nT, r, folds, seed0)):
            nonte = np.concatenate([train, val])
            fits = {}
            for tag, tset in (("15", train), ("20", nonte)):
                fit_idx = np.where(np.isin(coh.tpos, tset))[0]
                fits[tag] = _fit_all(coh, fc, fit_idx)
            for j in CV_JUDGES:
                cand = {tag: _cands_for(j, coh, fc, fits[tag][0], fits[tag][1], fits[tag][2]) for tag in fits}
                loss = {tag: {n: _item_losses(mat, coh) for n, mat in cand[tag].items()} for tag in cand}
                for obj in ("rps", "ce", "pearson"):
                    picks = {
                        f"{obj}_3": ("15", _select(cand["15"], loss["15"], coh, val, obj)),
                        f"{obj}_4": ("15", _select(cand["15"], loss["15"], coh, train, obj)),
                        f"{obj}_4_20": ("20", _select(cand["20"], loss["20"], coh, nonte, obj)),
                    }
                    for arm, (tag, name) in picks.items():
                        chosen[j][arm][name] = chosen[j][arm].get(name, 0) + 1
                        for m in ("rps", "ce", "tvd"):
                            for t in test:
                                out_loss[j][arm][m][r, t] = loss[tag][name][m][coh.tpos == t].mean()
                for m in ("rps", "ce", "tvd"):
                    for t in test:
                        out_loss[j]["const_15"][m][r, t] = loss["15"]["const"][m][coh.tpos == t].mean()
                chosen[j]["const_15"]["const"] = chosen[j]["const_15"].get("const", 0) + 1
    return {"loss": out_loss, "chosen": chosen}


def boot_pair(a: np.ndarray, b: np.ndarray, B: int = B_DEFAULT, seed: int = SEED) -> dict:
    diff = np.asarray(a, float) - np.asarray(b, float)
    d = diff[np.random.default_rng(seed).integers(0, len(diff), size=(B, len(diff)))].mean(1)
    lo, hi = np.percentile(d, [2.5, 97.5])
    mean = float(diff.mean())
    verdict = "first_beats" if (mean < 0 and hi < 0) else ("second_beats" if (mean > 0 and lo > 0) else "tie")
    return {"diff": mean, "lo": float(lo), "hi": float(hi), "verdict": verdict}


CV_COMPARISONS = [
    ("rps_3_minus_rps_4", "rps_3", "rps_4"),
    ("rps_3_minus_rps_4_20", "rps_3", "rps_4_20"),
    ("ce_3_minus_ce_4", "ce_3", "ce_4"),
    ("rps_3_minus_pearson_3", "rps_3", "pearson_3"),
    ("rps_4_minus_pearson_4", "rps_4", "pearson_4"),
    ("rps_4_20_minus_pearson_4_20", "rps_4_20", "pearson_4_20"),
    ("rps_3_minus_const_15", "rps_3", "const_15"),
    ("rps_4_minus_const_15", "rps_4", "const_15"),
]


def cv_summarize(cv: dict, B: int = B_DEFAULT, seed: int = SEED) -> dict:
    """Average the R repeats per task, then paired 25-task bootstrap differences (per judge and pooled over judges)."""
    loss = cv["loss"]
    per_task = {j: {a: {m: np.nanmean(loss[j][a][m], axis=0) for m in ("rps", "ce", "tvd")} for a in CV_ARMS} for j in CV_JUDGES}
    pooled = {a: {m: np.mean([per_task[j][a][m] for j in CV_JUDGES], axis=0) for m in ("rps", "ce", "tvd")} for a in CV_ARMS}
    out = {"per_judge": {}, "pooled": {}, "selection_counts": cv["chosen"]}
    for name, a, b in CV_COMPARISONS:
        metric_list = ("rps", "ce", "tvd") if name != "ce_3_minus_ce_4" else ("ce", "rps", "tvd")
        out["pooled"][name] = {m: boot_pair(pooled[a][m], pooled[b][m], B, seed) for m in metric_list}
        out["pooled"][name]["mean_test_first"] = {m: float(pooled[a][m].mean()) for m in metric_list}
        out["pooled"][name]["mean_test_second"] = {m: float(pooled[b][m].mean()) for m in metric_list}
        for j in CV_JUDGES:
            out["per_judge"].setdefault(j, {})[name] = {m: boot_pair(per_task[j][a][m], per_task[j][b][m], B, seed) for m in metric_list}
    return out
