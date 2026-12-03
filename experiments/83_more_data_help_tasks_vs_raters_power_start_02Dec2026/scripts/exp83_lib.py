#!/usr/bin/env python3
"""Experiment 83 library (12-02-2026): loss tables, frames, task bootstraps, K-curve, rater curve, variance components.

Deterministic CPU code, no model call. Data loaders, splits, fitters and metrics are imported from Exp 72
(scripts/run_exp72.py, which itself imports Exp 69B common.py and Exp 68 metrics.py); nothing is rewritten.
No rater name or rater id is read or written by this module (ratings come from Exp 72's de-identified histograms).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = HERE.parents[2]
E72 = REPO / "experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026"
sys.path.insert(0, str(E72 / "scripts"))
import run_exp72 as X72  # noqa: E402

M = X72.M
C69 = X72.C
SEED = 83
B = 2000
Z975 = 1.959963984540054
Z80 = 0.8416212335729143
HIST = {"N251": E72 / "results/ratings_item_hist_N251.csv", "N316": E72 / "results/ratings_item_hist_N_live.csv"}
VARIANTS = ("raw", "ce_map", "pearson_map")
NAMED = {"ref_gpt41_cemap": ("api_gpt_4_1", "ce_map"), "best_frontier": ("h4_agy_argon", "raw"),
         "lev_cemap": ("edit_similarity_levenshtein", "ce_map")}
SECONDARY_K = {"h4_codex_astra_raw": ("h4_codex_astra", "raw"), "H3_astra_raw": ("H3_astra_native_probs", "raw")}
RULE_ARMS = ("ref_gpt41_cemap", "best_frontier")
EFFECT_CJ = 0.0029


def load_data(name: str) -> "X72.Data":
    return X72.Data(X72.items_from_hist(HIST[name]), name)


_ENTRIES_BY_IDS: dict[tuple[str, ...], dict] = {}


def load_entries(data) -> dict:
    key = tuple(data.ids)
    if key not in _ENTRIES_BY_IDS:
        a, _ = X72.load_panel_a(data)
        b, _ = X72.load_panel_b(data, X72.TTJ_DEFAULT)
        _ENTRIES_BY_IDS[key] = {**a, **b}
    return _ENTRIES_BY_IDS[key]


# ------------------------------------------------------------------ loss tables
def norm_rows(Q: np.ndarray) -> np.ndarray:
    return np.vstack([M.validate_probs(q) for q in Q])


def rating_tables(Q: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per-rating loss tables: R[i, y] = RPS of forecast i against the single rating y, E[i, y] = CE (nats)."""
    Qn = norm_rows(Q)
    cum = np.cumsum(Qn, axis=1)[:, :5]
    ind = (np.arange(5)[None, :] >= np.arange(6)[:, None]).astype(float)  # (6 ratings, 5 thresholds)
    R = ((cum[:, None, :] - ind[None, :, :]) ** 2).mean(-1)
    E = -np.log(np.maximum(Qn, M.DEFAULT_CE_FLOOR))
    return R, E


def counts_of(rl: list[list[int]]) -> np.ndarray:
    return np.array([M.rating_counts(r) for r in rl], dtype=float)


def item_diffs(Q: np.ndarray, Cq: np.ndarray, counts: np.ndarray) -> dict[str, np.ndarray]:
    """Per-item judge-minus-CONST differences for rps, ce (mean per-rating loss) and tvd (vs empirical distribution)."""
    m = counts.sum(1)
    ph = counts / m[:, None]
    Rq, Eq = rating_tables(Q)
    Rc, Ec = rating_tables(Cq)
    return {"rps": (ph * (Rq - Rc)).sum(1), "ce": (ph * (Eq - Ec)).sum(1),
            "tvd": 0.5 * np.abs(norm_rows(Q) - ph).sum(1) - 0.5 * np.abs(norm_rows(Cq) - ph).sum(1)}


def item_losses(Q: np.ndarray, counts: np.ndarray) -> dict[str, np.ndarray]:
    m = counts.sum(1)
    ph = counts / m[:, None]
    Rq, Eq = rating_tables(Q)
    return {"rps": (ph * Rq).sum(1), "ce": (ph * Eq).sum(1), "tvd": 0.5 * np.abs(norm_rows(Q) - ph).sum(1)}


# ------------------------------------------------------------------ frames (forecast matrices)
def loto_mats(entry: dict, data, rl: list[list[int]] | None = None, variants=VARIANTS) -> dict[str, np.ndarray]:
    """LOTO25: maps and CONST fitted on the other 24 tasks (same as run_exp72.loto_eval) on rating lists `rl`."""
    rl = data.rl if rl is None else rl
    probs, scalar = entry["probs"], entry["scalar_fit"]
    out = {"const": np.zeros_like(probs)}
    if "ce_map" in variants:
        out["ce_map"] = np.zeros_like(probs)
    if "pearson_map" in variants:
        out["pearson_map"] = np.zeros_like(probs)
    for t in data.all_tasks:
        te = np.where(data.t_arr == t)[0]
        tr = np.where(data.t_arr != t)[0]
        trl = [rl[i] for i in tr]
        out["const"][te] = M.fit_const(trl)(scalar[te])
        if "ce_map" in variants:
            out["ce_map"][te] = M.fit_ce_ordinal(scalar[tr], trl)(scalar[te])
        if "pearson_map" in variants:
            out["pearson_map"][te] = M.fit_pearson_gauss(scalar[tr], trl)(scalar[te])
    if "raw" in variants:
        out["raw"] = probs
    return out


def test_mats(entry: dict, data, rl: list[list[int]] | None = None, variants=VARIANTS) -> dict[str, np.ndarray]:
    rl = data.rl if rl is None else rl
    probs, scalar = entry["probs"], entry["scalar_fit"]
    tr = data.idx("train")
    trl = [rl[i] for i in tr]
    out = {"const": M.fit_const(trl)(np.zeros(data.n))}
    if "ce_map" in variants:
        out["ce_map"] = M.fit_ce_ordinal(scalar[tr], trl)(scalar)
    if "pearson_map" in variants:
        out["pearson_map"] = M.fit_pearson_gauss(scalar[tr], trl)(scalar)
    if "raw" in variants:
        out["raw"] = probs
    return out


def frame_index(data, frame: str) -> tuple[np.ndarray, list[str]]:
    if frame == "loto":
        return np.arange(data.n), list(data.all_tasks)
    return data.idx("test"), list(data.test_tasks)


def task_means(vals: np.ndarray, tasks_of_items: np.ndarray, task_list: list[str]) -> np.ndarray:
    return np.array([vals[tasks_of_items == t].mean() for t in task_list])


# ------------------------------------------------------------------ bootstrap helpers
def picks(K: int, B_: int = B, seed: int = SEED) -> np.ndarray:
    return np.random.default_rng(seed).integers(0, K, size=(B_, K))


def ci_from(draws: np.ndarray) -> tuple[float, float]:
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return float(lo), float(hi)


def boot_ci(d: np.ndarray, P: np.ndarray) -> dict:
    dr = d[P].mean(1)
    lo, hi = ci_from(dr)
    return {"point": float(d.mean()), "lo": lo, "hi": hi, "width": hi - lo}


def verdict(b: dict) -> str:
    if b["hi"] < 0:
        return "beats"
    if b["lo"] > 0:
        return "loses"
    return "tie"


def width_rows(V: np.ndarray, q=(2.5, 97.5)) -> np.ndarray:
    """V: (..., n_draws) -> percentile-interval width along the last axis."""
    lo, hi = np.percentile(V, q, axis=-1)
    return hi - lo


# ------------------------------------------------------------------ (b) K-curve
def k_curve(d: np.ndarray, Ks=(5, 10, 15, 20, 25), S: int = 2000, inner: int = 1000, seed: int = SEED) -> dict:
    """Mean and median 95% task-bootstrap CI width of the mean of d over random K-subsets (without replacement)."""
    rng = np.random.default_rng([seed, 2])
    N = len(d)
    out = {}
    for K in Ks:
        subs = np.argsort(rng.random((S, N)), axis=1)[:, :K]
        P = rng.integers(0, K, size=(inner, K))
        vals = d[subs]  # (S, K)
        means = vals[:, P].mean(-1)  # (S, inner)
        w = width_rows(means)
        out[K] = {"mean_width": float(w.mean()), "median_width": float(np.median(w)),
                  "p10": float(np.percentile(w, 10)), "p90": float(np.percentile(w, 90))}
    return out


def fit_b(Ks, widths) -> tuple[float, float]:
    b, loga = np.polyfit(np.log(np.asarray(Ks, float)), np.log(np.asarray(widths, float)), 1)
    return float(b), float(np.exp(loga))


def k_curve_b_interval(d: np.ndarray, Ks=(5, 10, 15, 20, 25), R: int = 400, S: int = 200, inner: int = 500,
                       seed: int = SEED) -> dict:
    """Outer bootstrap of the 25 tasks (replicate populations), curve rebuilt in each; percentile interval of b."""
    rng = np.random.default_rng([seed, 3])
    N = len(d)
    bs = np.empty(R)
    Pk = {K: rng.integers(0, K, size=(inner, K)) for K in Ks}
    for r in range(R):
        pop = d[rng.integers(0, N, size=N)]
        ws = []
        for K in Ks:
            subs = np.argsort(rng.random((S, N)), axis=1)[:, :K]
            means = pop[subs][:, Pk[K]].mean(-1)
            ws.append(width_rows(means).mean())
        bs[r] = fit_b(Ks, ws)[0] if all(w > 0 for w in ws) else np.nan
    fin = bs[np.isfinite(bs)]
    lo, hi = ci_from(fin) if len(fin) else (float("nan"), float("nan"))
    return {"b_lo": lo, "b_hi": hi, "b_median": float(np.median(fin)) if len(fin) else float("nan"),
            "R": R, "S": S, "inner": inner, "n_finite": int(len(fin))}


# ------------------------------------------------------------------ (c) rater subsampling
def subsample(rl: list[list[int]], r: int, rng: np.random.Generator) -> list[list[int]]:
    out = []
    for x in rl:
        k = min(r, len(x))
        idx = rng.choice(len(x), size=k, replace=False)
        out.append(sorted(int(x[i]) for i in idx))
    return out


# ------------------------------------------------------------------ (d) variance components
def per_rating_D(Q: np.ndarray, Cq: np.ndarray, metric: str = "rps") -> np.ndarray:
    Rq, Eq = rating_tables(Q)
    Rc, Ec = rating_tables(Cq)
    return (Rq - Rc) if metric == "rps" else (Eq - Ec)


def var_components(D: np.ndarray, counts: np.ndarray, tk: np.ndarray) -> dict:
    """Balanced (4 files per task) method-of-moments split of the per-rating difference D[i, y] weighted by counts.

    sigma2_R: pooled unbiased within-file variance of per-rating differences;
    sigma2_F: mean within-task variance of file means minus sigma2_R * mean(1/m);
    sigma2_T: variance of task means minus mean within-task variance of file means / f.
    Also the Exp 74 share: 1 - V_within_rater / V_total.
    """
    m = counts.sum(1)
    dbar = (counts * D).sum(1) / m
    s2 = np.array([((counts[i] * (D[i] - dbar[i]) ** 2).sum() / (m[i] - 1)) if m[i] >= 2 else np.nan for i in range(len(m))])
    if np.isnan(s2).any():
        s2 = np.where(np.isnan(s2), np.nanmean(s2), s2)
    tasks = np.unique(tk)
    K = len(tasks)
    f = int(np.bincount(tk).max())
    tmeans = np.array([dbar[tk == t].mean() for t in tasks])
    vF = np.array([np.var(dbar[tk == t], ddof=1) for t in tasks])
    sR = float(np.mean(s2))
    sF_raw = float(vF.mean() - sR * np.mean(1.0 / m))
    sT_raw = float(np.var(tmeans, ddof=1) - vF.mean() / f)
    v_total = float(np.var(tmeans, ddof=1) / K)
    v_within = float(sum((s2[tk == t] / m[tk == t]).sum() / f ** 2 for t in tasks) / K ** 2)
    return {"sigma2_R": sR, "sigma2_F": max(sF_raw, 0.0), "sigma2_T": max(sT_raw, 0.0), "sigma2_F_raw": sF_raw,
            "sigma2_T_raw": sT_raw, "v_total": v_total, "v_within_rater": v_within,
            "share_between_exp74": 1.0 - v_within / v_total if v_total > 0 else float("nan"),
            "mean_inv_m": float(np.mean(1.0 / m)), "f": f, "K": K, "mean_d": float(tmeans.mean())}


def var_components_boot(D, counts, tk, B_: int = B, seed: int = SEED) -> dict:
    rng = np.random.default_rng([seed, 4])
    tasks = np.unique(tk)
    K = len(tasks)
    items_by = [np.where(tk == t)[0] for t in tasks]
    keys = ("sigma2_R", "sigma2_F", "sigma2_T", "share_between_exp74")
    acc = {k: [] for k in keys}
    for _ in range(B_):
        pk = rng.integers(0, K, size=K)
        idx = np.concatenate([items_by[p] for p in pk])
        tk2 = np.repeat(np.arange(K), [len(items_by[p]) for p in pk])
        vc = var_components(D[idx], counts[idx], tk2)
        for k in keys:
            acc[k].append(vc[k])
    out_boot = {}
    for k, v in acc.items():
        arr = np.asarray(v, dtype=float)
        fin = arr[np.isfinite(arr)]
        lo, hi = ci_from(fin) if len(fin) else (float("nan"), float("nan"))
        out_boot[k] = {"lo": lo, "hi": hi, "n_finite": int(len(fin))}
    return out_boot


def design_sd1(vc: dict, f: int, r: float) -> float:
    return float(np.sqrt(vc["sigma2_T"] + vc["sigma2_F"] / f + vc["sigma2_R"] / (f * r)))


def mde(vc: dict, K: int, f: int, r: float) -> float:
    return (Z975 + Z80) * design_sd1(vc, f, r) / np.sqrt(K)


def k_needed(vc: dict, effect: float, f: int, r: float, power: bool = True) -> int:
    z = (Z975 + Z80) if power else Z975
    return int(np.ceil((z * design_sd1(vc, f, r) / abs(effect)) ** 2))
