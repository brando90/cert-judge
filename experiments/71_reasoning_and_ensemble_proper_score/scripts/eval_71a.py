#!/usr/bin/env python3
"""Experiment 71A: cross-judge selection and convex ensembles on the sealed 69C split.

Fit on train, select on val, evaluate once on test. Also used for the combined
71A+71B ensemble when extra forecast files are passed in.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import optimize

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "experiments/69_proxy_target_proper_score/69b/scripts"))
sys.path.insert(0, str(REPO / "experiments/68_proper_scoring_expansion_e39_e63_and_vb_ratings_start_24Nov2026/scripts"))
from common import SPLIT, items_from_ratings  # noqa: E402
import metrics as M  # noqa: E402

B = 2000
SEED = 69
SIMPLEX_SEED = 71
LOGIT_EPS = 1e-12
REF_JUDGE = "api_gpt_4_1"


def boot_diff(a: np.ndarray, b: np.ndarray, seed: int) -> dict:
    diff = np.asarray(a, float) - np.asarray(b, float)
    rng = np.random.default_rng(seed)
    draws = diff[rng.integers(0, len(diff), size=(B, len(diff)))].mean(1)
    return {
        "diff": float(diff.mean()),
        "lo": float(np.percentile(draws, 2.5)),
        "hi": float(np.percentile(draws, 97.5)),
    }


def wins(block: dict) -> bool:
    return block["diff"] < 0 and block["hi"] < 0


def task_mean(loss: np.ndarray, tasks: list[str], wanted: set[str]) -> float:
    vals = [float(loss[np.array([t == w for t in tasks])].mean()) for w in sorted(wanted)]
    return float(np.mean(vals))


def per_task(loss: np.ndarray, tasks: list[str], wanted: list[str]) -> np.ndarray:
    return np.asarray([float(loss[np.array([t == w for t in tasks])].mean()) for w in wanted])


def loss_vector(mat: np.ndarray, ratings: list[list[int]], kind: str) -> np.ndarray:
    out = np.empty(len(ratings))
    fn = {"rps": M.rps_item, "ce": M.ce_item, "tvd": M.tvd_item}[kind]
    for i, rats in enumerate(ratings):
        out[i] = fn(mat[i], rats)
    return out


def entropy(w: np.ndarray) -> float:
    p = w[w > 0]
    return float(-(p * np.log(p)).sum()) if len(p) else -1e9


def load_forecasts(paths: list[Path]) -> tuple[dict[str, dict[str, np.ndarray]], set]:
    by_judge: dict[str, dict[str, np.ndarray]] = {}
    sources: set = set()
    for path in paths:
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            sources.add(row.get("source"))
            if row.get("probs") is None:
                continue
            by_judge.setdefault(row["judge"], {})[row["item_id"]] = np.asarray(row["probs"], dtype=float)
    return by_judge, sources


def ce_map_for(probs: np.ndarray, ratings: list[list[int]], tasks: list[str]) -> np.ndarray:
    ev = probs @ np.arange(6)
    idx = [i for i, t in enumerate(tasks) if SPLIT[t] == "train"]
    return M.fit_ce_ordinal(ev[idx], [ratings[i] for i in idx])(ev)


def pearson_map_for(probs: np.ndarray, ratings: list[list[int]], tasks: list[str]) -> np.ndarray:
    ev = probs @ np.arange(6)
    idx = [i for i, t in enumerate(tasks) if SPLIT[t] == "train"]
    return M.fit_pearson_gauss(ev[idx], [ratings[i] for i in idx])(ev)


def val_objective(mat: np.ndarray, ratings, tasks, objective: str) -> float:
    idx = [i for i, t in enumerate(tasks) if SPLIT[t] == "val"]
    if objective == "pearson":
        ev = mat @ np.arange(6)
        human = np.asarray([float(np.mean(ratings[i])) for i in idx])
        rho = M.pearson_corr(ev[idx], human)
        return -999.0 if np.isnan(rho) else float(rho)
    loss = loss_vector(mat, ratings, objective)
    return -task_mean(loss, tasks, {t for t in tasks if SPLIT[t] == "val"})


def select_judge(cands: dict[str, np.ndarray], ratings, tasks, objective: str) -> str:
    # higher score is better: RPS/CE are negated in val_objective. Ties: smaller name.
    ranked = [(val_objective(cands[name], ratings, tasks, objective), name) for name in cands]
    top = max(s for s, _ in ranked)
    names = sorted(n for s, n in ranked if s == top or abs(s - top) <= 1e-15)
    return names[0]


def mix_linear(mats: list[np.ndarray], weights: np.ndarray) -> np.ndarray:
    mix = np.tensordot(weights, np.stack(mats, axis=0), axes=(0, 0))
    mix = np.clip(mix, 0.0, None)
    return mix / np.clip(mix.sum(axis=1, keepdims=True), 1e-12, None)


def mix_logit(mats: list[np.ndarray]) -> np.ndarray:
    logs = np.mean([np.log(np.clip(m, LOGIT_EPS, 1.0)) for m in mats], axis=0)
    logs = logs - logs.max(axis=1, keepdims=True)
    p = np.exp(logs)
    return p / p.sum(axis=1, keepdims=True)


def fit_simplex_weights(mats: list[np.ndarray], ratings, tasks) -> tuple[list[float], float]:
    j = len(mats)
    stacked = np.stack(mats, axis=0)
    wanted = {t for t in tasks if SPLIT[t] == "val"}

    def objective(w: np.ndarray) -> float:
        w = np.clip(np.asarray(w, float), 0.0, None)
        s = float(w.sum())
        if s <= 0:
            return 1e9
        mix = mix_linear(mats, w / s)
        return task_mean(loss_vector(mix, ratings, "rps"), tasks, wanted)

    starts = [np.full(j, 1.0 / j)]
    for i in range(j):
        e = np.zeros(j)
        e[i] = 1.0
        starts.append(e)
    rng = np.random.default_rng(SIMPLEX_SEED)
    for _ in range(8):
        starts.append(rng.dirichlet(np.ones(j)))

    cons = {"type": "eq", "fun": lambda w: float(np.sum(w) - 1.0)}
    bounds = [(0.0, 1.0)] * j
    best_w, best_v = None, 1e9
    for w0 in starts:
        opt = optimize.minimize(
            objective, w0, method="SLSQP", bounds=bounds, constraints=cons,
            options={"maxiter": 200, "ftol": 1e-12},
        )
        w = np.clip(np.asarray(opt.x, float), 0.0, None)
        if w.sum() <= 0:
            continue
        w = w / w.sum()
        v = objective(w)
        better = v < best_v - 1e-12
        tie = abs(v - best_v) <= 1e-12 and best_w is not None and (
            entropy(w) > entropy(best_w) + 1e-12
            or (abs(entropy(w) - entropy(best_w)) <= 1e-12 and tuple(w.tolist()) < tuple(best_w.tolist()))
        )
        if best_w is None or better or tie:
            best_w, best_v = w, v
    assert best_w is not None
    return [float(x) for x in best_w], float(best_v)


def method_report(name: str, mat: np.ndarray, ratings, tasks, test_unique, const_rps, const_ce, const_tvd,
                  ref_rps, ref_ce, ref_tvd, extra: dict | None, dry: bool, seed: int) -> dict:
    rps = per_task(loss_vector(mat, ratings, "rps"), tasks, test_unique)
    ce = per_task(loss_vector(mat, ratings, "ce"), tasks, test_unique)
    tvd = per_task(loss_vector(mat, ratings, "tvd"), tasks, test_unique)
    vs_const = boot_diff(rps, const_rps, seed)
    vs_ref = boot_diff(rps, ref_rps, seed + 1)
    vs_const_ce = boot_diff(ce, const_ce, seed + 2)
    vs_ref_ce = boot_diff(ce, ref_ce, seed + 3)
    vs_const_tvd = boot_diff(tvd, const_tvd, seed + 4)
    vs_ref_tvd = boot_diff(tvd, ref_tvd, seed + 5)
    test_idx = [i for i, t in enumerate(tasks) if SPLIT[t] == "test"]
    ev = (mat @ np.arange(6))[test_idx]
    human = np.asarray([float(np.mean(ratings[i])) for i in test_idx])
    out = {
        "method": name,
        "test_rps": float(rps.mean()),
        "test_ce": float(ce.mean()),
        "test_tvd": float(tvd.mean()),
        "vs_const_rps": vs_const,
        "beats_const_rps": (not dry) and wins(vs_const),
        "vs_ref_gpt41_cemap_rps": vs_ref,
        "beats_ref_gpt41_cemap_rps": (not dry) and wins(vs_ref),
        "vs_const_ce": vs_const_ce,
        "vs_ref_gpt41_cemap_ce": vs_ref_ce,
        "vs_const_tvd": vs_const_tvd,
        "vs_ref_gpt41_cemap_tvd": vs_ref_tvd,
        "spearman_test": M.spearman_corr(ev, human),
        "pearson_test": M.pearson_corr(ev, human),
        "n_test_tasks": len(test_unique),
        "n_test_items": len(test_idx),
    }
    if extra:
        out.update(extra)
    return out


def run(forecast_paths: list[Path], items: list[dict] | None = None) -> dict:
    items = items if items is not None else items_from_ratings()
    order = sorted(items, key=lambda it: it["item_id"])
    ratings = [it["ratings"] for it in order]
    tasks = [it["task"] for it in order]
    test_unique = [t for t in dict.fromkeys(t for t in tasks if SPLIT[t] == "test")]
    by_judge, sources = load_forecasts(forecast_paths)
    dry = sources <= {"dry_run"} or sources == {"dry_run"}
    complete = {}
    missing = {}
    for judge, scored in sorted(by_judge.items()):
        absent = [it["item_id"] for it in order if it["item_id"] not in scored]
        if absent:
            missing[judge] = len(absent)
            continue
        complete[judge] = np.vstack([scored[it["item_id"]] for it in order])

    train_idx = [i for i, t in enumerate(tasks) if SPLIT[t] == "train"]
    const = M.fit_const([ratings[i] for i in train_idx])(np.zeros(len(tasks)))
    cemap = {j: ce_map_for(p, ratings, tasks) for j, p in complete.items()}
    pmap = {j: pearson_map_for(p, ratings, tasks) for j, p in complete.items()}

    if REF_JUDGE not in cemap:
        raise SystemExit(f"reference judge {REF_JUDGE} is not complete in the forecast files")

    const_rps = per_task(loss_vector(const, ratings, "rps"), tasks, test_unique)
    const_ce = per_task(loss_vector(const, ratings, "ce"), tasks, test_unique)
    const_tvd = per_task(loss_vector(const, ratings, "tvd"), tasks, test_unique)
    ref = cemap[REF_JUDGE]
    ref_rps = per_task(loss_vector(ref, ratings, "rps"), tasks, test_unique)
    ref_ce = per_task(loss_vector(ref, ratings, "ce"), tasks, test_unique)
    ref_tvd = per_task(loss_vector(ref, ratings, "tvd"), tasks, test_unique)

    methods: dict[str, tuple[np.ndarray, dict]] = {}
    methods["const"] = (const, {"selected": "const"})
    methods["ref_gpt41_cemap"] = (ref, {"selected": f"{REF_JUDGE}:ce_map"})

    context = []
    for judge, probs in complete.items():
        for label, mat in (("native", probs), ("ce_map", cemap[judge]), ("pearson_map", pmap[judge])):
            context.append(method_report(
                f"single_{judge}_{label}", mat, ratings, tasks, test_unique,
                const_rps, const_ce, const_tvd, ref_rps, ref_ce, ref_tvd,
                {"selected": f"{judge}:{label}", "role": "context"}, dry, SEED + 20,
            ))

    for kind, pool, prefix in (
        ("native", complete, "xjudge_native"),
        ("ce_map", cemap, "xjudge_cemap"),
    ):
        for obj in ("rps", "ce", "pearson"):
            name = f"{prefix}_val_{obj}"
            chosen = select_judge(pool, ratings, tasks, obj)
            methods[name] = (pool[chosen], {"selected": f"{chosen}:{kind}", "selection_objective": obj})

    judges = list(complete)
    raw_list = [complete[j] for j in judges]
    ce_list = [cemap[j] for j in judges]
    methods["ens_uniform_raw"] = (mix_linear(raw_list, np.full(len(judges), 1.0 / len(judges))), {"judges": judges, "weights": [1.0 / len(judges)] * len(judges)})
    methods["ens_uniform_cemap"] = (mix_linear(ce_list, np.full(len(judges), 1.0 / len(judges))), {"judges": judges, "weights": [1.0 / len(judges)] * len(judges)})
    weights, val_rps = fit_simplex_weights(ce_list, ratings, tasks)
    methods["ens_val_rps_simplex_cemap"] = (mix_linear(ce_list, np.asarray(weights)), {"judges": judges, "weights": weights, "val_rps": val_rps})
    methods["ens_logit_avg_cemap"] = (mix_logit(ce_list), {"judges": judges, "pool": "log_opinion"})

    reports = []
    for i, (name, (mat, extra)) in enumerate(methods.items()):
        reports.append(method_report(
            name, mat, ratings, tasks, test_unique,
            const_rps, const_ce, const_tvd, ref_rps, ref_ce, ref_tvd,
            extra, dry, SEED + i,
        ))
    return {
        "dry_run": dry,
        "n_items": len(order),
        "n_complete_judges": len(complete),
        "complete_judges": judges,
        "incomplete_judges": missing,
        "const_test_rps": float(const_rps.mean()),
        "ref_gpt41_cemap_test_rps": float(ref_rps.mean()),
        "methods": reports,
        "single_judge_context": context,
        "test_tasks": test_unique,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--forecasts", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    payload = run([Path(p) for p in args.forecasts])
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps({
        "dry_run": payload["dry_run"],
        "n_complete_judges": payload["n_complete_judges"],
        "const_test_rps": payload["const_test_rps"],
        "ref_gpt41_cemap_test_rps": payload["ref_gpt41_cemap_test_rps"],
        "methods": [m["method"] for m in payload["methods"]],
    }))


if __name__ == "__main__":
    main()
