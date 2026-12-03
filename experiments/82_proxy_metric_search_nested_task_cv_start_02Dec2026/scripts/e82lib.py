#!/usr/bin/env python3
"""Exp 82 (12-02-2026) library: data loading, calibration maps, vectorized proper scores, folds, bootstrap, decision rule.

Deterministic CPU code, no model call. Proper-score definitions and the ce_map / pearson_map / CONST fitters are the
Exp 68 metrics.py functions (imported); the vectorized losses below are checked against them in tests/test_e82.py.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, stats

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
sys.path.insert(0, str(REPO / "experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts"))
sys.path.insert(0, str(REPO / "experiments/69_proxy_target_proper_score/69b/scripts"))
import metrics as M  # noqa: E402
import common as C  # noqa: E402

HIST = REPO / "experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N_live.csv"
FEATURES = EXP / "results/features.csv"
CANDS = EXP / "results/candidates.json"
R_OUTER, K_OUTER, K_INNER = 20, 5, 5
B = 10000
IND = (np.arange(5)[None, :] >= np.arange(6)[:, None]).astype(float)  # IND[y, k] = 1{k >= y}


# ------------------------------------------------------------------ data
class Data:
    def __init__(self, counts: np.ndarray | None = None):
        feat = list(csv.DictReader(FEATURES.open(newline="")))
        feat.sort(key=lambda r: r["item_id"])
        self.ids = [r["item_id"] for r in feat]
        self.tasks = np.asarray([r["task"] for r in feat])
        self.split = np.asarray([r["split"] for r in feat])
        self.cols = {k: np.asarray([float(r[k]) for r in feat]) for k in feat[0] if k not in ("item_id", "task", "split") and "__p" not in k}
        judges = sorted({k.split("__p")[0] for k in feat[0] if "__p" in k})
        self.probs = {j: np.asarray([[float(r[f"{j}__p{q}"]) for q in range(6)] for r in feat]) for j in judges}
        if counts is None:
            h = {r["item_id"]: r for r in csv.DictReader(HIST.open(newline=""))}
            counts = np.asarray([[int(h[i][f"c{q}"]) for q in range(6)] for i in self.ids], dtype=float)
            for i in self.ids:
                if C.SPLIT[h[i]["task"]] != {"train": "train", "validation": "val", "test": "test"}[h[i]["split"]]:
                    raise ValueError("split mismatch")
        self.C = counts
        self.rl = [[q for q in range(6) for _ in range(int(c[q]))] for c in counts]
        self.human05 = (counts @ np.arange(6)) / counts.sum(1)
        self.n = len(self.ids)
        self.all_tasks = sorted(set(self.tasks.tolist()))
        self.task_items = {t: np.where(self.tasks == t)[0] for t in self.all_tasks}
        self.test_tasks = sorted(t for t in self.all_tasks if C.SPLIT[t] == "test")
        self.train_tasks = sorted(t for t in self.all_tasks if C.SPLIT[t] == "train")
        self.nontest_tasks = sorted(t for t in self.all_tasks if C.SPLIT[t] != "test")

    def items_of(self, tasks) -> np.ndarray:
        return np.sort(np.concatenate([self.task_items[t] for t in tasks]))


def load_candidates() -> list[dict]:
    return json.loads(CANDS.read_text())["candidates"]


# ------------------------------------------------------------------ vectorized proper scores (checked against metrics.py)
def losses(q: np.ndarray, Cn: np.ndarray) -> dict[str, np.ndarray]:
    """Per-item RPS, CE (floor 1e-12), TVD for forecasts q (m,6) and rating counts Cn (m,6)."""
    q = np.clip(q, 0.0, None)
    q = q / q.sum(1, keepdims=True)
    n = Cn.sum(1)
    Q = np.cumsum(q, axis=1)[:, :5]
    D = ((Q[:, None, :] - IND[None, :, :]) ** 2).mean(2)  # (m, 6): loss if the rating were y
    rps = (Cn * D).sum(1) / n
    ce = -(Cn * np.log(np.maximum(q, M.DEFAULT_CE_FLOOR))).sum(1) / n
    tvd = 0.5 * np.abs(q - Cn / n[:, None]).sum(1)
    return {"rps": rps, "ce": ce, "tvd": tvd}


def per_task(v: np.ndarray, tasks: np.ndarray, wanted: list[str]) -> np.ndarray:
    return np.asarray([float(v[tasks == t].mean()) for t in wanted])


# ------------------------------------------------------------------ maps (all fitted on training items only)
def discretize_gauss(mu: np.ndarray, sd: float, eps: float = 1e-3) -> np.ndarray:
    """Same discretization as metrics.fit_pearson_gauss."""
    edges = np.arange(-0.5, 6.0, 1.0)
    cdf = stats.norm.cdf((edges[None, :] - np.asarray(mu, dtype=float)[:, None]) / sd)
    p = np.diff(cdf, axis=1)
    p[:, 0] += cdf[:, 0]
    p[:, -1] += 1.0 - cdf[:, -1]
    return M._smooth_rows(p, eps=eps)


def fit_iso(s_tr: np.ndarray, rl_tr: list) -> callable:
    from sklearn.isotonic import IsotonicRegression
    xs = np.repeat(s_tr, [len(r) for r in rl_tr])
    ys = np.concatenate([np.asarray(r, dtype=float) for r in rl_tr])
    rho = M.spearman_corr(xs, ys)
    inc = not (math.isfinite(rho) and rho < 0)
    iso = IsotonicRegression(increasing=inc, out_of_bounds="clip").fit(xs, ys)
    sd = max(float(np.std(ys - iso.predict(xs))), 0.3)
    return lambda x: discretize_gauss(iso.predict(np.asarray(x, dtype=float)), sd)


def fit_temp(p_tr: np.ndarray, C_tr: np.ndarray, const_q: np.ndarray) -> callable:
    """p proportional to p_native^(1/T), mixed with the training CONST (weight w); T in [0.05, 20], w in [0, 1]; min training CE."""
    lp_tr = np.log(np.maximum(p_tr, 1e-12))

    def make(lp, logT, w):
        z = lp / math.exp(logT)
        z = z - z.max(1, keepdims=True)
        pt = np.exp(z)
        pt /= pt.sum(1, keepdims=True)
        return (1.0 - w) * pt + w * const_q[None, :]

    def nll(v):
        q = make(lp_tr, v[0], v[1])
        return float(-(C_tr * np.log(np.maximum(q, 1e-12))).sum() / C_tr.sum())

    best = None
    for w0 in (0.05, 0.3):
        o = optimize.minimize(nll, np.array([0.0, w0]), method="L-BFGS-B", bounds=[(math.log(0.05), math.log(20.0)), (0.0, 1.0)])
        if best is None or o.fun < best.fun:
            best = o
    logT, w = float(best.x[0]), float(best.x[1])
    return lambda p: make(np.log(np.maximum(p, 1e-12)), logT, w)


def fit_ce_multi(X_tr: np.ndarray, rl_tr: list, l2: float = 1e-2, eps: float = 1e-3) -> callable:
    """Multivariate cumulative-logit P(H<=k|x) = sigmoid(theta_k - x.beta) on training-standardized features (L2 on beta)."""
    mu = X_tr.mean(0)
    sdv = X_tr.std(0)
    sdv[sdv == 0] = 1.0
    Z = (X_tr - mu) / sdv
    Cm = np.array([M.rating_counts(r) for r in rl_tr], dtype=float)
    d = Z.shape[1]

    def unpack(w):
        th = np.cumsum(np.concatenate([[w[0]], np.exp(np.clip(w[1:5], -20.0, 20.0))]))
        return th, w[5:]

    def probs_of(th, b, Zx):
        z = np.clip(th[None, :] - (Zx @ b)[:, None], -40.0, 40.0)
        cum = 1.0 / (1.0 + np.exp(-z))
        full = np.concatenate([np.zeros((len(Zx), 1)), cum, np.ones((len(Zx), 1))], axis=1)
        return np.diff(full, axis=1)

    def nll(w):
        th, b = unpack(w)
        p = np.clip(probs_of(th, b, Z), 1e-9, 1.0)
        return float(-(Cm * np.log(p)).sum() / Cm.sum() + l2 * float(b @ b))

    marg = Cm.sum(0) / Cm.sum()
    cm = np.clip(np.cumsum(marg)[:5], 1e-3, 1 - 1e-3)
    th0 = np.log(cm / (1 - cm))
    w0 = np.concatenate([[th0[0]], np.log(np.maximum(np.diff(th0), 1e-3)), np.zeros(d)])
    opt = optimize.minimize(nll, w0, method="L-BFGS-B")
    th, b = unpack(opt.x)
    return lambda Xx: M._smooth_rows(probs_of(th, b, (np.asarray(Xx, dtype=float) - mu) / sdv), eps=eps)


def simplex_rps_weights(F: list[np.ndarray], Cn: np.ndarray) -> np.ndarray:
    """Mixture weights on the simplex minimizing mean per-item RPS of sum_j w_j F_j."""
    m = len(F)

    def obj(w):
        q = sum(wi * f for wi, f in zip(w, F))
        return float(losses(q, Cn)["rps"].mean())

    o = optimize.minimize(obj, np.full(m, 1.0 / m), method="SLSQP", bounds=[(0.0, 1.0)] * m,
                          constraints=[{"type": "eq", "fun": lambda w: float(np.sum(w) - 1.0)}])
    w = np.clip(o.x, 0.0, None)
    return w / w.sum()


class Fitter:
    """fit(cand, train_idx) -> predictor over item indices. Uses only rows train_idx of the ratings."""

    def __init__(self, data: Data, cols: dict | None = None, probs: dict | None = None):
        self.d = data
        self.cols = data.cols if cols is None else cols
        self.probs = data.probs if probs is None else probs

    def _scalar(self, cand) -> np.ndarray:
        return self.cols[cand["name"].split("|")[0]]

    def fit(self, cand: dict, tr: np.ndarray):
        d = self.d
        rl_tr = [d.rl[i] for i in tr]
        kind, mp = cand["kind"], cand["map"]
        if kind == "scalar":
            s = self._scalar(cand)
            f = {"ce_map": M.fit_ce_ordinal, "pearson_map": M.fit_pearson_gauss, "iso_map": fit_iso}[mp](s[tr], rl_tr)
            return lambda idx: f(s[idx])
        if kind == "probs":
            p = self.probs[cand["inputs"][0]]
            if mp == "raw":
                return lambda idx: p[idx]
            const_q = M.fit_const(rl_tr)([0.0])[0]
            f = fit_temp(p[tr], d.C[tr], const_q)
            return lambda idx: f(p[idx])
        if kind == "multi":
            Xm = np.column_stack([self.cols[c] for c in cand["inputs"]])
            f = fit_ce_multi(Xm[tr], rl_tr)
            return lambda idx: f(Xm[idx])
        if kind in ("ens_uniform", "ens_simplex"):
            js = cand["inputs"]
            fs = [M.fit_ce_ordinal(self.cols[j][tr], rl_tr) for j in js]
            if kind == "ens_uniform":
                w = np.full(len(js), 1.0 / len(js))
            else:  # inner out-of-fold ce_map forecasts on the training tasks only (5 folds, round-robin over sorted training tasks)
                ttasks = sorted(set(d.tasks[tr].tolist()))
                fold_of = {t: i % 5 for i, t in enumerate(ttasks)}
                ftr = np.asarray([fold_of[t] for t in d.tasks[tr]])
                oof = [np.zeros((len(tr), 6)) for _ in js]
                for k in range(5):
                    a, b = tr[ftr != k], np.where(ftr == k)[0]
                    if len(b) == 0:
                        continue
                    rl_a = [d.rl[i] for i in a]
                    for jj, j in enumerate(js):
                        oof[jj][b] = M.fit_ce_ordinal(self.cols[j][a], rl_a)(self.cols[j][tr[b]])
                w = simplex_rps_weights(oof, d.C[tr])
            return lambda idx: sum(wi * f(self.cols[j][idx]) for wi, f, j in zip(w, fs, js))
        raise ValueError(kind)


# ------------------------------------------------------------------ folds
def outer_partitions(all_tasks: list[str]) -> list[list[list[str]]]:
    out = []
    for r in range(R_OUTER):
        perm = np.random.default_rng(8200 + r).permutation(np.asarray(sorted(all_tasks))).tolist()
        out.append([sorted(perm[5 * k: 5 * k + 5]) for k in range(K_OUTER)])
    return out


def inner_partition(train_tasks: list[str], r: int, k: int) -> list[list[str]]:
    perm = np.random.default_rng(9000 + 100 * r + k).permutation(np.asarray(sorted(train_tasks))).tolist()
    sz = len(perm) // K_INNER
    return [sorted(perm[sz * j: sz * j + sz]) for j in range(K_INNER)]


def sealed_partitions(nontest: list[str]) -> list[list[list[str]]]:
    out = []
    for r in range(R_OUTER):
        perm = np.random.default_rng(8300 + r).permutation(np.asarray(sorted(nontest))).tolist()
        out.append([sorted(perm[3 * j: 3 * j + 3]) for j in range(5)])
    return out


def cv_criterion(fitter: Fitter, cand: dict, folds: list[list[str]], pool_tasks: list[str]) -> float:
    """Mean over the inner-test tasks of per-task mean RPS (equal task weight), pooled over folds."""
    d = fitter.d
    vals = []
    for ft in folds:
        te = d.items_of(ft)
        tr = d.items_of([t for t in pool_tasks if t not in ft])
        q = fitter.fit(cand, tr)(te)
        L = losses(q, d.C[te])["rps"]
        vals.extend(per_task(L, d.tasks[te], ft).tolist())
    return float(np.mean(vals))


# ------------------------------------------------------------------ bootstrap and decision
def boot_draws(n_tasks: int) -> np.ndarray:
    return np.random.default_rng(82).integers(0, n_tasks, size=(B, n_tasks))


def ci(vec: np.ndarray, draws: np.ndarray) -> dict:
    bm = vec[draws].mean(1)
    return {"mean": float(vec.mean()), "lo": float(np.percentile(bm, 2.5)), "hi": float(np.percentile(bm, 97.5))}


def diff_block(A: dict, Bv: dict, draws: np.ndarray) -> dict:
    return {k: ci(A[k] - Bv[k], draws) for k in ("rps", "ce", "tvd")}


def beats(block: dict) -> bool:
    """Decision clause: dRPS mean < 0 and CI hi < 0; mean dCE < 0 and mean dTVD < 0."""
    return bool(block["rps"]["mean"] < 0 and block["rps"]["hi"] < 0 and block["ce"]["mean"] < 0 and block["tvd"]["mean"] < 0)


def verdict(n1: bool, n2: bool, s1: bool, s2: bool, f1: bool, missing: bool = False) -> tuple[str, list[str]]:
    if missing:
        return "INCONCLUSIVE", ["required input missing"]
    if f1:
        return "REFUTED", ["F1 holds"]
    failed = [nm for nm, ok in (("N1", n1), ("N2", n2), ("S1", s1), ("S2", s2)) if not ok]
    return ("SUPPORTED", []) if not failed else ("NOT SUPPORTED", failed)


def max_t_simultaneous(D: np.ndarray, draws: np.ndarray, level: float = 0.95) -> dict:
    """D (n_cand, n_tasks) per-task differences. Max-|t| bootstrap simultaneous intervals and Holm one-sided p-values."""
    means = D.mean(1)
    bm = np.stack([D[c][draws].mean(1) for c in range(D.shape[0])])  # (n_cand, B)
    se = bm.std(1, ddof=1)
    se = np.where(se > 0, se, np.inf)
    t = (bm - means[:, None]) / se[:, None]
    q = float(np.quantile(np.abs(t).max(0), level))
    lo, hi = means - q * se, means + q * se
    p = (1 + ((bm - means[:, None]) <= means[:, None]).sum(1)) / (draws.shape[0] + 1)
    order = np.argsort(p, kind="mergesort")
    m = len(p)
    holm = np.empty(m)
    run = 0.0
    for rank, c in enumerate(order):
        run = max(run, min(1.0, (m - rank) * p[c]))
        holm[c] = run
    return {"q": q, "mean": means, "se": se, "lo": lo, "hi": hi, "p": p, "p_holm": holm}


def corr_boot(ev: np.ndarray, hum: np.ndarray, tasks: np.ndarray, task_list: list[str], draws: np.ndarray) -> dict:
    """Spearman / Pearson of forecast expected score vs item mean human rating; task-cluster bootstrap (4 items per task)."""
    idx_by_task = np.stack([np.where(tasks == t)[0] for t in task_list])  # (n_tasks, 4)
    out = {}
    for kind in ("spearman", "pearson"):
        fn = M.spearman_corr if kind == "spearman" else M.pearson_corr
        point = fn(ev, hum)
        ii = idx_by_task[draws].reshape(draws.shape[0], -1)
        x, y = ev[ii], hum[ii]
        if kind == "spearman":
            x, y = stats.rankdata(x, axis=1), stats.rankdata(y, axis=1)
        xc, yc = x - x.mean(1, keepdims=True), y - y.mean(1, keepdims=True)
        den = np.sqrt((xc ** 2).sum(1) * (yc ** 2).sum(1))
        r = np.where(den > 0, (xc * yc).sum(1) / np.where(den > 0, den, 1), np.nan)
        r = r[np.isfinite(r)]
        out[kind] = {"point": float(point), "lo": float(np.percentile(r, 2.5)) if len(r) else float("nan"),
                     "hi": float(np.percentile(r, 97.5)) if len(r) else float("nan"), "finite_draws": int(len(r))}
    ex = ev - np.asarray([ev[tasks == t].mean() for t in tasks])
    hx = hum - np.asarray([hum[tasks == t].mean() for t in tasks])
    out["within_task_pearson"] = float(M.pearson_corr(ex, hx))
    return out
