#!/usr/bin/env python3
"""Exp 82 (12-02-2026): proxy-metric search with task-level nested selection on 316 VeriBench human ratings.

Deterministic CPU code, no model call. Implements PREREG sections 5 and 6: 20x5 nested task-level CV (inner 5-fold
selection on outer-train tasks only), the Exp 69C sealed split (selection on the 15 non-test tasks), max-|t| and Holm
multiplicity control over the fixed primary candidates, selection regret, permutation control, H1/F1 and H2/F2 decisions.
Outputs: results/e82_results.json, results/tables.md, results/ranked_candidates.csv, results/forest_e82.png.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e82lib as L  # noqa: E402

EXP = L.EXP
RES = EXP / "results"
BRIDGE = L.REPO / "experiments/70_proper_scoring_proxy_target_alignment_and_selection_start_26Nov2026/results/study4_native_main_bridge.csv"
BRIDGE_TO_CAND = {"H2_astra": "H2_astra|ce_map", "H2_opus": "H2_opus|ce_map", "H3_astra_native_probs": "H3_astra_native_probs|ce_map",
                  "edit_similarity": "edit_similarity_seqmatcher|ce_map", "length_ratio_capped": "length_ratio_capped|ce_map",
                  "seeded_random_uniform": "seeded_random_uniform|ce_map"}
STRONG_TESTS = "test_pass_frac|ce_map"
CONST_NAME, UNIFORM_NAME = "CONST", "UNIFORM"
G = {}


def _init(counts_override=None):
    d = L.Data(counts_override)
    G["d"] = d
    G["fit"] = L.Fitter(d)
    G["outer"] = L.outer_partitions(d.all_tasks)
    G["sealed"] = L.sealed_partitions(d.nontest_tasks)


def run_candidate(cand: dict) -> dict:
    """Nested-CV outer forecasts and inner criteria, plus sealed-split criterion and test forecast, for one candidate."""
    d, fit = G["d"], G["fit"]
    F = np.zeros((L.R_OUTER, d.n, 6))
    inner = np.zeros((L.R_OUTER, L.K_OUTER))
    for r, folds in enumerate(G["outer"]):
        for k, test_t in enumerate(folds):
            train_t = sorted(t for t in d.all_tasks if t not in test_t)
            inner[r, k] = L.cv_criterion(fit, cand, L.inner_partition(train_t, r, k), train_t)
            te = d.items_of(test_t)
            F[r, te] = fit.fit(cand, d.items_of(train_t))(te)
    s_crit = float(np.mean([L.cv_criterion(fit, cand, folds, d.nontest_tasks) for folds in G["sealed"]]))
    te = d.items_of(d.test_tasks)
    S = fit.fit(cand, d.items_of(d.nontest_tasks))(te)
    return {"name": cand["name"], "F": F, "inner": inner, "sealed_crit": s_crit, "sealed_F": S}


def baseline_forecasts(d: L.Data, which: str):
    import metrics as M
    F = np.zeros((L.R_OUTER, d.n, 6))
    for r, folds in enumerate(G["outer"]):
        for test_t in folds:
            te = d.items_of(test_t)
            tr = d.items_of([t for t in d.all_tasks if t not in test_t])
            F[r, te] = M.fit_const([d.rl[i] for i in tr])(np.zeros(len(te))) if which == CONST_NAME else np.full((len(te), 6), 1 / 6)
    te = d.items_of(d.test_tasks)
    if which == CONST_NAME:
        S = M.fit_const([d.rl[i] for i in d.items_of(d.nontest_tasks)])(np.zeros(len(te)))
        S10 = M.fit_const([d.rl[i] for i in d.items_of(d.train_tasks)])(np.zeros(len(te)))
    else:
        S = S10 = np.full((len(te), 6), 1 / 6)
    return F, S, S10


def task_losses_cv(F: np.ndarray, d: L.Data) -> dict:
    """Per-task loss averaged over the 20 repeats (each task is in the outer test exactly once per repeat)."""
    acc = {k: np.zeros(len(d.all_tasks)) for k in ("rps", "ce", "tvd")}
    for r in range(F.shape[0]):
        Lr = L.losses(F[r], d.C)
        for k in acc:
            acc[k] += L.per_task(Lr[k], d.tasks, d.all_tasks)
    return {k: v / F.shape[0] for k, v in acc.items()}


def task_losses_sealed(S: np.ndarray, d: L.Data) -> dict:
    te = d.items_of(d.test_tasks)
    Lr = L.losses(S, d.C[te])
    return {k: L.per_task(Lr[k], d.tasks[te], d.test_tasks) for k in ("rps", "ce", "tvd")}


def select(res: dict, pool: list[str]) -> tuple[np.ndarray, Counter, list]:
    """P* per outer fold = argmin inner criterion over pool (ties: name order); returns the P* outer forecasts."""
    d = G["d"]
    pool = sorted(pool)
    I = np.stack([res[c]["inner"] for c in pool])  # (n_pool, R, K)
    F = np.zeros((L.R_OUTER, d.n, 6))
    picks = []
    for r, folds in enumerate(G["outer"]):
        for k, test_t in enumerate(folds):
            c = pool[int(np.argmin(I[:, r, k]))]
            picks.append(c)
            te = d.items_of(test_t)
            F[r, te] = res[c]["F"][r, te]
    return F, Counter(picks), picks


def select_sealed(res: dict, pool: list[str]) -> str:
    pool = sorted(pool)
    return pool[int(np.argmin([res[c]["sealed_crit"] for c in pool]))]


def ev_avg(F: np.ndarray) -> np.ndarray:
    return (F @ np.arange(6)).mean(0)


def permutation_control(cand: dict, seed: int) -> np.ndarray:
    d = G["d"]
    perm = np.random.default_rng(seed).permutation(d.n)
    cols = {k: v[perm] for k, v in d.cols.items()}
    probs = {k: v[perm] for k, v in d.probs.items()}
    fit = L.Fitter(d, cols, probs)
    F = np.zeros((L.R_OUTER, d.n, 6))
    for r, folds in enumerate(G["outer"]):
        for test_t in folds:
            te = d.items_of(test_t)
            F[r, te] = fit.fit(cand, d.items_of([t for t in d.all_tasks if t not in test_t]))(te)
    return task_losses_cv(F, d)["rps"]


def _perm_worker(args):
    return permutation_control(*args)


def bridge_picks(names_ok: set[str]) -> dict:
    rows = list(csv.DictReader(BRIDGE.open(newline="")))
    out = {}
    for idx in ("C_ms_gold", "P_e42_fullcov_brier", "P_dsti_proper"):
        for label, keep in (("llm_only", lambda r: not r["proxy_ref_config"].startswith("ctl|")), ("with_controls", lambda r: True)):
            rr = sorted([r for r in rows if keep(r)], key=lambda r: (-float(r[idx]), r["judge"]))
            pick = rr[0]["judge"]
            out[f"{idx}|{label}"] = {"judge": pick, "value": float(rr[0][idx]), "candidate": BRIDGE_TO_CAND[pick],
                                     "is_control": rr[0]["proxy_ref_config"].startswith("ctl|"),
                                     "ties_at_max": [r["judge"] for r in rr if float(r[idx]) == float(rr[0][idx])]}
            assert out[f"{idx}|{label}"]["candidate"] in names_ok
    return out


def main() -> None:
    global RES
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", type=Path, default=RES)
    ap.add_argument("--workers", type=int, default=min(24, os.cpu_count() or 4))
    ap.add_argument("--limit", type=int, default=0, help="smoke test: first N candidates only")
    args = ap.parse_args()
    RES = args.results_dir
    RES.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    _init()
    d = G["d"]
    cands = L.load_candidates()
    if args.limit:
        keep = {STRONG_TESTS, "H2_opus|ce_map", "edit_similarity_seqmatcher|ce_map", "length_ratio_capped|ce_map", "H2_astra|ce_map", "H3_astra_native_probs|ce_map", "seeded_random_uniform|ce_map"}
        cands = [c for c in cands if c["name"] in keep] + [c for c in cands if c["name"] not in keep][: args.limit]
    by = {c["name"]: c for c in cands}
    print(f"[{time.strftime('%H:%M:%S')}] {len(cands)} candidates, {args.workers} workers", flush=True)
    with ProcessPoolExecutor(args.workers, initializer=_init) as ex:
        out = []
        cache = RES / "fold_predictions"
        cache.mkdir(exist_ok=True)
        futures = {ex.submit(run_candidate, c): c for c in cands}
        for future in as_completed(futures):
            o = future.result()
            np.savez_compressed(cache / (o["name"].replace("|", "__") + ".npz"), **o)
            out.append(o)
            print(f"completed {len(out)}/{len(cands)} {o['name']}", flush=True)
    res = {o["name"]: o for o in out}
    print(f"[{time.strftime('%H:%M:%S')}] candidates done in {time.time() - t0:.0f}s", flush=True)

    D25 = L.boot_draws(25)
    D10 = L.boot_draws(10)
    Fc, Sc, Sc10 = baseline_forecasts(d, CONST_NAME)
    Fu, Su, _ = baseline_forecasts(d, UNIFORM_NAME)
    TL = {n: task_losses_cv(res[n]["F"], d) for n in res}
    TS = {n: task_losses_sealed(res[n]["sealed_F"], d) for n in res}
    TL[CONST_NAME], TL[UNIFORM_NAME] = task_losses_cv(Fc, d), task_losses_cv(Fu, d)
    TS[CONST_NAME], TS[UNIFORM_NAME], TS["CONST_10train"] = task_losses_sealed(Sc, d), task_losses_sealed(Su, d), task_losses_sealed(Sc10, d)
    names = sorted(res)
    primary = [n for n in names if not by[n]["leak_risk"]]
    leak_pool = names
    no_h4 = [n for n in primary if not by[n]["has_h4"]]
    ce_only = [n for n in primary if n.endswith("|ce_map")]
    judge_free = [n for n in primary if by[n]["judge_free"]]
    pools = {"primary": primary, "leak_risk": leak_pool, "no_h4": no_h4, "ce_map_only": ce_only, "judge_free_STRONG_HEUR": judge_free}

    nested, sealed = {}, {}
    for pname, pool in pools.items():
        Fp, cnt, picks = select(res, pool)
        TL[f"P*[{pname}]"] = task_losses_cv(Fp, d)
        ev = ev_avg(Fp)
        nested[pname] = {"pool_size": len(pool), "pick_counts": dict(cnt.most_common()), "ev": ev}
        sp = select_sealed(res, pool)
        TS[f"P*[{pname}]"] = TS[sp]
        sealed[pname] = {"pool_size": len(pool), "chosen": sp, "inner_crit": res[sp]["sealed_crit"]}
    TL["STRONG_HEUR"], TS["STRONG_HEUR"] = TL["P*[judge_free_STRONG_HEUR]"], TS["P*[judge_free_STRONG_HEUR]"]

    def cmp_cv(a, b):
        return L.diff_block(TL[a], TL[b], D25)

    def cmp_se(a, b):
        return L.diff_block(TS[a], TS[b], D10)

    P = "P*[primary]"
    N1, N2 = cmp_cv(P, CONST_NAME), cmp_cv(P, STRONG_TESTS)
    S1, S2 = cmp_se(P, CONST_NAME), cmp_se(P, STRONG_TESTS)

    # multiplicity: fixed primary candidates vs CONST (20x5 CV, no selection)
    Dm = np.stack([TL[n]["rps"] - TL[CONST_NAME]["rps"] for n in primary])
    mt = L.max_t_simultaneous(Dm, D25)
    any_sim = bool((mt["hi"] < 0).any())
    F1 = bool(N1["rps"]["hi"] >= 0 and not any_sim)
    v, failed = L.verdict(L.beats(N1), L.beats(N2), L.beats(S1), L.beats(S2), F1)

    # ranked list (primary + leak-risk rows flagged)
    mt_all = L.max_t_simultaneous(np.stack([TL[n]["rps"] - TL[CONST_NAME]["rps"] for n in names]), D25)
    ranked = []
    for i, n in enumerate(names):
        blk = cmp_cv(n, CONST_NAME)
        pi = primary.index(n) if n in primary else None
        ranked.append({"name": n, "leak_risk": by[n]["leak_risk"], "judge_free": by[n]["judge_free"], "rps": float(TL[n]["rps"].mean()),
                       "ce": float(TL[n]["ce"].mean()), "tvd": float(TL[n]["tvd"].mean()),
                       "absolute_ci": {k: L.ci(TL[n][k], D25) for k in ("rps", "ce", "tvd")}, "d_rps": blk["rps"], "d_ce": blk["ce"], "d_tvd": blk["tvd"],
                       "sim_lo_primary": float(mt["lo"][pi]) if pi is not None else None, "sim_hi_primary": float(mt["hi"][pi]) if pi is not None else None,
                       "p_holm_primary": float(mt["p_holm"][pi]) if pi is not None else None,
                       "sim_lo_all": float(mt_all["lo"][i]), "sim_hi_all": float(mt_all["hi"][i]),
                       "sealed_rps": float(TS[n]["rps"].mean()), "sealed_d_rps": cmp_se(n, CONST_NAME)["rps"]})
    ranked.sort(key=lambda r: (r["rps"], r["name"]))
    best_fixed = min(primary, key=lambda n: (float(TL[n]["rps"].mean()), n))
    regret = L.ci(TL[P]["rps"] - TL[best_fixed]["rps"], D25)
    sealed_rank = sorted(names, key=lambda n: (float(TS[n]["rps"].mean()), n))
    s_best = min(primary, key=lambda n: (float(TS[n]["rps"].mean()), n))

    # H2: certified-property index as a selector
    bp = bridge_picks(set(names))
    cert = bp["C_ms_gold|llm_only"]["candidate"]
    certc = bp["C_ms_gold|with_controls"]["candidate"]
    H2_vs_const = cmp_cv(cert, CONST_NAME)
    H2_vs_P = cmp_cv(cert, P)
    H2_holds = bool(L.beats(H2_vs_const) and H2_vs_P["rps"]["hi"] < 0.003)
    F2_vs_const = cmp_cv(certc, CONST_NAME)
    F2 = bool(bp["C_ms_gold|with_controls"]["is_control"] and F2_vs_const["rps"]["hi"] >= 0)
    h2_other = {k: {"pick": v, "vs_const_cv": cmp_cv(v["candidate"], CONST_NAME), "vs_P*_cv": cmp_cv(v["candidate"], P)} for k, v in bp.items()}

    # permutation control on the best fixed candidate
    seeds = list(range(8200, 8220))
    with ProcessPoolExecutor(min(args.workers, 20), initializer=_init) as ex:
        perm_rps = list(ex.map(_perm_worker, [(by[best_fixed], s) for s in seeds]))
    perm_d = [float((pr - TL[CONST_NAME]["rps"]).mean()) for pr in perm_rps]
    real_d = float((TL[best_fixed]["rps"] - TL[CONST_NAME]["rps"]).mean())

    # secondary correlations for headline rows
    def corr_cv(name, ev=None):
        if ev is None:
            ev = ev_avg(res[name]["F"]) if name in res else ev_avg({CONST_NAME: Fc, UNIFORM_NAME: Fu}[name])
        return L.corr_boot(ev, d.human05, d.tasks, d.all_tasks, D25)

    te = d.items_of(d.test_tasks)

    def corr_se(name):
        S = res[name]["sealed_F"]
        return L.corr_boot(S @ np.arange(6), d.human05[te], d.tasks[te], d.test_tasks, D10)

    head_rows = [P, "P*[leak_risk]", "P*[no_h4]", "P*[ce_map_only]", "STRONG_HEUR", STRONG_TESTS, cert, certc, best_fixed, UNIFORM_NAME, CONST_NAME]
    head = {}
    for n in head_rows:
        e = {"absolute_ci": {k: L.ci(TL[n][k], D25) for k in ("rps", "ce", "tvd")}, "rps": float(TL[n]["rps"].mean()), "ce": float(TL[n]["ce"].mean()), "tvd": float(TL[n]["tvd"].mean()),
             "vs_const": cmp_cv(n, CONST_NAME), "vs_strong_tests": cmp_cv(n, STRONG_TESTS)}
        if n.startswith("P*") or n == "STRONG_HEUR":
            key = n[3:-1] if n.startswith("P*") else "judge_free_STRONG_HEUR"
            e["corr"] = L.corr_boot(nested[key]["ev"], d.human05, d.tasks, d.all_tasks, D25)
        elif n != CONST_NAME:
            e["corr"] = corr_cv(n)
        head[n] = e
    sealed_rows = {}
    for n in [P, "P*[leak_risk]", "P*[no_h4]", "P*[ce_map_only]", "STRONG_HEUR", STRONG_TESTS, cert, certc, s_best, UNIFORM_NAME, CONST_NAME, "CONST_10train"]:
        e = {"absolute_ci": {k: L.ci(TS[n][k], D10) for k in ("rps", "ce", "tvd")}, "rps": float(TS[n]["rps"].mean()), "ce": float(TS[n]["ce"].mean()), "tvd": float(TS[n]["tvd"].mean()),
             "vs_const": cmp_se(n, CONST_NAME), "vs_strong_tests": cmp_se(n, STRONG_TESTS), "vs_const_10train": cmp_se(n, "CONST_10train")}
        base = sealed[n[3:-1]]["chosen"] if n.startswith("P*") else (sealed["judge_free_STRONG_HEUR"]["chosen"] if n == "STRONG_HEUR" else n)
        if base in res:
            e["corr"] = corr_se(base)
            e["candidate"] = base
        sealed_rows[n] = e

    sens = {
        "N2_with_STRONG_HEUR": cmp_cv(P, "STRONG_HEUR"), "S2_with_STRONG_HEUR": cmp_se(P, "STRONG_HEUR"),
        "S1_with_CONST_10train": cmp_se(P, "CONST_10train"),
        **{f"N1[{p}]": cmp_cv(f"P*[{p}]", CONST_NAME) for p in ("leak_risk", "no_h4", "ce_map_only")},
        **{f"S1[{p}]": cmp_se(f"P*[{p}]", CONST_NAME) for p in ("leak_risk", "no_h4", "ce_map_only")},
    }
    now = dt.datetime.now(ZoneInfo("America/Los_Angeles"))
    result = {
        "date": now.strftime("%m-%d-%Y %H:%M %Z"), "harness": "deterministic CPU code, no model call; personal-codex continuation on skampere1; draft Claude Code claude-opus-5-5",
        "n_items": d.n, "n_ratings": int(d.C.sum()), "n_tasks": len(d.all_tasks), "n_candidates_total": len(names), "n_primary": len(primary),
        "pool_sizes": {k: len(v) for k, v in pools.items()}, "B": L.B, "R_outer": L.R_OUTER,
        "decision": {"N1": L.beats(N1), "N2": L.beats(N2), "S1": L.beats(S1), "S2": L.beats(S2), "F1": F1,
                     "any_fixed_primary_sim_hi_below_0": any_sim, "max_t_q_primary": mt["q"], "verdict": v, "failed_clauses": failed},
        "N1": N1, "N2": N2, "S1": S1, "S2": S2,
        "nested": {k: {kk: vv for kk, vv in x.items() if kk != "ev"} for k, x in nested.items()}, "sealed": sealed,
        "headline_cv": head, "headline_sealed": sealed_rows, "regret_vs_best_fixed_hindsight": {"best_fixed": best_fixed, **regret},
        "sealed_rank_of_chosen": sealed_rank.index(sealed["primary"]["chosen"]) + 1, "sealed_n_ranked": len(sealed_rank), "sealed_best_primary": s_best,
        "sealed_regret": L.ci(TS[P]["rps"] - TS[s_best]["rps"], D10),
        "H2": {"cert_pick": bp["C_ms_gold|llm_only"], "cert_pick_with_controls": bp["C_ms_gold|with_controls"], "vs_const": H2_vs_const,
               "vs_P*": H2_vs_P, "H2_holds": H2_holds, "F2_vs_const": F2_vs_const, "F2_holds": F2, "other_indices": h2_other},
        "permutation_control": {"candidate": best_fixed, "seeds": seeds, "perm_d_rps_vs_const": perm_d, "real_d_rps_vs_const": real_d,
                                "n_perm_le_real": int(sum(x <= real_d for x in perm_d))},
        "sensitivities": sens, "ranked": ranked, "runtime_s": time.time() - t0,
    }
    L_json = RES / ("e82_results.json" if not args.limit else "e82_results_smoke.json")
    L_json.write_text(json.dumps(result, indent=2, default=float) + "\n")
    with (RES / ("ranked_candidates.csv" if not args.limit else "ranked_smoke.csv")).open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["rank", "candidate", "leak_risk", "judge_free", "cv_rps", "cv_ce", "cv_tvd", "d_rps_vs_const", "d_rps_lo", "d_rps_hi", "d_ce", "d_ce_lo", "d_ce_hi", "d_tvd", "d_tvd_lo", "d_tvd_hi",
                    "maxT_sim_lo_primary", "maxT_sim_hi_primary", "p_holm_primary", "sealed_rps", "sealed_d_rps", "sealed_d_rps_lo", "sealed_d_rps_hi"])
        for i, r in enumerate(ranked):
            w.writerow([i + 1, r["name"], r["leak_risk"], r["judge_free"], f"{r['rps']:.5f}", f"{r['ce']:.4f}", f"{r['tvd']:.4f}",
                        *[f"{r[k][x]:.5f}" for k in ("d_rps", "d_ce", "d_tvd") for x in ("mean", "lo", "hi")],
                        "" if r["sim_lo_primary"] is None else f"{r['sim_lo_primary']:.5f}", "" if r["sim_hi_primary"] is None else f"{r['sim_hi_primary']:.5f}",
                        "" if r["p_holm_primary"] is None else f"{r['p_holm_primary']:.4f}", f"{r['sealed_rps']:.5f}",
                        *[f"{r['sealed_d_rps'][x]:.5f}" for x in ("mean", "lo", "hi")]])
    if not args.limit:
        import make_report
        make_report.write(result)
    print(f"[{time.strftime('%H:%M:%S')}] verdict {v} failed={failed} F1={F1}; runtime {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
