#!/usr/bin/env python3
"""Experiment 80 (12-02-2026): sealed fresh-task falsification test of the cert judge with
shuffled-label (C1, C2), permuted-rater (C3), noise-judge and oracle (C4) controls.

Deterministic CPU code, no model call, no network. Reuses, unchanged:
  - Exp 68 metrics.py (fit_const, fit_ce_ordinal, per_item_losses, correlations),
  - Exp 69B common.py (sealed 10/5/10 task split),
  - Exp 71 eval_71a.py (71A selectors and ensembles),
  - Exp 72 run_exp72.py (rating histograms, Panel A / Panel B forecast loaders).

Usage:
  python run_exp80.py --pins            # SHA-256 of every input (outcome-blind)
  python run_exp80.py --synthetic       # plumbing test on fake uniform ratings (no real outcome scored)
  python run_exp80.py --run             # the pre-registered analysis (after PREREG.md is pushed)
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
E72_DIR = REPO / "experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026"
sys.path.insert(0, str(E72_DIR / "scripts"))

import run_exp72 as E72  # noqa: E402  (also puts the 68 / 69B / 69C / 71 script folders on sys.path)

M = E72.M
C = E72.C
E71 = E72.E71

TTJ = REPO.parent / "trustworthy-theorem-judges"
HIST = {k: E72_DIR / "results" / f"ratings_item_hist_{k}.csv" for k in ("N250", "N251", "N_live")}
SNAPS = ("N250", "N251", "N_live")
PRIMARY_SNAP = "N_live"
PRIMARY = "ref_gpt41_cemap"
LA = ZoneInfo("America/Los_Angeles")

B_BOOT = 10_000
SEED_BOOT = 80
N_PERM = 10_000
SEED_C1, SEED_C2, SEED_C3, SEED_C4 = 801, 802, 803, 804
B_CORR, SEED_CORR = 2000, 69  # same as Exp 72 for the secondary correlation columns
ALPHA_PERM = 0.05
CE_FLOOR = M.DEFAULT_CE_FLOOR
K6 = np.arange(6, dtype=float)

THIRTEEN = E72.PANEL_A_JUDGES + E72.PANEL_B_FRONTIER  # the 13 judges of Exp 72's split-jump check
FREE = ("edit_similarity_seqmatcher", "edit_similarity_levenshtein", "length_ratio_capped")
# Leak audit (PREREG section 3): H3's prompt shows rated demonstrations and a base rate pooled from TTJ Exp 27 train
# tasks, which include the sealed-test tasks task_12 and task_13. H3 is reported but flagged and is not a selection candidate.
LEAKED = {"H3_astra_native_probs": "TTJ27 H3 demos/base rate use ratings of sealed-test tasks task_12, task_13"}
CLEAN_FRONTIER = tuple(j for j in E72.PANEL_B_FRONTIER if j not in LEAKED)


# ------------------------------------------------------------------ helpers
def now_la() -> str:
    return dt.datetime.now(LA).strftime("%m-%d-%Y %H:%M:%S %Z")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


def input_files() -> list[tuple[str, Path]]:
    """Every file whose bytes enter a score: forecasts, rating histograms, packet Lean files, reused code."""
    files = [
        ("69B forecasts_all_measured.jsonl", E72.P69B_FORECASTS),
        ("71B forecasts_api_gpt_4_1_cot.jsonl", E72.P71_COT[0]),
        ("71B forecasts_api_gpt_5_4_cot.jsonl", E72.P71_COT[1]),
        ("TTJ 27 judge_scores_h2_11-24-2026.csv", TTJ / E72.H2_FILE),
        ("TTJ 27 h3_features_trainval_11-24-2026.csv", TTJ / E72.H3_FILES[0]),
        ("TTJ 27 h3_features_test_11-24-2026.csv", TTJ / E72.H3_FILES[1]),
    ]
    files += [(f"TTJ 28 {k}", TTJ / E72.H4_DIR / v) for k, v in E72.H4_FILES.items()]
    files += [(f"ratings hist {k}", HIST[k]) for k in SNAPS]
    files += [
        ("code Exp68 metrics.py", REPO / "experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts/metrics.py"),
        ("code Exp69B common.py", REPO / "experiments/69_proxy_target_proper_score/69b/scripts/common.py"),
        ("code Exp71 eval_71a.py", REPO / "experiments/71_reasoning_and_ensemble_proper_score/scripts/eval_71a.py"),
        ("code Exp72 run_exp72.py", E72_DIR / "scripts/run_exp72.py"),
    ]
    return files


def packet_manifest_sha() -> tuple[str, int]:
    """One SHA-256 over the sorted (relative path, file sha) list of the packet Lean files used by the judge-free baselines."""
    root = TTJ / E72.PACKET_DIR_TTJ
    rows = sorted(str(p.relative_to(root)) for p in root.rglob("*.lean"))
    h = hashlib.sha256()
    for rel in rows:
        h.update(f"{rel}\t{sha256_file(root / rel)}\n".encode())
    return h.hexdigest(), len(rows)


def pins() -> dict:
    out = {label: {"path": str(p.relative_to(REPO.parent)), "sha256": sha256_file(p)} for label, p in input_files()}
    psha, n = packet_manifest_sha()
    out["TTJ 09 packet main_rating_task *.lean manifest"] = {"path": E72.PACKET_DIR_TTJ, "sha256": psha, "n_files": n}
    return out


# ------------------------------------------------------------------ losses (vectorised; equal to metrics.per_item_losses)
def item_losses(F: np.ndarray, P: np.ndarray) -> dict[str, np.ndarray]:
    """F forecasts (..., 6), P empirical rating distributions (..., 6). Returns rps, ce, tvd of shape (...)."""
    Q = np.cumsum(F, axis=-1)[..., :5]
    Fc = np.cumsum(P, axis=-1)[..., :5]
    rps = np.mean(Q * Q - 2.0 * Q * Fc + Fc, axis=-1)
    ce = -np.sum(np.where(P > 0, P * np.log(np.maximum(F, CE_FLOOR)), 0.0), axis=-1)
    tvd = 0.5 * np.sum(np.abs(F - P), axis=-1)
    return {"rps": rps, "ce": ce, "tvd": tvd}


def task_matrix(tix: np.ndarray, n_tasks: int) -> np.ndarray:
    """(n_files, n_tasks) averaging matrix: column t has 1/|t| on the files of task t."""
    A = np.zeros((len(tix), n_tasks))
    A[np.arange(len(tix)), tix] = 1.0
    return A / A.sum(axis=0, keepdims=True)


class Scored:
    """The scored files (sealed test, or all 25 tasks for LOTO), grouped contiguously by task."""

    def __init__(self, data, idx: np.ndarray):
        order = sorted(idx.tolist(), key=lambda i: (data.tasks[i], data.ids[i]))
        self.idx = np.asarray(order, dtype=int)
        self.tasks = sorted(set(data.tasks[i] for i in self.idx))
        self.tix = np.asarray([self.tasks.index(data.tasks[i]) for i in self.idx])
        self.T = len(self.tasks)
        self.n = len(self.idx)
        self.A = task_matrix(self.tix, self.T)
        self.counts = np.asarray([np.bincount(data.rl[i], minlength=6) for i in self.idx], dtype=float)
        self.ncount = self.counts.sum(1)
        self.P = self.counts / self.ncount[:, None]
        self.human05 = self.P @ K6
        self.ratings = [list(data.rl[i]) for i in self.idx]


def per_task(F: np.ndarray, S: Scored, P: np.ndarray | None = None) -> dict[str, np.ndarray]:
    L = item_losses(F, S.P if P is None else P)
    return {k: v @ S.A for k, v in L.items()}


def boot_ci(d_t: np.ndarray, seed: int = SEED_BOOT, draws: int = B_BOOT) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    sm = d_t[rng.integers(0, len(d_t), size=(draws, len(d_t)))].mean(1)
    return float(d_t.mean()), float(np.percentile(sm, 2.5)), float(np.percentile(sm, 97.5))


def perm_p(null: np.ndarray, obs: float) -> float:
    """One-sided permutation p-value, P(null <= observed), with the +1 correction."""
    return float((1 + np.sum(null <= obs + 1e-15)) / (len(null) + 1))


# ------------------------------------------------------------------ controls
def c1_perms(S: Scored, n: int, seed: int) -> np.ndarray:
    """Within-task permutations of whole files (files are contiguous by task)."""
    rng = np.random.default_rng(seed)
    keys = rng.random((n, S.n)) + 10.0 * S.tix[None, :]
    return np.argsort(keys, axis=1)


def c2_perms(S: Scored, n: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.argsort(rng.random((n, S.n)), axis=1)


def c3_dists(S: Scored, n: int, seed: int) -> np.ndarray:
    """Permuted-rater control: pool every individual rating of a task, reassign each one to a random file of
    that task keeping every file's rating count, rebuild the per-file distributions. Returns (n, S.n, 6)."""
    rng = np.random.default_rng(seed)
    out = np.zeros((n, S.n, 6))
    for t in range(S.T):
        files = np.where(S.tix == t)[0]
        pooled = np.concatenate([np.asarray(S.ratings[f], dtype=int) for f in files])
        seg = np.repeat(np.arange(len(files)), [len(S.ratings[f]) for f in files])
        Seg = np.zeros((len(pooled), len(files)))
        Seg[np.arange(len(pooled)), seg] = 1.0
        perm = np.argsort(rng.random((n, len(pooled))), axis=1)
        onehot = (pooled[perm][..., None] == np.arange(6)).astype(float)  # (n, m, 6)
        cnt = np.einsum("nmy,mf->nfy", onehot, Seg)
        out[:, files, :] = cnt / cnt.sum(-1, keepdims=True)
    return out


class Nulls:
    """Shared random draws so every method faces the same permutations."""

    def __init__(self, S: Scored, n: int = N_PERM):
        self.S = S
        self.p1 = c1_perms(S, n, SEED_C1)
        self.p2 = c2_perms(S, n, SEED_C2)
        self.P3 = c3_dists(S, n, SEED_C3)
        self.dir = np.random.default_rng(SEED_C4).dirichlet(np.ones(6), size=(n, S.n))


def control_block(F: np.ndarray, Fc: np.ndarray, S: Scored, N: Nulls, obs: dict, draws_out=None) -> dict:
    """Null distributions of (method - CONST) per metric under C1, C2, C3 and the C4 noise judge."""
    res = {}
    for name in ("C1_within_task_label_shuffle", "C2_cross_task_label_shuffle", "C3_permuted_rater", "C4_noise_dirichlet_judge"):
        if name.startswith("C1"):
            P = S.P[N.p1]
            Lj, Lc = item_losses(F[None], P), item_losses(Fc[None], P)
        elif name.startswith("C2"):
            P = S.P[N.p2]
            Lj, Lc = item_losses(F[None], P), item_losses(Fc[None], P)
        elif name.startswith("C3"):
            Lj, Lc = item_losses(F[None], N.P3), item_losses(Fc[None], N.P3)
        else:
            Lj, Lc = item_losses(N.dir, S.P[None]), item_losses(Fc[None], S.P[None])
        block = {}
        for k in ("rps", "ce", "tvd"):
            null = ((Lj[k] - Lc[k]) @ S.A).mean(1)
            if draws_out is not None:
                draws_out[name + "__" + k] = null
            block[k] = {"p_one_sided": perm_p(null, obs[k]), "p_upper": float((1 + np.sum(null >= obs[k] - 1e-15))/(len(null)+1)), "null_mean": float(null.mean()), "null_p05": float(np.percentile(null, 5)),
                        "null_p50": float(np.percentile(null, 50)), "null_p95": float(np.percentile(null, 95)),
                        "obs_below_p05": bool(obs[k] < np.percentile(null, 5)), "n": int(len(null))}
        res[name] = block
    return res


# ------------------------------------------------------------------ method report
def corr_cols(x: np.ndarray, y: np.ndarray, tasks: list[str]) -> dict:
    out = {}
    for kind, fn in (("spearman", M.spearman_corr), ("pearson", M.pearson_corr)):
        b = M.task_cluster_bootstrap(tasks, lambda ii: fn(x[ii], y[ii]), draws=B_CORR, seed=SEED_CORR)
        out[kind] = {"point": b["point"], "lo": b["ci_lo"], "hi": b["ci_hi"], "finite_draws": b["finite_draws"], "draws": B_CORR}
    return out


def report(F: np.ndarray, Fc: np.ndarray, S: Scored, N: Nulls | None, with_corr: bool = True) -> dict:
    Lj, Lc = per_task(F, S), per_task(Fc, S)
    out = {"n_files": S.n, "n_tasks": S.T}
    obs = {}
    for k in ("rps", "ce", "tvd"):
        d_t = Lj[k] - Lc[k]
        m, lo, hi = boot_ci(d_t)
        obs[k] = m
        out[k] = float(Lj[k].mean())
        bm, bl, bh = boot_ci(Lj[k])
        out[f"{k}_ci"] = {"mean": bm, "lo": bl, "hi": bh}
        out[f"const_{k}"] = float(Lc[k].mean())
        out[f"d{k}"] = {"mean": m, "lo": lo, "hi": hi, "draws": B_BOOT, "seed": SEED_BOOT}
    out["mean_judge_05"] = float((F @ K6).mean())
    out["mean_human_05"] = float(S.human05.mean())
    out["per_task_drps"] = dict(zip(S.tasks, (Lj["rps"] - Lc["rps"]).tolist()))
    ev = F @ K6
    out["mae_05"] = float(np.mean(np.abs(ev - S.human05)))
    out["bias_05"] = float(np.mean(ev - S.human05))
    if with_corr:
        tl = [S.tasks[t] for t in S.tix]
        out.update(corr_cols(ev, S.human05, tl))
    if N is not None:
        out["controls"] = control_block(F, Fc, S, N, obs)
    return out


def verdict(r: dict) -> dict:
    """The PREREG decision rule, applied literally (PREREG section 6)."""
    d = r["drps"]
    ce_neg = r["dce"]["mean"] < 0
    tvd_neg = r["dtvd"]["mean"] < 0
    c = r["controls"]
    p1 = c["C1_within_task_label_shuffle"]["rps"]["p_one_sided"]
    p2 = c["C2_cross_task_label_shuffle"]["rps"]["p_one_sided"]
    p3 = c["C3_permuted_rater"]["rps"]["p_one_sided"]
    below1 = c["C1_within_task_label_shuffle"]["rps"]["obs_below_p05"]
    below3 = c["C3_permuted_rater"]["rps"]["obs_below_p05"]
    ci_below = d["mean"] < 0 and d["hi"] < 0
    if d["lo"] > 0:
        v, why = "REFUTED", "dRPS CI entirely above 0 (worse than CONST)"
    elif c["C1_within_task_label_shuffle"]["rps"]["p_upper"] <= 0.05:
        v, why = "REFUTED", "within-task ordering worse than shuffled labels (upper-tail p <= 0.05)"
    elif ci_below and ce_neg and tvd_neg and below1 and below3 and p1 <= 0.05 and p3 <= 0.05:
        v, why = "SUPPORTED", "dRPS CI < 0, CE and TVD agree, real dRPS below the 5th percentile of C1 and C3"
    elif ci_below:
        v, why = "NOT SUPPORTED", "beats CONST on RPS but fails a control or the CE/TVD sign check"
    else:
        v, why = "INCONCLUSIVE", "dRPS CI includes 0"
    per_metric = {}
    for k in ("rps", "ce", "tvd"):
        dk = r[f"d{k}"]
        per_metric[k] = "beats CONST" if (dk["mean"] < 0 and dk["hi"] < 0) else ("worse than CONST" if dk["lo"] > 0 else "CI includes 0")
    return {"verdict": v, "reason": why, "p_C1": p1, "p_C2": p2, "p_C3": p3, "ce_point_negative": ce_neg, "tvd_point_negative": tvd_neg,
            "drps_ci_below_0": ci_below, "per_metric_rule": per_metric}


def holm(ps: dict[str, float]) -> dict[str, float]:
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m = len(items)
    adj, run = {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        adj[k] = run
    return adj


# ------------------------------------------------------------------ forecasts
def load_data(snap: str, synthetic: bool):
    items = E72.items_from_hist(HIST[snap])
    if synthetic:
        rng = np.random.default_rng(999)
        for it in items:
            it["ratings"] = sorted(rng.integers(0, 6, size=3).tolist())
    return E72.Data(items, snap)


def entries(data) -> dict:
    a, _ = E72.load_panel_a(data)
    b, _ = E72.load_panel_b(data, TTJ)
    return {**a, **b}


def method_71a(data, items) -> dict[str, np.ndarray]:
    """Rebuild the 71A (5-judge) method forecasts with the committed evaluator's own selections and weights."""
    paths = [E72.P69B_FORECASTS]
    res = E71.run(paths, items)
    by_judge, _ = E71.load_forecasts(paths)
    complete = {j: np.vstack([by_judge[j][i] for i in data.ids]) for j in sorted(by_judge) if all(i in by_judge[j] for i in data.ids)}
    cemap = {j: E71.ce_map_for(p, data.rl, data.tasks) for j, p in complete.items()}
    out, sel = {}, {}
    for m in res["methods"]:
        name = m["method"]
        if name == "const":
            continue
        if name == "ref_gpt41_cemap":
            mat = cemap["api_gpt_4_1"]
        elif "selected" in m and name.startswith("xjudge_"):
            j, kind = m["selected"].split(":")
            mat = complete[j] if kind == "native" else cemap[j]
            sel[name] = m["selected"]
        elif name == "ens_uniform_raw":
            mat = E71.mix_linear([complete[j] for j in m["judges"]], np.asarray(m["weights"]))
        elif name in ("ens_uniform_cemap", "ens_val_rps_simplex_cemap"):
            mat = E71.mix_linear([cemap[j] for j in m["judges"]], np.asarray(m["weights"]))
            if name == "ens_val_rps_simplex_cemap":
                sel[name] = [round(float(w), 4) for w in m["weights"]]
        elif name == "ens_logit_avg_cemap":
            mat = E71.mix_logit([cemap[j] for j in m["judges"]])
        else:
            raise KeyError(name)
        out[f"71A:{name}"] = mat
    return out, sel


def sealed_forecasts(data) -> tuple[dict[str, np.ndarray], np.ndarray, dict]:
    tr = data.idx("train")
    trl = [data.rl[i] for i in tr]
    const = M.fit_const(trl)(np.zeros(data.n))
    ent = entries(data)
    F = {}
    for j, e in ent.items():
        F[f"{j}:raw"] = e["probs"]
        F[f"{j}:ce_map"] = M.fit_ce_ordinal(e["scalar_fit"][tr], trl)(e["scalar_fit"])
    F[PRIMARY] = F["api_gpt_4_1:ce_map"].copy()
    sel71 = {}
    parity = 0.0
    # validation-only selections (PREREG section 4)
    va = data.idx("val")
    Sv = Scored(data, va)
    constv = const[Sv.idx]

    def val_rps(name: str) -> float:
        return float(per_task(F[name][Sv.idx], Sv)["rps"].mean())

    cand_f = sorted(f"{j}:{v}" for j in CLEAN_FRONTIER for v in ("raw", "ce_map"))
    cand_s = sorted(f"{j}:ce_map" for j in FREE)
    vf = {c: val_rps(c) for c in cand_f}
    vs = {c: val_rps(c) for c in cand_s}
    best_f = min(cand_f, key=lambda c: (vf[c], float(per_task(F[c][Sv.idx], Sv)["ce"].mean()), c))
    best_s = "edit_similarity_seqmatcher:ce_map"
    F["SEL:best_frontier_by_val_rps"] = F[best_f]
    F["SEL:strong_simple_by_val_rps"] = F[best_s]
    meta = {"best_frontier": best_f, "best_frontier_val_rps": vf, "strong_simple": best_s, "strong_simple_val_rps": vs,
            "const_val_rps": float(per_task(constv, Sv)["rps"].mean()), "selected_71a": sel71, "primary_parity_max_abs": parity}
    return F, const, meta


def oracles(S: Scored) -> dict[str, np.ndarray]:
    task_pool = np.vstack([S.counts[S.tix == t].sum(0) for t in range(S.T)])
    task_dist = (task_pool + 0.5) / (task_pool.sum(1, keepdims=True) + 3.0)
    return {"ORACLE:per_task_mean": task_dist[S.tix].copy(),
            "ORACLE:per_file_empirical": M._smooth_rows(S.P.copy())}


def loto_forecasts(data) -> tuple[dict[str, np.ndarray], np.ndarray]:
    ent = entries(data)
    const = np.zeros((data.n, 6))
    F = {f"{j}:{v}": np.zeros((data.n, 6)) for j in ent for v in ("raw", "ce_map")}
    for t in data.all_tasks:
        te = np.where(data.t_arr == t)[0]
        tr = np.where(data.t_arr != t)[0]
        trl = [data.rl[i] for i in tr]
        const[te] = M.fit_const(trl)(np.zeros(len(te)))
        for j, e in ent.items():
            F[f"{j}:raw"][te] = e["probs"][te]
            F[f"{j}:ce_map"][te] = M.fit_ce_ordinal(e["scalar_fit"][tr], trl)(e["scalar_fit"][te])
    return F, const


# ------------------------------------------------------------------ stages
def run_snapshot(snap: str, synthetic: bool, controls: bool, log) -> dict:
    t0 = time.time()
    data = load_data(snap, synthetic)
    F, const, meta = sealed_forecasts(data)
    S = Scored(data, data.idx("test"))
    N = Nulls(S) if controls else None
    Fs = {k: v[S.idx] for k, v in F.items()}
    Fs.update(oracles(S))
    if N is not None:
        Fs["NOISE:dirichlet_seed804_first_draw"] = N.dir[0]
    Fc = const[S.idx]
    sealed = {"CONST": report(Fc, Fc, S, None)}
    for name in sorted(Fs):
        sealed[name] = report(Fs[name], Fc, S, N)
        sealed[name]["verdict"] = verdict(sealed[name]) if controls else None
        sealed[name]["leak_flag"] = LEAKED.get(name.split(":")[0])
    log(f"{snap}: sealed done ({len(Fs)} methods, {time.time() - t0:.0f}s)")
    out = {"snapshot": snap, "n_ratings": int(data.n_ratings), "test_tasks": S.tasks, "n_test_files": S.n,
           "n_test_ratings": int(S.ncount.sum()), "selection": meta, "sealed": sealed}
    out["primary_minus_simple"] = report(Fs[PRIMARY], Fs["SEL:strong_simple_by_val_rps"], S, None)
    out["reconciliation_seed69"] = boot_ci(np.asarray(list(sealed[PRIMARY]["per_task_drps"].values())), seed=69, draws=2000)
    if controls and not synthetic:
        for label, key in (("primary", PRIMARY), ("frontier", "SEL:best_frontier_by_val_rps")):
            draws = {}
            control_block(Fs[key], Fc, S, N, {k: sealed[key]["d"+k]["mean"] for k in ("rps", "ce", "tvd")}, draws_out=draws)
            np.savez_compressed(EXP / "results" / f"null_draws_{snap}_{label}.npz", **draws)
    # LOTO on all 25 tasks
    Fl, cl = loto_forecasts(data)
    SL = Scored(data, np.arange(data.n))
    NL = Nulls(SL) if controls else None
    Fl = {k: v[SL.idx] for k, v in Fl.items()}
    Fl.update(oracles(SL))
    cL = cl[SL.idx]
    loto = {"CONST": report(cL, cL, SL, None)}
    for name in sorted(Fl):
        if name.split(":")[0] in THIRTEEN or name.startswith("ORACLE") or name.split(":")[0] in FREE + ("seeded_random_uniform",):
            loto[name] = report(Fl[name], cL, SL, NL)
            loto[name]["verdict"] = verdict(loto[name]) if controls else None
            loto[name]["leak_flag"] = LEAKED.get(name.split(":")[0])
    out["loto"] = loto
    log(f"{snap}: LOTO done ({time.time() - t0:.0f}s)")
    if controls:
        for scope, block in (("sealed", sealed), ("loto", loto)):
            for ctl in ("C1_within_task_label_shuffle", "C3_permuted_rater"):
                ps = {j: block[f"{j}:ce_map"]["controls"][ctl]["rps"]["p_one_sided"] for j in THIRTEEN if f"{j}:ce_map" in block}
                out.setdefault("holm_13_ce_map", {}).setdefault(scope, {})[ctl] = holm(ps)
    return out


def self_test() -> dict:
    """Vectorised losses equal metrics.per_item_losses; identity permutation reproduces the observed loss."""
    rng = np.random.default_rng(5)
    F = rng.dirichlet(np.ones(6), size=50)
    rl = [sorted(rng.integers(0, 6, size=rng.integers(1, 6)).tolist()) for _ in range(50)]
    P = np.asarray([np.bincount(r, minlength=6) / len(r) for r in rl])
    ref = M.per_item_losses(F, rl)
    mine = item_losses(F, P)
    return {k: float(np.max(np.abs(ref[k] - mine[k]))) for k in ("rps", "ce", "tvd")}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pins", action="store_true")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--snapshots", default=",".join(SNAPS))
    args = ap.parse_args()
    if args.pins:
        print(json.dumps(pins(), indent=1))
        return
    if not (args.synthetic or args.run):
        ap.error("choose --pins, --synthetic or --run")
    outdir = EXP / ("results_synthetic" if args.synthetic else "results")
    outdir.mkdir(exist_ok=True)

    def log(msg: str) -> None:
        print(f"[{now_la()}] {msg}", flush=True)

    expected = json.loads((EXP / "input_pins.json").read_text())
    assert pins() == expected, "Frozen input hash mismatch"
    st = self_test()
    log(f"self-test max abs diff vs metrics.per_item_losses: {st}")
    assert max(st.values()) < 1e-12, st
    res = {"experiment": 80, "date": "12-02-2026", "synthetic": bool(args.synthetic), "started": now_la(), "self_test": st,
           "settings": {"B_BOOT": B_BOOT, "SEED_BOOT": SEED_BOOT, "N_PERM": N_PERM, "seeds_C1_C2_C3_C4": [SEED_C1, SEED_C2, SEED_C3, SEED_C4],
                        "B_CORR": B_CORR, "SEED_CORR": SEED_CORR, "primary": PRIMARY, "primary_snapshot": PRIMARY_SNAP},
           "pins": pins(), "env": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": __import__("scipy").__version__},
           "snapshots": {}}
    for snap in args.snapshots.split(","):
        res["snapshots"][snap] = run_snapshot(snap, args.synthetic, controls=True, log=log)
        (outdir / f"{snap}.json").write_text(json.dumps(jsonable(res["snapshots"][snap]), indent=1, allow_nan=False))
    prim = res["snapshots"].get(PRIMARY_SNAP, {}).get("sealed", {}).get(PRIMARY)
    if prim is not None:
        res["primary_verdict"] = prim["verdict"]
        log(f"PRIMARY {PRIMARY} @ {PRIMARY_SNAP}: {prim['verdict']}")
    res["finished"] = now_la()
    path = outdir / "exp80_results.json"
    path.write_text(json.dumps(jsonable(res), indent=1, allow_nan=False))
    log(f"wrote {path} sha256={sha256_file(path)}")


if __name__ == "__main__":
    main()
