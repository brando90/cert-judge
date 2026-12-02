#!/usr/bin/env python3
"""Experiment 74 runner (Stage 2): rater depth versus task count, repeated 5-fold CV for Formulations 3 and 4.

harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5. All statistics are deterministic CPU code;
no model call produced any score ($0, no API). ub9sc = "ultimate brando9 scalable coworker".

Default ratings: the frozen live snapshot (public Google Sheets CSV export read once, 12-01-2026) so that
experiments 72, 73 and 74 share identical data. `--live-fetch` re-reads the public sheets (read only).
Nothing with a rater name or a per-rater item row is written to disk.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import csv
import datetime
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp74_lib as L  # noqa: E402

COHORT_ORDER = ["N100_single_random", "N100_single_T05", "N100_single_T08", "N200_T05_T08", "N250", "N251", "N316_live"]
TRACE_COHORTS = ["N100_single_random", "N200_T05_T08", "N250", "N251", "N316_live"]
LIVE = "N316_live"

PINS = [
    ("69b common.py", L.E69B / "scripts/common.py", "92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b"),
    ("68 metrics.py", L.E68 / "scripts/metrics.py", "e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7"),
    ("69B forecasts_all_measured.jsonl", L.E69B / "results/forecasts_all_measured.jsonl", "679ca9e3"),
    ("71B forecasts_api_gpt_4_1_cot.jsonl", L.E71 / "results/forecasts_api_gpt_4_1_cot.jsonl", "774bcd51"),
]


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return None if (math.isnan(f) or math.isinf(f)) else f
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def med(xs):
    xs = [x for x in xs if x is not None and np.isfinite(x)]
    return float(np.median(xs)) if xs else float("nan")


# --------------------------------------------------------------------------- pins and fetch log

def check_pins(ttj: Path) -> dict:
    out = {"files": [], "all_ok": True}
    extra = list(PINS)
    e27 = next((ttj / "experiments").glob("27_*")) / "results"
    e28 = next((ttj / "experiments").glob("28_*")) / "results"
    extra += [
        ("TTJ 27 h3_features_trainval", e27 / "h3_features_trainval_11-24-2026.csv", "2f2e6c5a"),
        ("TTJ 27 h3_features_test", e27 / "h3_features_test_11-24-2026.csv", "50ae8b64"),
        ("TTJ 28 h4_codex_astra", e28 / "h4_codex_astra_11-26-2026.jsonl", "90a9a790"),
        ("TTJ 09 RAW_MANIFEST.json (N=251)", ttj / "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/ratings/RAW_MANIFEST.json", "26884c22"),
    ]
    for name, path, want in extra:
        got = L.sha256_file(path)
        ok = got.startswith(want)
        out["files"].append({"name": name, "expected_prefix": want, "actual_sha256": got, "ok": ok})
        out["all_ok"] &= ok

    def git(repo, *a):
        return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True).stdout.strip()

    cj = "c44586a8706c19c4ab8a8f80bc362df3ee5a51ec"
    anc = subprocess.run(["git", "-C", str(L.REPO), "merge-base", "--is-ancestor", cj, "HEAD"]).returncode == 0
    out["cert_judge_head"] = git(L.REPO, "rev-parse", "HEAD")
    out["cert_judge_pinned_commit_is_ancestor_of_head"] = anc
    out["ttj_head"] = git(ttj, "rev-parse", "HEAD")
    out["ttj_head_matches_pin"] = out["ttj_head"].startswith("0eacee05")
    out["all_ok"] &= anc and out["ttj_head_matches_pin"]
    return out


def fetch_log(snapshot: Path | None, live_manifest: dict | None, cohorts: dict) -> dict:
    if live_manifest is None:
        live_manifest = json.loads(snapshot.with_name(snapshot.stem + "_manifest.json").read_text())
    fetched = live_manifest["fetched_utc"]
    utc = datetime.datetime.strptime(fetched, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    from zoneinfo import ZoneInfo
    pst = utc.astimezone(ZoneInfo("America/Los_Angeles"))
    sheets = live_manifest["sheets"]
    non_a1 = [k for k in sheets if k != "A1"]
    failed = {k: v["error"] for k, v in sheets.items() if v["error"]}
    return {
        "source": "frozen snapshot of the public Google Sheets CSV export (read only)" if snapshot else "live fetch in this run",
        "snapshot_file_sha256": L.sha256_file(snapshot) if snapshot else None,
        "fetched_utc": fetched,
        "fetched_pacific": pst.strftime("%m-%d-%Y %H:%M:%S %Z"),
        "sheets_listed": len(sheets),
        "sheets_listed_non_A1": len(non_a1),
        "sheets_fetched_ok": len(sheets) - len(failed),
        "sheets_failed": failed,
        "sheets_with_at_least_one_score": sorted(k for k in non_a1 if sheets[k]["scored"] > 0),
        "sheets_zero_scores": sorted(k for k in non_a1 if sheets[k]["scored"] == 0 and not sheets[k]["error"]),
        "per_rater_id_scored_counts": {k: sheets[k]["scored"] for k in non_a1 if sheets[k]["scored"] > 0},
        "total_non_A1_scored": live_manifest.get("total_non_a1"),
        "denominator_cells_non_A1_sheets": 100 * len(non_a1),
        "denominator_cells_accessible_non_A1": 100 * (len(non_a1) - len([k for k in failed if k != "A1"])),
        "fraction_scored_of_all_cells": live_manifest.get("total_non_a1", 0) / (100 * len(non_a1)),
        "cohort_rater_id_counts": {n: c.rater_id_counts for n, c in cohorts.items()},
        "cohort_n_ratings": {n: c.n_ratings for n, c in cohorts.items()},
        "cohort_mean_raters_per_item": {n: c.n_ratings / c.n for n, c in cohorts.items()},
        "cohort_raters_per_item_distribution": {n: {int(k): int(v) for k, v in zip(*np.unique(c.m, return_counts=True))} for n, c in cohorts.items()},
    }


# --------------------------------------------------------------------------- derived tables

def derive_trace(analysis: dict, cohorts: dict) -> list[dict]:
    rows = []
    for cn in [c for c in COHORT_ORDER if c in analysis]:
        coh = cohorts[cn]
        for frame in ("test", "loto"):
            for arm in L.ARMS:
                for metric in L.METRICS:
                    r = analysis[cn][frame][arm][metric]
                    rows.append({
                        "cohort": cn, "n_ratings": coh.n_ratings, "mean_raters_per_item": coh.n_ratings / coh.n,
                        "frame": frame, "K_tasks": 10 if frame == "test" else 25, "arm": arm, "metric": metric,
                        "point": r["point"], "one_lo": r["one"]["lo"], "one_hi": r["one"]["hi"], "one_width": r["one"]["width"],
                        "two_lo": r["two"]["lo"] if r["two"] else None, "two_hi": r["two"]["hi"] if r["two"] else None,
                        "two_width": r["two"]["width"] if r["two"] else None,
                        "share_within": r["decomp"]["share_within"] if r.get("decomp") else None,
                        "share_between": r["decomp"]["share_between"] if r.get("decomp") else None,
                        "decomp_method": r["decomp"]["method"] if r.get("decomp") else None,
                    })
    return rows


def tighter_label(ratio: float) -> str:
    if ratio <= 0.85:
        return "materially tighter"
    if ratio < 0.95:
        return "modestly tighter"
    return "task-limited / unchanged"


def derive_width_ratio(analysis: dict) -> list[dict]:
    rows = []
    for frame in ("test", "loto"):
        for arm in L.ARMS:
            for metric in L.METRICS:
                a = analysis[LIVE][frame][arm][metric]["one"]["width"]
                b = analysis["N250"][frame][arm][metric]["one"]["width"]
                ratio = a / b if b else float("nan")
                rows.append({"frame": frame, "arm": arm, "metric": metric, "width_N250": b, "width_N316": a, "width_ratio_N316_over_N250": ratio,
                             "label": tighter_label(ratio) if np.isfinite(ratio) else None})
    return rows


def derive_m_projection(analysis: dict, cohort: str, m_obs: float) -> list[dict]:
    rows = []
    for frame in ("test", "loto"):
        for arm in L.ARMS:
            for metric in L.METRICS:
                r = analysis[cohort][frame][arm][metric]
                dec = r["decomp"]
                w_one = r["one"]["width"]
                row = {"frame": frame, "K_tasks": 10 if frame == "test" else 25, "arm": arm, "metric": metric, "m_observed": m_obs,
                       "width_one_stage_observed": w_one, "share_within": dec["share_within"], "share_between": dec["share_between"],
                       "method": dec["method"], "approximate_m_scaling": dec["v_within_m1"] is None}
                for m in (10, 32):
                    ratio = L.width_ratio_m(dec, m, m_obs)
                    row[f"predicted_width_ratio_m{m}"] = ratio
                    row[f"predicted_width_m{m}"] = w_one * ratio
                    v_lit = dec["v_total"]
                    v_w_new = (dec["v_within_m1"] / m) if dec["v_within_m1"] is not None else dec["v_within"] * m_obs / m
                    row[f"literal_two_stage_ratio_m{m}"] = math.sqrt((v_lit + v_w_new) / (v_lit + dec["v_within"])) if (v_lit + dec["v_within"]) > 0 else float("nan")
                fr = L.width_floor_ratio(dec)
                row["predicted_width_ratio_m_inf"] = fr
                rows.append(row)
    return rows


def derive_k(ks: dict, analysis: dict) -> dict:
    """Task-count scaling, K*, and power (measured for K<=25, planning projection beyond; never mixed)."""
    out = {"beta": {}, "table": [], "kstar": [], "hypothetical_effect": []}
    for arm, byM in ks.items():
        out["beta"][arm] = {m: L.fit_beta(c) for m, c in byM.items() if len(c) == len(L.K_GRID_EMP)}
        for metric, curve in byM.items():
            if len(curve) != len(L.K_GRID_EMP):
                continue
            w10 = curve[10]["mean_width"]
            for K in L.K_GRID_EMP:
                c = curve[K]
                out["table"].append({"kind": "measured_empirical_subsets", "arm": arm, "metric": metric, "K": K, "n_subsets": c["n_subsets"],
                                     "mean_width": c["mean_width"], "median_width": c["median_width"], "p10_width": c["p10_width"],
                                     "p90_width": c["p90_width"], "width_ratio_vs_K10": c["mean_width"] / w10,
                                     "power_ci_hi_lt0": c["power_ci_hi_lt0"]})
            if metric in ("rps", "ce", "tvd"):
                mu = analysis[LIVE]["loto"][arm][metric]["point"]
                w25 = curve[25]["mean_width"]
                for p in L.planning_projection(w25, mu, L.K_FIG_PROJ):
                    out["table"].append({"kind": "planning_projection", "arm": arm, "metric": metric, "K": p["K"], "n_subsets": None,
                                         "mean_width": p["width"], "median_width": None, "p10_width": None, "p90_width": None,
                                         "width_ratio_vs_K10": p["width"] / w10, "power_ci_hi_lt0": p["power"]})
                # K*
                beta = out["beta"][arm][metric]
                grid = [(K, "measured", curve[K]["mean_width"] / w10, curve[K]["power_ci_hi_lt0"]) for K in L.K_GRID_EMP]
                for p in L.planning_projection(w25, mu, L.K_GRID_PROJ):
                    grid.append((p["K"], "planning_projection", p["width"] / w10, p["power"]))
                half = next(((K, kind) for K, kind, r, _ in grid if r <= 0.5), (None, None))
                pw = next(((K, kind) for K, kind, _, p in grid if p >= 0.8), (None, None))
                k80 = L.k_star_power(w25, mu)
                out["kstar"].append({
                    "arm": arm, "metric": metric, "effect_mu_LOTO25": mu, "beta": beta, "width_K10": w10, "width_K25": w25,
                    "K_half_grid": half[0], "K_half_grid_kind": half[1],
                    "K_half_continuous_fitted_beta": (10.0 * 0.5 ** (1.0 / beta)) if beta < 0 else None,
                    "K_half_continuous_sqrt_law": 40.0,
                    "K_power80_grid": pw[0], "K_power80_grid_kind": pw[1],
                    "K_power80_continuous_sqrt_law": None if math.isinf(k80) else k80,
                    "effect_below_zero": mu < 0,
                })
                if metric == "rps":
                    se25 = w25 / (2 * L.Z975)
                    for eps in (0.0025, 0.005, 0.025):
                        k = (L.Z975 + L.Z80) ** 2 * se25 ** 2 * 25.0 / eps ** 2
                        pg = next((K for K in L.K_GRID_EMP + L.K_GRID_PROJ if L.power_normal(-eps, se25 * math.sqrt(25.0 / K)) >= 0.8), None)
                        out["hypothetical_effect"].append({"arm": arm, "assumed_dRPS": -eps, "K_power80_continuous_sqrt_law": k, "K_power80_grid": pg,
                                                           "power_at_K10": L.power_normal(-eps, se25 * math.sqrt(25.0 / 10)),
                                                           "power_at_K25": L.power_normal(-eps, se25)})
    return out


def evaluate_hypotheses(analysis: dict, mproj: list[dict], kd: dict, cv_sum: dict) -> dict:
    P = L.PRIMARY_ARMS
    H = {}
    # shares for dRPS at N316 (LOTO 25 tasks and sealed test 10 tasks)
    share = {fr: {a: analysis[LIVE][fr][a]["rps"]["decomp"]["share_between"] for a in L.ARMS} for fr in ("loto", "test")}
    ratio32 = {fr: {a: next(r for r in mproj if r["frame"] == fr and r["arm"] == a and r["metric"] == "rps")["predicted_width_ratio_m32"] for a in L.ARMS} for fr in ("loto", "test")}
    ratio10 = {fr: {a: next(r for r in mproj if r["frame"] == fr and r["arm"] == a and r["metric"] == "rps")["predicted_width_ratio_m10"] for a in L.ARMS} for fr in ("loto", "test")}
    lit32 = {fr: {a: next(r for r in mproj if r["frame"] == fr and r["arm"] == a and r["metric"] == "rps")["literal_two_stage_ratio_m32"] for a in L.ARMS} for fr in ("loto", "test")}
    beta_rps = {a: kd["beta"][a]["rps"] for a in L.ARMS}
    beta_sp = {a: kd["beta"][a].get("spearman") for a in P}
    # H1
    h1 = {fr: {a: share[fr][a] for a in L.H1_ARMS} for fr in ("loto", "test")}
    h1_pass = {fr: all(v >= 0.75 for v in h1[fr].values()) for fr in h1}
    H["H1"] = {"between_task_share_dRPS": h1, "pass_by_frame": h1_pass,
               "verdict": "HOLDS" if all(h1_pass.values()) else ("PARTIAL (one frame)" if any(h1_pass.values()) else "DOES NOT HOLD")}
    # H2
    h2 = {fr: {a: ratio32[fr][a] for a in P} for fr in ("loto", "test")}
    h2_pass = {fr: all(v > 0.85 for v in h2[fr].values()) for fr in h2}
    H["H2"] = {"predicted_width_ratio_m32_dRPS": h2, "pass_by_frame_all_primary_arms": h2_pass,
               "median_by_frame": {fr: med(list(h2[fr].values())) for fr in h2},
               "verdict": "HOLDS" if all(h2_pass.values()) else ("PARTIAL" if any(h2_pass.values()) or any(med(list(h2[fr].values())) > 0.85 for fr in h2) else "DOES NOT HOLD")}
    # H3
    ks = {r["arm"]: r for r in kd["kstar"] if r["metric"] == "rps"}
    cemap_arms = ["api_gpt_4_1:ce_map", "api_gpt_5_4:ce_map", "snap_qwen3_8b:ce_map", "api_gpt_4_1_cot:ce_map", L.ENS]
    frontier = ["H3_astra_native_probs:native", "h4_codex_astra:native"]
    beta_in = lambda b: b is not None and -0.65 <= b <= -0.35
    h3a = {"rps": {a: beta_rps[a] for a in P}, "spearman": beta_sp}
    h3a_pass = {"rps": sum(beta_in(b) for b in h3a["rps"].values()), "spearman": sum(beta_in(b) for b in h3a["spearman"].values())}
    k_half = {a: ks[a]["K_half_continuous_fitted_beta"] for a in P}
    h3b_pass = sum(1 for v in k_half.values() if v is not None and 30 <= v <= 50)
    k80 = {a: ks[a]["K_power80_continuous_sqrt_law"] for a in cemap_arms + frontier}
    h3c = {a: (k80[a] is not None and k80[a] <= 15) for a in frontier}
    h3_ok_a = h3a_pass["rps"] == len(P) and h3a_pass["spearman"] == len(P)
    h3_ok_b = h3b_pass == len(P)
    H["H3"] = {"beta_rps": h3a["rps"], "beta_spearman": h3a["spearman"], "n_arms_beta_in_range": h3a_pass,
               "median_beta_rps": med(list(h3a["rps"].values())), "median_beta_spearman": med(list(h3a["spearman"].values())),
               "K_half_continuous_fitted_beta": k_half, "n_arms_K_half_in_30_50": h3b_pass,
               "K_power80_continuous_observed_effect": k80, "frontier_K_power80_le_15": h3c,
               "components": {"a_beta_in_range_all_arms": h3_ok_a, "b_K_half_in_30_50_all_arms": h3_ok_b, "c_frontier_power80_by_15": all(h3c.values())},
               "verdict": "HOLDS" if (h3_ok_a and h3_ok_b and all(h3c.values())) else ("DOES NOT HOLD" if not (h3_ok_a or h3_ok_b or any(h3c.values())) else "PARTIAL")}
    # H4 and CV
    H["H4"] = {}
    for n, cs in cv_sum.items():
        pooled = cs["pooled"]
        a = pooled["rps_3_minus_pearson_3"]["rps"]
        b = pooled["rps_3_minus_rps_4"]["rps"]
        per_judge_a = {j: cs["per_judge"][j]["rps_3_minus_pearson_3"]["rps"]["verdict"] for j in cs["per_judge"]}
        per_judge_b = {j: cs["per_judge"][j]["rps_3_minus_rps_4"]["rps"]["verdict"] for j in cs["per_judge"]}
        a_ok = a["verdict"] == "first_beats"
        b_tie = b["verdict"] == "tie"
        H["H4"][n] = {"rps3_minus_pearson3_pooled": a, "rps3_minus_rps4_pooled": b, "rps_selection_beats_pearson_under_3": a_ok,
                      "formulations_3_and_4_tied": b_tie, "per_judge_rps3_vs_pearson3": per_judge_a, "per_judge_rps3_vs_rps4": per_judge_b,
                      "verdict": "HOLDS" if (a_ok and b_tie) else ("PARTIAL" if (a_ok or b_tie) else "DOES NOT HOLD")}
    # SUPPORTS rule (task-count bottleneck claim)
    c1 = {fr: med([share[fr][a] for a in P]) for fr in ("loto", "test")}
    c2 = {fr: med([ratio32[fr][a] for a in P]) for fr in ("loto", "test")}
    c3 = med([beta_rps[a] for a in P])
    c1_ok = all(v >= 0.70 for v in c1.values())
    c2_ok = all(v > 0.85 for v in c2.values())
    c3_ok = -0.65 <= c3 <= -0.35
    within = {fr: 1 - c1[fr] for fr in c1}
    refutes = (within["loto"] > 0.30) and (c2["loto"] <= 0.85)
    verdict = "SUPPORTS" if (c1_ok and c2_ok and c3_ok) else ("REFUTES task-only bottleneck (supports more raters)" if refutes else "NEITHER (mixed: SUPPORTS rule not met, REFUTES rule not met)")
    H["SUPPORTS_rule"] = {"C1_median_between_task_share": c1, "C1_pass": c1_ok, "C2_median_predicted_width_ratio_m32": c2, "C2_pass": c2_ok,
                          "C3_median_beta_rps": c3, "C3_pass": c3_ok, "within_share_median": within, "refutes_rule_fired": refutes,
                          "literal_two_stage_ratio_m32_median": {fr: med([lit32[fr][a] for a in P]) for fr in lit32},
                          "verdict": verdict}
    return H


# --------------------------------------------------------------------------- figure

def make_figure(path: Path, analysis, kd, mproj):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6"]
    markers = ["o", "s", "^", "D", "v", "P", "X"]
    P = L.PRIMARY_ARMS
    ink, ink2 = "#0b0b0b", "#52514e"
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.6), facecolor="#fcfcfb")
    for ax in axes:
        ax.set_facecolor("#fcfcfb")
        ax.grid(True, color="#e3e2dd", linewidth=0.8)
        ax.tick_params(colors=ink2)
        for sp in ax.spines.values():
            sp.set_color("#c3c2b7")
    # Panel 1: dRPS CI width (25-task LOTO) versus ratings per item
    ax = axes[0]
    for i, a in enumerate(P):
        xs, ys = [], []
        for cn in [c for c in TRACE_COHORTS if c in analysis]:
            n = {"N100_single_random": 1.0, "N200_T05_T08": 2.0, "N250": 2.5, "N251": 2.51, LIVE: 3.16}[cn]
            xs.append(n)
            ys.append(analysis[cn]["loto"][a]["rps"]["one"]["width"])
        ax.plot(xs, ys, color=colors[i], marker=markers[i], lw=1.8, ms=6, label=a)
        r = next(r for r in mproj if r["frame"] == "loto" and r["arm"] == a and r["metric"] == "rps")
        px = [3.16, 10, 32]
        py = [ys[-1], r["predicted_width_m10"], r["predicted_width_m32"]]
        ax.plot(px, py, color=colors[i], marker=markers[i], mfc="none", lw=1.5, ls="--", ms=6)
    ax.axvspan(3.3, 40, color="#efeeea", alpha=0.7, zorder=0)
    ax.text(3.5, ax.get_ylim()[1] * 0.97, "projection (m = 10, 32)", color=ink2, fontsize=9, va="top")
    ax.set_xscale("log")
    ax.set_xticks([1, 2, 3.16, 10, 32])
    ax.set_xticklabels(["1\nN=100", "2\nN=200", "3.16\nN=316", "10", "32"])
    ax.set_xlabel("ratings per item (same 25 tasks); solid = measured, dashed hollow = projected", color=ink2)
    ax.set_ylabel("95% CI width of dRPS vs CONST (25-task LOTO)", color=ink2)
    ax.set_title("Rater depth: no narrowing, measured or projected", color=ink, fontsize=11, loc="left")
    # Panel 2: width versus K
    ax = axes[1]
    for i, a in enumerate(P):
        meas = [r for r in kd["table"] if r["arm"] == a and r["metric"] == "rps" and r["kind"] == "measured_empirical_subsets"]
        proj = [r for r in kd["table"] if r["arm"] == a and r["metric"] == "rps" and r["kind"] == "planning_projection" and r["K"] <= 60]
        ax.plot([r["K"] for r in meas], [r["mean_width"] for r in meas], color=colors[i], marker=markers[i], lw=1.8, ms=6)
        k25 = [r for r in meas if r["K"] == 25][0]
        ax.plot([25] + [r["K"] for r in proj], [k25["mean_width"]] + [r["mean_width"] for r in proj], color=colors[i], marker=markers[i], mfc="none", lw=1.5, ls="--", ms=6)
    ax.axvspan(25.5, 61, color="#efeeea", alpha=0.7, zorder=0)
    ax.text(26.5, ax.get_ylim()[1] * 0.97, "planning projection (1/sqrt(K))", color=ink2, fontsize=9, va="top")
    ax.set_xlabel("number of tasks K (measured: random subsets of the 25 tasks, 200 each)", color=ink2)
    ax.set_ylabel("mean 95% CI width of dRPS vs CONST", color=ink2)
    ax.set_title("Task count: width falls with K", color=ink, fontsize=11, loc="left")
    # Panel 3: power
    ax = axes[2]
    for i, a in enumerate(P):
        meas = [r for r in kd["table"] if r["arm"] == a and r["metric"] == "rps" and r["kind"] == "measured_empirical_subsets"]
        proj = [r for r in kd["table"] if r["arm"] == a and r["metric"] == "rps" and r["kind"] == "planning_projection" and r["K"] <= 60]
        ax.plot([r["K"] for r in meas], [r["power_ci_hi_lt0"] for r in meas], color=colors[i], marker=markers[i], lw=1.8, ms=6)
        k25 = [r for r in meas if r["K"] == 25][0]
        ax.plot([25] + [r["K"] for r in proj], [k25["power_ci_hi_lt0"]] + [r["power_ci_hi_lt0"] for r in proj], color=colors[i], marker=markers[i], mfc="none", lw=1.5, ls="--", ms=6)
    ax.axhline(0.8, color=ink2, lw=1.0, ls=":")
    ax.text(5.5, 0.82, "80% power", color=ink2, fontsize=9)
    ax.axvspan(25.5, 61, color="#efeeea", alpha=0.7, zorder=0)
    ax.set_ylim(-0.03, 1.03)
    ax.set_xlabel("number of tasks K", color=ink2)
    ax.set_ylabel("power: share of subsets with CI hi < 0 (dRPS vs CONST)", color=ink2)
    ax.set_title("Task count: power (effect = observed LOTO dRPS)", color=ink, fontsize=11, loc="left")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, fontsize=9, labelcolor=ink2)
    fig.suptitle("Experiment 74 (12-01-2026): rater depth versus task count, 316 live VeriBench ratings. "
                 "harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5 (statistics are CPU code, no model call)",
                 color=ink, fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.1, 1, 0.95))
    fig.savefig(path, dpi=150)
    plt.close(fig)


# --------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--snapshot", default="/var/lib/agent/scratch/AT-3781/ratings_live_12-01.csv")
    ap.add_argument("--live-fetch", action="store_true", help="re-read the public Google Sheets (read only) instead of the frozen snapshot")
    ap.add_argument("--live-save", default=None, help="optional path OUTSIDE the repo to save the freshly fetched rows")
    ap.add_argument("--ttj", default=str(L.TTJ))
    ap.add_argument("--out", default=str(L.EXP / "results"))
    ap.add_argument("--B", type=int, default=L.B_DEFAULT)
    ap.add_argument("--subsets", type=int, default=200)
    ap.add_argument("--corr-subsets", type=int, default=200)
    ap.add_argument("--no-cv", action="store_true")
    ap.add_argument("--cohorts", default=None, help="debug only: comma list of cohorts to analyse (must include N250 and N316_live)")
    ap.add_argument("--allow-pin-mismatch", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    ttj = Path(args.ttj)

    pins = check_pins(ttj)
    if not pins["all_ok"] and not args.allow_pin_mismatch:
        print(json.dumps(pins, indent=1))
        raise SystemExit("pin mismatch: refusing to run (use --allow-pin-mismatch to record and continue)")

    n250, n251 = L.rows_n250(), L.rows_n251(ttj)
    if args.live_fetch:
        live, man = L.fetch_live_rows(ttj / "experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/README.md")
        snap = None
        if args.live_save:
            sp = Path(args.live_save).resolve()
            assert L.REPO not in sp.parents, "do not save rater rows inside the repo"
            with open(sp, "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["rater", "item_id", "task_folder", "candidate_file", "score"])
                for r in live:
                    w.writerow([r["rater_id"], r["item_id"], "", r["candidate_file"], r["final_score_0_5"]])
    else:
        snap = Path(args.snapshot)
        live, man = L.rows_snapshot(snap), None
    cohort_rows = L.make_cohort_rows(n250, n251, live)
    cohorts = {n: L.Cohort(n, cohort_rows[n]) for n in COHORT_ORDER}
    ids = cohorts[LIVE].item_ids
    assert all(c.item_ids == ids and c.n == 100 and len(c.tasks) == 25 for c in cohorts.values()), "item/task sets differ across cohorts"
    # the N=200 cohort (T05+T08 from N250) must equal the T05+T08 ratings inside the live snapshot
    live200 = L.Cohort("chk", [r for r in live if r["rater_id"] in ("T05", "T08")])
    assert [sorted(a) for a in live200.ratings] == [sorted(a) for a in cohorts["N200_T05_T08"].ratings], "T05/T08 differ between N250 and live"
    flog = fetch_log(snap, man, cohorts)
    flog["pins"] = pins
    (out / "pins_and_fetch_log.json").write_text(json.dumps(clean(flog), indent=1) + "\n")
    with open(out / "item_histograms_N316.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["item_id", "task", "n0", "n1", "n2", "n3", "n4", "n5"])
        w.writeheader()
        w.writerows(cohorts[LIVE].histogram_rows())

    fc = L.load_forecasts(ids, ttj)
    frames, analysis = {}, {}
    run_cohorts = args.cohorts.split(",") if args.cohorts else COHORT_ORDER
    for cn in run_cohorts:
        print(f"[{time.time() - t0:6.0f}s] cohort {cn}: fitting frames", flush=True)
        frames[cn] = L.build_frames(cohorts[cn], fc)
        two = not cn.startswith("N100")
        analysis[cn] = {fr: frames[cn][fr].analyze(L.ARMS, B=args.B, two_stage=two) for fr in ("test", "loto")}
        print(f"[{time.time() - t0:6.0f}s] cohort {cn}: analysed", flush=True)

    print(f"[{time.time() - t0:6.0f}s] task-count scaling", flush=True)
    ks = L.kscale(frames[LIVE]["loto"], L.ARMS, ("rps", "ce", "tvd", "spearman", "pearson"), S=args.subsets, B=args.B,
                  corr_arms=L.PRIMARY_ARMS, S_corr=args.corr_subsets)
    kd = derive_k(ks, analysis)
    trace = derive_trace(analysis, cohorts)
    wr = derive_width_ratio(analysis)
    mproj = derive_m_projection(analysis, LIVE, cohorts[LIVE].n_ratings / 100.0)
    mproj250 = derive_m_projection(analysis, "N250", cohorts["N250"].n_ratings / 100.0)

    cv_sum = {}
    if not args.no_cv:
        for cn in ("N250", LIVE):
            print(f"[{time.time() - t0:6.0f}s] repeated 5-fold CV on {cn}", flush=True)
            cv = L.cv_run(cohorts[cn], fc)
            cv_sum[cn] = L.cv_summarize(cv, args.B)
            cv_sum[cn]["mean_test_loss_per_arm_pooled"] = {
                a: {m: float(np.mean([np.nanmean(cv["loss"][j][a][m], axis=0).mean() for j in L.CV_JUDGES])) for m in ("rps", "ce", "tvd")} for a in L.CV_ARMS}
            cv_sum[cn]["mean_test_loss_per_judge_arm"] = {
                j: {a: {m: float(np.nanmean(cv["loss"][j][a][m])) for m in ("rps", "ce", "tvd")} for a in L.CV_ARMS} for j in L.CV_JUDGES}
    hyp = evaluate_hypotheses(analysis, mproj, kd, cv_sum) if cv_sum else {}

    # ---- write aggregates (no rater id, no per-rater row)
    def dump(name, obj):
        (out / name).write_text(json.dumps(clean(obj), indent=1) + "\n")

    def dump_csv(name, rows):
        if not rows:
            return
        keys = list(rows[0].keys())
        with open(out / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            for r in clean(rows):
                w.writerow({k: ("" if r[k] is None else r[k]) for k in keys})

    dump("analysis_by_cohort.json", analysis)
    dump_csv("ci_trace_by_cohort.csv", trace)
    dump_csv("width_ratio_N316_over_N250.csv", wr)
    dump_csv("m_projection_N316.csv", mproj)
    dump_csv("m_projection_N250.csv", mproj250)
    dump_csv("k_scaling_and_power.csv", kd["table"])
    dump_csv("k_star.csv", kd["kstar"])
    dump_csv("hypothetical_effect_power.csv", kd["hypothetical_effect"])
    dump("k_scaling.json", {"beta": kd["beta"], "raw": ks})
    if cv_sum:
        dump("cv_formulation.json", cv_sum)
        dump("hypotheses.json", hyp)
    make_figure(out / "fig_variance_and_power_316.png", analysis, kd, mproj)
    meta = {"harness": "Claude Code subagent for ub9sc", "model": "claude-sonnet-5-5",
            "note": "all statistics are deterministic CPU code, no model call produced any score; cost $0",
            "python": sys.version, "numpy": np.__version__, "B": args.B, "seed": L.SEED, "subsets_per_K": args.subsets,
            "corr_subsets_per_K": args.corr_subsets, "wall_seconds": time.time() - t0,
            "run_date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    import scipy
    import matplotlib
    meta.update(scipy=scipy.__version__, matplotlib=matplotlib.__version__)
    dump("run_meta.json", meta)
    print(f"[{time.time() - t0:6.0f}s] done", flush=True)


if __name__ == "__main__":
    main()
