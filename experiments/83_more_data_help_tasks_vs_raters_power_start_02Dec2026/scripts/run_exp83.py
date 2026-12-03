#!/usr/bin/env python3
"""Experiment 83 (12-02-2026): does more rater data help, and how many more TASKS are needed.

Stages: g0, a (paired 251 vs 316), b (K-curve), c (rater curve), d (variance components and MDE),
        e (rater minutes & hour budgets), verdict, fig, all.
Deterministic CPU code, no model call, no internet access. Usage: python run_exp83.py --stage all
"""
from __future__ import annotations

import os

for _env_k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_k, "1")

import argparse
import concurrent.futures
import csv
import glob
import hashlib
import json
import multiprocessing
import platform
import re
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import kendalltau

import exp83_lib as L

OUT = L.EXP / "results"


def jdump(name: str, obj) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(X(obj), indent=2, sort_keys=False) + "\n")


def X(o):
    if isinstance(o, dict):
        return {str(k): X(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [X(v) for v in o]
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return X(o.tolist())
    return o


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


_CACHE: dict = {}


def ctx(name: str):
    if name not in _CACHE:
        data = L.load_data(name)
        _CACHE[name] = (data, L.load_entries(data))
    return _CACHE[name]


def arm_eval_full(entry, data, frame: str, variants=L.VARIANTS, rl=None) -> dict:
    """Compute forecast matrices once per (judge, snapshot, frame) and return task diffs, task losses, and ev_05."""
    rl = data.rl if rl is None else rl
    mats = (L.loto_mats if frame == "loto" else L.test_mats)(entry, data, rl=rl, variants=variants)
    idx, tl = L.frame_index(data, frame)
    cnt = L.counts_of([rl[i] for i in idx])
    t_sub = data.t_arr[idx]
    c_loss_item = L.item_losses(mats["const"][idx], cnt)
    c_loss_task = {k: L.task_means(c_loss_item[k], t_sub, tl) for k in ("rps", "ce", "tvd")}
    out = {"const_losses": c_loss_task, "variants": {}}
    for v in variants:
        dd = L.item_diffs(mats[v][idx], mats["const"][idx], cnt)
        ll = L.item_losses(mats[v][idx], cnt)
        out["variants"][v] = {
            "diffs": {k: L.task_means(dd[k], t_sub, tl) for k in ("rps", "ce", "tvd")},
            "losses": {k: L.task_means(ll[k], t_sub, tl) for k in ("rps", "ce", "tvd")},
            "ev": mats[v][idx] @ np.arange(6, dtype=float),
        }
    return out


def arm_task_diffs(entry, data, frame: str, variants=L.VARIANTS, rl=None) -> dict:
    """{variant: {metric: per-task diff vector}} for one judge in one frame."""
    rl = data.rl if rl is None else rl
    mats = (L.loto_mats if frame == "loto" else L.test_mats)(entry, data, rl=rl, variants=variants)
    idx, tl = L.frame_index(data, frame)
    cnt = L.counts_of([rl[i] for i in idx])
    out = {}
    for v in variants:
        dd = L.item_diffs(mats[v][idx], mats["const"][idx], cnt)
        out[v] = {k: L.task_means(dd[k], data.t_arr[idx], tl) for k in ("rps", "ce", "tvd")}
    return out


# ------------------------------------------------------------------ G0
def stage_g0() -> dict:
    res = {"input_sha256": {k: sha256_file(p) for k, p in L.HIST.items()},
           "env": {"python": platform.python_version(), "numpy": np.__version__,
                   "matplotlib": matplotlib.__version__, "platform": platform.platform()}}
    for snap in ("N251", "N316"):
        data, ent = ctx(snap)
        # (1) sealed ref_gpt41_cemap via Exp 72's own sealed_eval (seed=69) and via eval_71a's seed=70
        s72 = L.X72.sealed_eval(ent["api_gpt_4_1"], data)["ce_map"]["vs_const"]["rps"]
        mine = arm_task_diffs(ent["api_gpt_4_1"], data, "test", variants=("ce_map",))["ce_map"]["rps"]
        m69, lo69, hi69 = L.X72.E69B.boot_mean(mine, L.X72.SEED)        # seed 69 (Exp 72 Table 2: api_gpt_4_1 ce_map)
        m70, lo70, hi70 = L.X72.E69B.boot_mean(mine, L.X72.SEED + 1)    # seed 70 (eval_71a SEED+1: Exp 72 Table 4 ref_gpt41_cemap)
        # Exact parity between our 10-task vector and Exp 72 sealed_eval
        sealed_parity = max(abs(m69 - s72["diff"]), abs(lo69 - s72["lo"]), abs(hi69 - s72["hi"]))
        # Loss parity against metrics.per_item_losses
        mats = L.test_mats(ent["api_gpt_4_1"], data)
        pl = L.M.per_item_losses(mats["ce_map"], data.rl)
        il = L.item_losses(mats["ce_map"], L.counts_of(data.rl))
        parity = {k: float(np.max(np.abs(pl[k] - il[k]))) for k in ("rps", "ce", "tvd")}
        # (2) LOTO raw RPS of h4_agy_argon
        l72 = L.X72.loto_eval(ent["h4_agy_argon"], data)["raw"]["rps"]
        mine_loto_argon = arm_eval_full(ent["h4_agy_argon"], data, "loto", variants=("raw",))["variants"]["raw"]["losses"]["rps"].mean()
        res[snap] = {
            "exp72_sealed_eval_seed69_drps": s72,
            "mine_sealed_seed69_drps": {"diff": m69, "lo": lo69, "hi": hi69},
            "mine_sealed_seed70_eval71a_drps": {"diff": m70, "lo": lo70, "hi": hi70},
            "sealed_eval_max_abs_diff": float(sealed_parity),
            "loss_parity_max_abs": parity,
            "exp72_loto_h4_agy_argon_raw_rps": float(l72),
            "mine_loto_h4_agy_argon_raw_rps": float(mine_loto_argon),
            "loto_argon_abs_diff": float(abs(l72 - mine_loto_argon)),
            "n_ratings": data.n_ratings,
        }

    exp_t4_seed70 = {"N316": {"diff": -0.0029, "lo": -0.0089, "hi": 0.0018},
                     "N251": {"diff": -0.0025, "lo": -0.0056, "hi": -0.0003}}
    exp_t2_seed69_N316 = {"diff": -0.0029, "lo": -0.0091, "hi": 0.0017}

    checks = {}
    for snap in ("N316", "N251"):
        got70 = res[snap]["mine_sealed_seed70_eval71a_drps"]
        for k in ("diff", "lo", "hi"):
            checks[f"{snap}_seed70_{k}"] = abs(round(got70[k], 4) - exp_t4_seed70[snap][k]) <= 5e-5 + 1e-9
        checks[f"{snap}_sealed_eval_exact_parity"] = res[snap]["sealed_eval_max_abs_diff"] < 1e-12
        checks[f"{snap}_item_loss_parity"] = max(res[snap]["loss_parity_max_abs"].values()) < 1e-12
    got69 = res["N316"]["mine_sealed_seed69_drps"]
    for k in ("diff", "lo", "hi"):
        checks[f"N316_seed69_table2_{k}"] = abs(round(got69[k], 4) - exp_t2_seed69_N316[k]) <= 5e-5 + 1e-9
    checks["N316_loto_argon_0p0379"] = abs(round(res["N316"]["mine_loto_h4_agy_argon_raw_rps"], 4) - 0.0379) <= 5e-5 + 1e-9
    checks["N316_loto_argon_exact_parity"] = res["N316"]["loto_argon_abs_diff"] < 1e-12

    res["expected_from_exp72_results_md"] = {
        "table4_eval71a_seed70_ref_gpt41_cemap": exp_t4_seed70,
        "table2_sealed_eval_seed69_N316": exp_t2_seed69_N316,
        "loto_h4_agy_argon_raw_rps_N316": 0.0379,
    }
    res["checks"] = checks
    res["G0_pass"] = bool(all(checks.values()))
    jdump("g0.json", res)
    print("G0 pass=", res["G0_pass"], "N251(s70)=", res["N251"]["mine_sealed_seed70_eval71a_drps"],
          "N316(s70)=", res["N316"]["mine_sealed_seed70_eval71a_drps"],
          "N316(s69)=", res["N316"]["mine_sealed_seed69_drps"], flush=True)
    return res


def _corr_ci(ev: np.ndarray, hm: np.ndarray, tasks_sub: np.ndarray, kind: str) -> dict:
    fn = L.M.spearman_corr if kind == "spearman" else L.M.pearson_corr
    b = L.M.task_cluster_bootstrap(list(tasks_sub), lambda ii: fn(ev[ii], hm[ii]), draws=L.B, seed=L.SEED)
    return {"point": float(b["point"]), "lo": float(b["ci_lo"]), "hi": float(b["ci_hi"]),
            "finite_draws": int(b["finite_draws"]), "draws": int(b["draws"])}


def _kendall_block(D251: dict, D316: dict, arm_list: list[str], P: np.ndarray) -> dict:
    tau = {}
    for met in ("rps", "ce", "tvd"):
        A = np.vstack([D251[a][met] for a in arm_list])
        Bm = np.vstack([D316[a][met] for a in arm_list])
        t_obs = float(kendalltau(A.mean(1), Bm.mean(1)).statistic)
        full = Bm.mean(1)
        ref, pair = [], []
        for p in P:
            bs316 = Bm[:, p].mean(1)
            ref.append(kendalltau(full, bs316).statistic)
            pair.append(kendalltau(A[:, p].mean(1), bs316).statistic)
        ref_a, pair_a = np.asarray(ref, float), np.asarray(pair, float)
        ref_f = ref_a[np.isfinite(ref_a)]
        pair_f = pair_a[np.isfinite(pair_a)]
        tau[met] = {
            "tau_251_vs_316": t_obs,
            "boot_ref_tau_316_vs_316boot": {
                "median": float(np.median(ref_f)),
                "lo": float(np.percentile(ref_f, 2.5)),
                "hi": float(np.percentile(ref_f, 97.5)),
                "n_finite": int(len(ref_f)),
            },
            "paired_boot_tau_251_vs_316_same_tasks": {
                "median": float(np.median(pair_f)),
                "lo": float(np.percentile(pair_f, 2.5)),
                "hi": float(np.percentile(pair_f, 97.5)),
                "n_finite": int(len(pair_f)),
            },
            "frac_boot_ref_below_observed": float(np.mean(ref_f < t_obs)),
            "n_arms": len(arm_list),
        }
    return tau


# ------------------------------------------------------------------ (a) paired old vs new
def stage_a() -> dict:
    d251, e251 = ctx("N251")
    d316, e316 = ctx("N316")
    judges = sorted(e316)
    out = {"frames": {}}
    for frame in ("loto", "test"):
        K = 25 if frame == "loto" else 10
        P = L.picks(K)
        idx251, _ = L.frame_index(d251, frame)
        idx316, _ = L.frame_index(d316, frame)
        t_sub251, hm251 = d251.t_arr[idx251], d251.human05[idx251]
        t_sub316, hm316 = d316.t_arr[idx316], d316.human05[idx316]

        arms = []
        D = {"N251": {}, "N316": {}}
        L_abs = {"N251": {}, "N316": {}}
        EV = {"N251": {}, "N316": {}}
        const_losses = {}

        for j in judges:
            f251 = arm_eval_full(e251[j], d251, frame)
            f316 = arm_eval_full(e316[j], d316, frame)
            if "N251" not in const_losses:
                const_losses["N251"] = f251["const_losses"]
                const_losses["N316"] = f316["const_losses"]
            for v in L.VARIANTS:
                arm = f"{j}:{v}"
                arms.append(arm)
                D["N251"][arm] = f251["variants"][v]["diffs"]
                D["N316"][arm] = f316["variants"][v]["diffs"]
                L_abs["N251"][arm] = f251["variants"][v]["losses"]
                L_abs["N316"][arm] = f316["variants"][v]["losses"]
                EV["N251"][arm] = f251["variants"][v]["ev"]
                EV["N316"][arm] = f316["variants"][v]["ev"]

        const_summary = {}
        for met in ("rps", "ce", "tvd"):
            c1 = L.boot_ci(const_losses["N251"][met], P)
            c2 = L.boot_ci(const_losses["N316"][met], P)
            cd = L.boot_ci(const_losses["N316"][met] - const_losses["N251"][met], P)
            const_summary[met] = {
                "N251": c1, "N316": c2, "delta": cd,
                "width_ratio": c2["width"] / c1["width"] if c1["width"] > 0 else float("nan"),
            }

        rows = []
        for arm in arms:
            row = {"arm": arm, "abs_loss": {}}
            for met in ("rps", "ce", "tvd"):
                x, y = D["N251"][arm][met], D["N316"][arm][met]
                b1, b2 = L.boot_ci(x, P), L.boot_ci(y, P)
                dd = L.boot_ci(y - x, P)
                a1, a2 = L.boot_ci(L_abs["N251"][arm][met], P), L.boot_ci(L_abs["N316"][arm][met], P)
                row["abs_loss"][met] = {"N251": a1, "N316": a2}
                row[met] = {
                    "N251": b1, "N316": b2, "delta": dd,
                    "verdict_N251": L.verdict(b1), "verdict_N316": L.verdict(b2),
                    "width_ratio": b2["width"] / b1["width"] if b1["width"] > 0 else float("nan"),
                }
            row["spearman"] = {
                "N251": _corr_ci(EV["N251"][arm], hm251, t_sub251, "spearman"),
                "N316": _corr_ci(EV["N316"][arm], hm316, t_sub316, "spearman"),
            }
            row["pearson"] = {
                "N251": _corr_ci(EV["N251"][arm], hm251, t_sub251, "pearson"),
                "N316": _corr_ci(EV["N316"][arm], hm316, t_sub316, "pearson"),
            }
            rows.append(row)

        flips = {
            met: [{"arm": r["arm"], "from": r[met]["verdict_N251"], "to": r[met]["verdict_N316"]}
                  for r in rows if r[met]["verdict_N251"] != r[met]["verdict_N316"]]
            for met in ("rps", "ce", "tvd")
        }
        counts = {
            met: {f"{a}->{b}": sum(1 for r in rows if r[met]["verdict_N251"] == a and r[met]["verdict_N316"] == b)
                  for a in ("beats", "tie", "loses") for b in ("beats", "tie", "loses")}
            for met in ("rps", "ce", "tvd")
        }
        # Width ratio summary across all 51 arms and across the 17 ce_map arms
        wr_all = {met: float(np.median([r[met]["width_ratio"] for r in rows])) for met in ("rps", "ce", "tvd")}
        wr_cemap = {met: float(np.median([r[met]["width_ratio"] for r in rows if r["arm"].endswith(":ce_map")])) for met in ("rps", "ce", "tvd")}
        wr_raw = {met: float(np.median([r[met]["width_ratio"] for r in rows if r["arm"].endswith(":raw")])) for met in ("rps", "ce", "tvd")}

        # Kendall tau-b on all 51 arms (primary per PREREG), plus diagnostic subsets (17 raw, 17 ce_map)
        tau_all51 = _kendall_block(D["N251"], D["N316"], arms, P)
        tau_cemap17 = _kendall_block(D["N251"], D["N316"], [a for a in arms if a.endswith(":ce_map")], P)
        tau_raw17 = _kendall_block(D["N251"], D["N316"], [a for a in arms if a.endswith(":raw")], P)

        out["frames"][frame] = {
            "K": K, "const": const_summary, "rows": rows, "flips": flips, "flip_counts": counts,
            "median_width_ratio": {"all_51_arms": wr_all, "ce_map_17_arms": wr_cemap, "raw_17_arms": wr_raw},
            "kendall": tau_all51,
            "kendall_subsets_diagnostic": {"ce_map_17": tau_cemap17, "raw_17": tau_raw17},
        }
        print("a", frame, "flips:", {m: len(flips[m]) for m in flips},
              "tau51:", {m: round(tau_all51[m]["tau_251_vs_316"], 4) for m in tau_all51},
              "med_wr51:", {m: round(wr_all[m], 4) for m in wr_all}, flush=True)

    # Plain answer check (PREREG Section 5 lines 110-112):
    # "Helps" means at least one arm-metric in TEST10 or LOTO25 among the named arms whose paired Delta CI
    # excludes 0 in the favourable direction (delta hi < 0) AND whose dRPS CI width shrinks (ratio <= 0.95).
    named_map = {k: f"{j}:{v}" for k, (j, v) in L.NAMED.items()}
    help_checks = []
    for frame in ("loto", "test"):
        by_arm = {r["arm"]: r for r in out["frames"][frame]["rows"]}
        for alias, arm_id in named_map.items():
            r = by_arm[arm_id]
            drps_wr = r["rps"]["width_ratio"]
            for met in ("rps", "ce", "tvd"):
                d_hi = r[met]["delta"]["hi"]
                fav = d_hi < 0.0
                shrinks = drps_wr <= 0.95
                help_checks.append({
                    "frame": frame, "alias": alias, "arm": arm_id, "metric": met,
                    "delta_point": r[met]["delta"]["point"], "delta_lo": r[met]["delta"]["lo"], "delta_hi": d_hi,
                    "drps_width_ratio": drps_wr, "metric_width_ratio": r[met]["width_ratio"],
                    "delta_excludes_0_favourable": bool(fav),
                    "drps_width_shrinks_le_0p95": bool(shrinks),
                    "helps_cell": bool(fav and shrinks),
                })
    helps_rule_arms = any(c["helps_cell"] for c in help_checks if c["alias"] in L.RULE_ARMS)
    helps_all_named = any(c["helps_cell"] for c in help_checks)
    out["increment_65_ratings_check"] = {
        "cells": help_checks,
        "helps_rule_arms_2": bool(helps_rule_arms),
        "helps_named_arms_3_incl_baseline": bool(helps_all_named),
        "plain_answer_rule_arms": "helps" if helps_rule_arms else "no measurable help",
        "plain_answer_all_named": "helps" if helps_all_named else "no measurable help",
    }

    jdump("a_paired_251_vs_316.json", out)
    with (OUT / "a_paired_251_vs_316.csv").open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["frame", "arm", "metric", "abs_N251", "abs_N316",
                    "N251_point", "N251_lo", "N251_hi", "N316_point", "N316_lo", "N316_hi",
                    "delta_point", "delta_lo", "delta_hi", "width_ratio_316_over_251",
                    "verdict_N251", "verdict_N316", "spearman_N251", "spearman_N316", "pearson_N251", "pearson_N316"])
        for frame, fr in out["frames"].items():
            for r in fr["rows"]:
                for met in ("rps", "ce", "tvd"):
                    c = r[met]
                    a = r["abs_loss"][met]
                    w.writerow([frame, r["arm"], met, f"{a['N251']['point']:.6g}", f"{a['N316']['point']:.6g}"]
                               + [f"{c[s][k]:.6g}" for s in ("N251", "N316", "delta") for k in ("point", "lo", "hi")]
                               + [f"{c['width_ratio']:.4g}", c["verdict_N251"], c["verdict_N316"],
                                  f"{r['spearman']['N251']['point']:.4f}", f"{r['spearman']['N316']['point']:.4f}",
                                  f"{r['pearson']['N251']['point']:.4f}", f"{r['pearson']['N316']['point']:.4f}"])
    return out


# ------------------------------------------------------------------ (b) K-curve
def named_vectors(snap: str = "N316", frame: str = "loto") -> dict:
    data, ent = ctx(snap)
    out = {}
    for name, (j, v) in {**L.NAMED, **L.SECONDARY_K}.items():
        out[name] = arm_task_diffs(ent[j], data, frame, variants=(v,))[v]
    return out


def stage_b() -> dict:
    vec = named_vectors()
    Ks = (5, 10, 15, 20, 25)
    out = {}
    csv_rows = []
    for name, dd in vec.items():
        out[name] = {}
        mets = ("rps", "ce", "tvd") if name in L.NAMED else ("rps",)
        for met in mets:
            t0 = time.time()
            cur = L.k_curve(dd[met], Ks)
            b, a = L.fit_b(Ks, [cur[K]["mean_width"] for K in Ks])
            bmed, _ = L.fit_b(Ks, [cur[K]["median_width"] for K in Ks])
            iv = L.k_curve_b_interval(dd[met], Ks)
            out[name][met] = {
                "curve": cur, "b": b, "a": a, "b_from_median_width": bmed, **iv,
                "ci_entirely_below_minus_0p2": bool(iv["b_hi"] < -0.2),
                "ci_includes_0": bool(iv["b_lo"] <= 0.0 <= iv["b_hi"]),
            }
            for K in Ks:
                csv_rows.append([name, met, K, f"{cur[K]['mean_width']:.6g}", f"{cur[K]['median_width']:.6g}",
                                 f"{cur[K]['p10']:.6g}", f"{cur[K]['p90']:.6g}", f"{b:.4f}",
                                 f"{iv['b_lo']:.4f}", f"{iv['b_hi']:.4f}"])
            print("b", name, met, f"b={b:.4f}", f"[{iv['b_lo']:.4f}, {iv['b_hi']:.4f}]", f"{time.time() - t0:.1f}s", flush=True)
    jdump("b_k_curve.json", out)
    with (OUT / "b_k_curve.csv").open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["arm", "metric", "K", "mean_width", "median_width", "p10_width", "p90_width", "b_point", "b_lo", "b_hi"])
        w.writerows(csv_rows)
    return out


# ------------------------------------------------------------------ (c) rater curve
_STAGE_C_P: np.ndarray | None = None


def _eval_one_subsample(job: tuple[str, str, list[list[int]]]) -> dict[str, tuple[float, float]]:
    j, v, rl = job
    data, ent = _CACHE["N316"]
    dd = arm_task_diffs(ent[j], data, "loto", variants=(v,), rl=rl)[v]
    res = {}
    for met in ("rps", "ce", "tvd"):
        b = L.boot_ci(dd[met], _STAGE_C_P)
        res[met] = (b["width"], b["point"])
    return res


def stage_c(S: int = 200, workers: int = 16) -> dict:
    global _STAGE_C_P
    data, ent = ctx("N316")
    P = L.picks(25)
    _STAGE_C_P = P
    mp_ctx = multiprocessing.get_context("fork")
    out = {}
    csv_rows = []
    for name, (j, v) in L.NAMED.items():
        full = arm_task_diffs(ent[j], data, "loto", variants=(v,))[v]
        res = {"all": {met: L.boot_ci(full[met], P) for met in ("rps", "ce", "tvd")}}
        t0 = time.time()
        for r in (1, 2, 3):
            rng = np.random.default_rng([L.SEED, 5, r])
            jobs = [(j, v, L.subsample(data.rl, r, rng)) for _ in range(S)]
            ws = {met: [] for met in ("rps", "ce", "tvd")}
            pts = {met: [] for met in ("rps", "ce", "tvd")}
            with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=mp_ctx) as ex:
                for sub_res in ex.map(_eval_one_subsample, jobs, chunksize=4):
                    for met in ws:
                        w_val, pt_val = sub_res[met]
                        ws[met].append(w_val)
                        pts[met].append(pt_val)
            res[f"r{r}"] = {
                met: {
                    "mean_width": float(np.mean(ws[met])),
                    "median_width": float(np.median(ws[met])),
                    "width_p2.5": float(np.percentile(ws[met], 2.5)),
                    "width_p97.5": float(np.percentile(ws[met], 97.5)),
                    "mean_point": float(np.mean(pts[met])),
                    "n_ratings": int(sum(min(r, len(x)) for x in data.rl)),
                }
                for met in ws
            }
            print("c", name, f"r={r}", f"mean_w={res[f'r{r}']['rps']['mean_width']:.6f}", f"{time.time() - t0:.1f}s", flush=True)
        res["ratio_all_over_r"] = {
            f"r{r}": {met: res["all"][met]["width"] / res[f"r{r}"][met]["mean_width"] for met in ("rps", "ce", "tvd")}
            for r in (1, 2, 3)
        }
        res["n_ratings_all"] = data.n_ratings
        out[name] = res
        for met in ("rps", "ce", "tvd"):
            for r in (1, 2, 3):
                rr = res[f"r{r}"][met]
                csv_rows.append([name, met, f"r={r}", rr["n_ratings"], f"{rr['mean_point']:.6g}",
                                 f"{rr['mean_width']:.6g}", f"{rr['width_p2.5']:.6g}", f"{rr['width_p97.5']:.6g}",
                                 f"{res['ratio_all_over_r'][f'r{r}'][met]:.4f}"])
            ra = res["all"][met]
            csv_rows.append([name, met, "all", data.n_ratings, f"{ra['point']:.6g}",
                             f"{ra['width']:.6g}", "", "", "1.0000"])
    jdump("c_rater_curve.json", out)
    with (OUT / "c_rater_curve.csv").open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["arm", "metric", "depth", "n_ratings", "mean_point", "width", "width_p2.5", "width_p97.5", "ratio_all_over_r"])
        w.writerows(csv_rows)
    return out


# ------------------------------------------------------------------ (d) variance components, MDE
def stage_d() -> dict:
    out = {}
    csv_rows = []
    for snap in ("N316", "N251"):
        data, ent = ctx(snap)
        out[snap] = {}
        for frame in ("loto", "test"):
            idx, tl = L.frame_index(data, frame)
            tpos = {t: k for k, t in enumerate(tl)}
            tk = np.array([tpos[t] for t in data.t_arr[idx]])
            cnt = L.counts_of([data.rl[i] for i in idx])
            out[snap][frame] = {}
            for name, (j, v) in {**L.NAMED, **L.SECONDARY_K}.items():
                mats = (L.loto_mats if frame == "loto" else L.test_mats)(ent[j], data, variants=(v,))
                D = L.per_rating_D(mats[v][idx], mats["const"][idx], "rps")
                vc = L.var_components(D, cnt, tk)
                vc["boot"] = L.var_components_boot(D, cnt, tk)
                tot = vc["sigma2_T"] + vc["sigma2_F"] / 4.0 + vc["sigma2_R"] * vc["mean_inv_m"] / 4.0
                vc["three_level_shares_of_task_mean_var"] = {
                    "task": vc["sigma2_T"] / tot if tot > 0 else float("nan"),
                    "file": (vc["sigma2_F"] / 4.0) / tot if tot > 0 else float("nan"),
                    "rater": (vc["sigma2_R"] * vc["mean_inv_m"] / 4.0) / tot if tot > 0 else float("nan"),
                }
                vc["model_check"] = {
                    "predicted_ci_width_normal": 2.0 * L.Z975 * np.sqrt(tot / vc["K"]),
                    "var_of_task_means": float(vc["v_total"] * vc["K"]),
                    "model_task_mean_var": float(tot),
                }
                # Analytic r-projection relative to observed design (f=4, mean(1/m))
                obs_sd1 = float(np.sqrt(tot))
                vc["analytic_r_width_ratio_vs_obs"] = {
                    f"r{r}": L.design_sd1(vc, 4, float(r)) / obs_sd1 if obs_sd1 > 0 else float("nan")
                    for r in (1, 2, 3, 5, 10, 32, 1000000)
                }
                tab = []
                for f in (4, 8):
                    for r in (3, 5):
                        for K in (25, 40, 60, 100):
                            mde80 = L.mde(vc, K, f, r)
                            hw = L.Z975 * L.design_sd1(vc, f, r) / np.sqrt(K)
                            tab.append({"K": K, "f": f, "r": r, "mde80": mde80, "ci_halfwidth": hw, "ci_width": 2.0 * hw})
                            if snap == "N316":
                                csv_rows.append([frame, name, f, r, K, f"{mde80:.6g}", f"{2.0 * hw:.6g}"])
                vc["mde_table"] = tab
                need = {}
                for f in (4, 8):
                    for r in (3, 5, 1000):
                        k80_cj = L.k_needed(vc, L.EFFECT_CJ, f, r, True)
                        k50_cj = L.k_needed(vc, L.EFFECT_CJ, f, r, False)
                        need[f"f{f}_r{r}"] = {
                            "sd1": L.design_sd1(vc, f, r),
                            "K80_at_0.0029": k80_cj,
                            "K50_at_0.0029": k50_cj,
                            "hundreds_of_tasks_flag_K80_ge_200": bool(k80_cj >= 200),
                            "K80_at_observed": (L.k_needed(vc, vc["mean_d"], f, r, True) if vc["mean_d"] < 0 else None),
                            "K50_at_observed": (L.k_needed(vc, vc["mean_d"], f, r, False) if vc["mean_d"] < 0 else None),
                        }
                vc["tasks_needed"] = need
                out[snap][frame][name] = vc
                if snap == "N316":
                    print("d", frame, name,
                          {k: f"{vc[k]:.3g}" for k in ("sigma2_T", "sigma2_F", "sigma2_R", "share_between_exp74", "mean_d")},
                          need["f4_r3"], flush=True)
    jdump("d_variance_components_mde.json", out)
    with (OUT / "d_mde_table.csv").open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["frame", "arm", "files_per_task_f", "ratings_per_file_r", "K_tasks", "mde80_dRPS", "expected_95ci_width_dRPS"])
        w.writerows(csv_rows)
    return out


# ------------------------------------------------------------------ (e) rater minutes & hour budgets
def parse_minutes(s: str):
    raw = (s or "").strip()
    if not raw:
        return None, "blank"
    cleaned = raw.lower().replace("minutes", "").replace("minute", "").replace("mins", "").replace("min", "").strip()
    cleaned = cleaned.lstrip("~≈").strip()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)", cleaned)
    if m:
        return float(m.group(1)), "number"
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(?:-|to|–)\s*(\d+(?:\.\d+)?)", cleaned)
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2.0, "range_midpoint"
    return None, "unparseable"


def stage_e() -> dict:
    base = L.X72.TTJ_DEFAULT / L.X72.RATINGS_DIR_TTJ
    vals, kinds = [], {}
    total_scored_non_a1 = 0
    for path in sorted(glob.glob(str(base / "*native_main*.csv"))):
        with open(path) as fh:
            for row in csv.DictReader(fh):
                if row.get("source_label") != "main" or row.get("rater_id") == "A1" or not (row.get("final_score_0_5") or "").strip():
                    continue
                total_scored_non_a1 += 1
                v, k = parse_minutes(row.get("minutes_spent", ""))
                kinds[k] = kinds.get(k, 0) + 1
                if v is not None:
                    vals.append(v)
    v = np.asarray(vals, dtype=float)
    med = float(np.median(v)) if len(v) else None
    mn = float(v.mean()) if len(v) else None
    budgets = []
    if med is not None:
        for K_new in (15, 25, 35, 40, 50, 60, 75, 100, 200, 300):
            for f in (4,):
                for r in (2, 3, 5):
                    n_rat = K_new * f * r
                    budgets.append({
                        "K_tasks": K_new, "f_files_per_task": f, "r_ratings_per_file": r,
                        "total_ratings": n_rat,
                        "rater_hours_at_median": round(n_rat * med / 60.0, 2),
                        "rater_hours_at_mean": round(n_rat * mn / 60.0, 2) if mn is not None else None,
                    })
    out = {
        "source": "TTJ Exp 09 committed native_main CSVs (N=251 set), non-A1 scored main rows, minutes_spent column; aggregate only, zero rater names or IDs",
        "total_scored_non_a1_rows_checked": total_scored_non_a1,
        "kinds": kinds,
        "n_with_minutes": int(len(v)),
        "median_minutes": med,
        "mean_minutes": mn,
        "p25_minutes": float(np.percentile(v, 25)) if len(v) else None,
        "p75_minutes": float(np.percentile(v, 75)) if len(v) else None,
        "min_minutes": float(v.min()) if len(v) else None,
        "max_minutes": float(v.max()) if len(v) else None,
        "optional_live_sheet_count": "skipped (offline deterministic CPU run per AGENTS.md no-internet evaluation default)",
        "hour_budgets": budgets,
    }
    jdump("e_rater_minutes.json", out)
    print("e", {k: out[k] for k in ("total_scored_non_a1_rows_checked", "kinds", "n_with_minutes", "median_minutes", "mean_minutes", "p25_minutes", "p75_minutes")}, flush=True)
    return out


# ------------------------------------------------------------------ Verdict assembly
def stage_verdict() -> dict:
    g0 = json.loads((OUT / "g0.json").read_text())
    sa = json.loads((OUT / "a_paired_251_vs_316.json").read_text())
    sb = json.loads((OUT / "b_k_curve.json").read_text())
    sc = json.loads((OUT / "c_rater_curve.json").read_text())
    sd = json.loads((OUT / "d_variance_components_mde.json").read_text())

    per_arm = {}
    for arm in L.RULE_ARMS:
        share = sd["N316"]["loto"][arm]["share_between_exp74"]
        b_pt = sb[arm]["rps"]["b"]
        b_lo = sb[arm]["rps"]["b_lo"]
        b_hi = sb[arm]["rps"]["b_hi"]
        r3_ratio = sc[arm]["ratio_all_over_r"]["r3"]["rps"]
        c1 = bool(share >= 0.70)
        c2 = bool(b_hi < -0.2)
        c3 = bool(r3_ratio > 0.9)
        f1_rater = bool(r3_ratio <= 0.85)
        f1_flat = bool(b_lo <= 0.0 <= b_hi)
        per_arm[arm] = {
            "share_between_exp74": share, "C1_pass_ge_0p70": c1,
            "b_point": b_pt, "b_lo": b_lo, "b_hi": b_hi, "C2_pass_b_hi_lt_minus_0p2": c2,
            "ratio_3_to_all_rps": r3_ratio, "C3_pass_gt_0p90": c3,
            "F1_rater_ratio_le_0p85": f1_rater, "F1_b_ci_includes_0": f1_flat,
            "F1_fires_arm": bool(f1_rater or f1_flat),
        }

    c1_both = all(per_arm[a]["C1_pass_ge_0p70"] for a in L.RULE_ARMS)
    c2_both = all(per_arm[a]["C2_pass_b_hi_lt_minus_0p2"] for a in L.RULE_ARMS)
    c3_both = all(per_arm[a]["C3_pass_gt_0p90"] for a in L.RULE_ARMS)
    f1_any = any(per_arm[a]["F1_fires_arm"] for a in L.RULE_ARMS)

    if not g0["G0_pass"]:
        verdict_str = "INCONCLUSIVE (G0 failed)"
    elif c1_both and c2_both and c3_both and not f1_any:
        verdict_str = "SUPPORTED"
    elif f1_any:
        verdict_str = "REFUTED"
    else:
        verdict_str = "INCONCLUSIVE (NOT SUPPORTED)"

    out = {
        "G0_pass": g0["G0_pass"],
        "rule_arms": list(L.RULE_ARMS),
        "per_arm": per_arm,
        "C1_both_pass": c1_both,
        "C2_both_pass": c2_both,
        "C3_both_pass": c3_both,
        "F1_fires": f1_any,
        "H1_verdict": verdict_str,
        "does_65_rating_increment_help": sa["increment_65_ratings_check"]["plain_answer_rule_arms"],
        "does_65_rating_increment_help_incl_baseline": sa["increment_65_ratings_check"]["plain_answer_all_named"],
    }
    jdump("verdict_summary.json", out)
    print("VERDICT:", verdict_str, "| C1=", c1_both, "C2=", c2_both, "C3=", c3_both, "F1=", f1_any,
          "| 65-rating increment:", out["does_65_rating_increment_help"], flush=True)
    return out


# ------------------------------------------------------------------ Figures (matplotlib, ax.grid(True) everywhere)
def stage_fig() -> list[str]:
    sa = json.loads((OUT / "a_paired_251_vs_316.json").read_text())
    sb = json.loads((OUT / "b_k_curve.json").read_text())
    sc = json.loads((OUT / "c_rater_curve.json").read_text())
    sd = json.loads((OUT / "d_variance_components_mde.json").read_text())

    colors = {
        "ref_gpt41_cemap": "#1f77b4",
        "best_frontier": "#d62728",
        "lev_cemap": "#2ca02c",
        "h4_codex_astra_raw": "#9467bd",
        "H3_astra_raw": "#ff7f0e",
    }
    labels = {
        "ref_gpt41_cemap": "ref_gpt41_cemap (GPT-4.1 ce_map)",
        "best_frontier": "best_frontier (h4_agy_argon raw)",
        "lev_cemap": "lev_cemap (Levenshtein ce_map)",
    }

    # Figure 1: Task learning curve, Rater learning curve, and MDE/Power curve (3 panels)
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.0), dpi=160)

    # Panel A: K-curve (log-log / linear K with fitted power law)
    ax = axes[0]
    Ks = np.array([5, 10, 15, 20, 25], dtype=float)
    K_dense = np.linspace(5.0, 25.0, 100)
    for arm in ("best_frontier", "ref_gpt41_cemap", "lev_cemap"):
        info = sb[arm]["rps"]
        mw = np.array([info["curve"][str(int(k))]["mean_width"] for k in Ks])
        p10 = np.array([info["curve"][str(int(k))]["p10"] for k in Ks])
        p90 = np.array([info["curve"][str(int(k))]["p90"] for k in Ks])
        b, a = info["b"], info["a"]
        ax.plot(Ks, mw, "o", color=colors[arm], markersize=6)
        ax.plot(K_dense, a * (K_dense ** b), "-", color=colors[arm], lw=1.8,
                label=f"{arm}: b={b:.2f} [{info['b_lo']:.2f}, {info['b_hi']:.2f}]")
        ax.fill_between(Ks, p10, p90, color=colors[arm], alpha=0.13)
    ax.set_yscale("log")
    ax.set_xscale("log")
    ax.set_xticks([5, 10, 15, 20, 25])
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.get_xaxis().set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlabel("Number of tasks K (LOTO25 subsets, N=316)")
    ax.set_ylabel("95% task-bootstrap CI width of dRPS vs CONST (log)")
    ax.set_title("(A) Task Learning Curve (width ~ a K^b)")
    ax.grid(True, which="both", alpha=0.35)
    ax.legend(fontsize=7.8, loc="lower left")

    # Panel B: Rater learning curve inside tasks (normalized to r=1 or relative to all)
    ax = axes[1]
    x_pos = np.array([1.0, 2.0, 3.0, 3.16])
    for arm in ("best_frontier", "ref_gpt41_cemap", "lev_cemap"):
        rc = sc[arm]
        w_all = rc["all"]["rps"]["width"]
        ws = [rc[f"r{r}"]["rps"]["mean_width"] / w_all for r in (1, 2, 3)] + [1.0]
        lo_s = [rc[f"r{r}"]["rps"]["width_p2.5"] / w_all for r in (1, 2, 3)] + [1.0]
        hi_s = [rc[f"r{r}"]["rps"]["width_p97.5"] / w_all for r in (1, 2, 3)] + [1.0]
        r3_rat = rc["ratio_all_over_r"]["r3"]["rps"]
        ax.plot(x_pos, ws, "o-", color=colors[arm], lw=1.8,
                label=f"{arm} (Ratio 3->all = {r3_rat:.3f})")
        ax.fill_between(x_pos[:3], lo_s[:3], hi_s[:3], color=colors[arm], alpha=0.13)
        # Analytic projection to r=5, 10
        an = sd["N316"]["loto"][arm]["analytic_r_width_ratio_vs_obs"]
        ax.plot([3.16, 5.0, 10.0], [1.0, an["r5"], an["r10"]], "--", color=colors[arm], lw=1.3, alpha=0.8)
    ax.axhline(1.0, color="black", lw=0.9, ls=":")
    ax.set_xticks([1, 2, 3, 5, 10])
    ax.set_xticklabels(["1", "2", "3\n(3.16=all)", "5\n(proj)", "10\n(proj)"])
    ax.set_xlabel("Ratings per file r (measured 1..all; dashed = analytic)")
    ax.set_ylabel("dRPS CI width relative to observed N=316 (r=all)")
    ax.set_title("(B) Rater Depth Curve Inside Fixed 25 Tasks")
    ax.grid(True, alpha=0.35)
    ax.legend(fontsize=7.8, loc="upper right")

    # Panel C: MDE at 80% power vs K tasks (f=4 files/task, r=3 and r=5)
    ax = axes[2]
    K_grid = np.linspace(15, 450, 200)
    for arm in ("ref_gpt41_cemap", "best_frontier"):
        vc = sd["N316"]["loto"][arm]
        sd_r3 = L.design_sd1(vc, 4, 3.0)
        sd_r5 = L.design_sd1(vc, 4, 5.0)
        mde_r3 = (L.Z975 + L.Z80) * sd_r3 / np.sqrt(K_grid)
        mde_r5 = (L.Z975 + L.Z80) * sd_r5 / np.sqrt(K_grid)
        ax.plot(K_grid, mde_r3, "-", color=colors[arm], lw=1.9, label=f"{arm} MDE80 (f=4, r=3)")
        ax.plot(K_grid, mde_r5, "--", color=colors[arm], lw=1.3, label=f"{arm} MDE80 (f=4, r=5)")
    ax.axhline(0.0029, color="#1f77b4", ls=":", lw=1.4, label="|dRPS|=0.0029 (sealed ref_gpt41_cemap)")
    ax.axhline(abs(sd["N316"]["loto"]["best_frontier"]["mean_d"]), color="#d62728", ls=":", lw=1.4,
               label=f"|dRPS|={abs(sd['N316']['loto']['best_frontier']['mean_d']):.4f} (LOTO best_frontier)")
    ax.set_yscale("log")
    ax.set_xlabel("Number of tasks K (planning projection, f=4 files/task)")
    ax.set_ylabel("Smallest |dRPS vs CONST| detectable at 80% power (log)")
    ax.set_title("(C) Minimum Detectable Effect (80% Power)")
    ax.grid(True, which="both", alpha=0.35)
    ax.legend(fontsize=7.3, loc="upper right")

    fig.suptitle("Cert-Judge Experiment 83 (12-02-2026): Task Count vs Rater Depth & Statistical Power (N=316)", fontsize=11.5, y=1.01)
    fig.tight_layout()
    p1 = OUT / "fig_exp83_learning_curves_and_power.png"
    fig.savefig(p1, bbox_inches="tight")
    plt.close(fig)

    # Figure 2: Paired N=251 vs N=316 dRPS and Three-Level Variance Shares (2 panels)
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0), dpi=160)

    # Panel A: Paired dRPS N=251 vs N=316 for ce_map and frontier raw arms (zoomed near 0 so differences are legible)
    ax = axes[0]
    flip_pts_x, flip_pts_y = [], []
    for frame, marker, alpha in (("loto", "o", 0.8), ("test", "s", 0.8)):
        rows = sa["frames"][frame]["rows"]
        keep = [r for r in rows if r["arm"].endswith(":ce_map") or r["arm"].split(":")[0].startswith(("H2_", "H3_", "h4_"))]
        xs = [r["rps"]["N251"]["point"] for r in keep]
        ys = [r["rps"]["N316"]["point"] for r in keep]
        tau_v = sa["frames"][frame]["kendall"]["rps"]["tau_251_vs_316"]
        ax.scatter(xs, ys, marker=marker, s=34, alpha=alpha,
                   label=f"{frame.upper()} (ce_map + frontier; all-51 tau={tau_v:.3f})")
        for r in rows:
            if r["rps"]["verdict_N251"] != r["rps"]["verdict_N316"]:
                px, py = r["rps"]["N251"]["point"], r["rps"]["N316"]["point"]
                if -0.045 <= px <= 0.045 and -0.045 <= py <= 0.045:
                    flip_pts_x.append(px)
                    flip_pts_y.append(py)
    if flip_pts_x:
        ax.scatter(flip_pts_x, flip_pts_y, s=95, facecolors="none", edgecolors="crimson", lw=1.8,
                   label="Verdict flip (3/51 LOTO, 6/51 TEST)")
    # Call out the two key TEST10 flips cleanly without overlap
    by_test = {r["arm"]: r for r in sa["frames"]["test"]["rows"]}
    p_ref = (by_test["api_gpt_4_1:ce_map"]["rps"]["N251"]["point"], by_test["api_gpt_4_1:ce_map"]["rps"]["N316"]["point"])
    ax.annotate("TEST ref_gpt41_cemap\n(beats -> tie)", p_ref, xytext=(14, -22), textcoords="offset points",
                fontsize=7.8, color="crimson", arrowprops=dict(arrowstyle="->", color="crimson", lw=0.9))
    by_loto = {r["arm"]: r for r in sa["frames"]["loto"]["rows"]}
    p_g54 = (by_loto["api_gpt_5_4:ce_map"]["rps"]["N251"]["point"], by_loto["api_gpt_5_4:ce_map"]["rps"]["N316"]["point"])
    ax.annotate("LOTO gpt_5_4:ce_map\n(loses -> tie)", p_g54, xytext=(14, 8), textcoords="offset points",
                fontsize=7.8, color="crimson", arrowprops=dict(arrowstyle="->", color="crimson", lw=0.9))
    lims = [-0.045, 0.045]
    ax.plot(lims, lims, "k--", lw=1.0, alpha=0.6, label="y = x (no shift)")
    ax.axhline(0, color="gray", lw=0.8, ls=":")
    ax.axvline(0, color="gray", lw=0.8, ls=":")
    ax.set_xlim(lims)
    ax.set_ylim(lims)
    ax.set_xlabel("dRPS vs CONST at N=251 (lower = better)")
    ax.set_ylabel("dRPS vs CONST at N=316 (lower = better)")
    ax.set_title("(A) Paired Old (N=251) vs New (N=316) dRPS")
    ax.grid(True, alpha=0.35)
    ax.legend(fontsize=7.6, loc="upper left")

    # Panel B: Three-level variance shares of task-mean dRPS (LOTO25, N=316)
    ax = axes[1]
    arm_order = ["best_frontier", "h4_codex_astra_raw", "H3_astra_raw", "ref_gpt41_cemap", "lev_cemap"]
    y_idx = np.arange(len(arm_order))
    s_task = np.array([100.0 * sd["N316"]["loto"][a]["three_level_shares_of_task_mean_var"]["task"] for a in arm_order])
    s_file = np.array([100.0 * sd["N316"]["loto"][a]["three_level_shares_of_task_mean_var"]["file"] for a in arm_order])
    s_rate = np.array([100.0 * sd["N316"]["loto"][a]["three_level_shares_of_task_mean_var"]["rater"] for a in arm_order])
    ax.barh(y_idx, s_task, color="#2b5c8f", label="Between-task (sigma2_T)")
    ax.barh(y_idx, s_file, left=s_task, color="#eb8c34", label="Between-file within task (sigma2_F / 4)")
    ax.barh(y_idx, s_rate, left=s_task + s_file, color="#84b59f", label="Within-file rater (sigma2_R * E[1/m] / 4)")
    for k, a in enumerate(arm_order):
        sh74 = 100.0 * sd["N316"]["loto"][a]["share_between_exp74"]
        ax.text(101.5, k, f"Exp74 non-rater: {sh74:.1f}%", va="center", fontsize=8.0)
    ax.set_yticks(y_idx)
    ax.set_yticklabels(arm_order)
    ax.set_xlim(0, 136)
    ax.set_ylim(-0.6, len(arm_order) + 0.35)
    ax.set_xlabel("Share of task-mean variance (%)")
    ax.set_title("(B) 3-Level Variance Split of Task-Mean dRPS (LOTO25, N=316)")
    ax.grid(True, axis="x", alpha=0.35)
    ax.grid(True, axis="y", alpha=0.15)
    ax.legend(fontsize=7.4, loc="upper left", ncol=2, framealpha=0.9)

    fig.suptitle("Cert-Judge Experiment 83 (12-02-2026): Stability from N=251 to N=316 & Variance Hierarchy", fontsize=11.5, y=1.01)
    fig.tight_layout()
    p2 = OUT / "fig_exp83_paired_251_vs_316.png"
    fig.savefig(p2, bbox_inches="tight")
    plt.close(fig)

    print("fig saved:", p1.name, p2.name, flush=True)
    return [str(p1), str(p2)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all")
    args = ap.parse_args()
    t0 = time.time()
    stages = ["g0", "a", "b", "c", "d", "e", "verdict", "fig"] if args.stage == "all" else args.stage.split(",")
    for s in stages:
        globals()[f"stage_{s}"]()
        print(f"stage {s} done at {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
