"""Exp 79: empirical rater-budget learning curve (tasks K vs ratings per file r)."""
import json, sys
from pathlib import Path
import numpy as np
import cj_lib as L

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
import os
DRAWS = int(os.environ.get("EXP79_DRAWS", 200)); BB = 400  # env override for smoke tests only
nat, old = L.load_native(), L.load_old()
arms = L.load_arms()
# primary + best API / open-weight extra / frontier by native LOTO RPS (raw); ref = api_gpt_4_1 ce_map refit by LOTO inside each draw
cl = L.const_loto(nat)
def loto_rps(Q):
    x = L.item_losses(Q, nat.counts)["rps"]; return float(L.task_mean(x, nat.tidx, 25).mean())
cand = {}
for a, v in arms.items():
    Qn, m = L.matrix(v["probs"], nat); Qo, mo = L.matrix(v["probs"], old)
    if not m and not mo:
        cand[a] = (Qn, Qo, v["group"])
pick = {"primary_h4_codex_astra": "h4_codex_astra"}
for g, tag in (("api", "best_api"), ("open_weight_extra", "best_open_weight_extra"), ("frontier", "best_frontier")):
    c = [a for a, x in cand.items() if x[2] == g]
    if c:
        pick[tag] = min(c, key=lambda a: loto_rps(cand[a][0]))
Qs = {tag: (cand[a][0], cand[a][1]) for tag, a in pick.items()}
pa = L.load_panel_a()
Qr, m = L.matrix(pa.get("api_gpt_4_1", {}), nat)
REF_SCALAR = None
if not m:
    # QA fix: the reference ce_map is refit INSIDE each draw (LOTO over the sampled tasks, sampled ratings only); marker None -> refit in one()
    REF_SCALAR = (Qr * L.K6).sum(1)
    Qs["ref_api_gpt_4_1_ce_map_refit_in_draw_loto"] = (None, None)


def one(ds, Q, rng, K, r):
    tsk = rng.choice(ds.all_tasks, K, replace=False); idx = np.where(np.isin(ds.tasks, tsk))[0]
    cnt = ds.counts[idx].copy()
    if r != "all":
        for i in range(len(idx)):
            pool = np.repeat(np.arange(6), cnt[i].astype(int))
            if len(pool) > r:
                cnt[i] = np.bincount(rng.choice(pool, r, replace=False), minlength=6)
    sub = ds.subset(idx); sub.counts = cnt; sub.nr = cnt.sum(1); sub.p = cnt / sub.nr[:, None]; sub.h05 = (sub.p * L.K6).sum(1)
    Qc = L.const_loto(sub)
    Qj = L.ce_map_loto(REF_SCALAR[idx], sub) if Q is None else Q[idx]
    Lj = L.item_losses(Qj, cnt); Lc = L.item_losses(Qc, cnt); nt = len(sub.all_tasks)
    out = {"n_ratings": int(cnt.sum())}
    for k in ("rps", "ce", "tvd"):
        d = L.task_mean(Lj[k], sub.tidx, nt) - L.task_mean(Lc[k], sub.tidx, nt)
        bd = d[rng.integers(0, nt, (BB, nt))].mean(1)
        out[f"d{k}"] = float(d.mean()); out[f"w{k}"] = float(np.quantile(bd, .975) - np.quantile(bd, .025)); out[f"hi_{k}"] = float(np.quantile(bd, .975))
        if k == "rps":
            out["rps"] = float(L.task_mean(Lj[k], sub.tidx, nt).mean())
    return out


CH = 20  # draws per job
res = {"picks": pick, "draws": DRAWS, "bootstrap": BB, "native": {}, "old": {},
       "seeding": f"one numpy stream per (arm, set, K, r, chunk of {CH} draws): default_rng([79, arm_index, set_index, K, r_index, chunk]); jobs run in parallel and are merged before taking medians"}
KS = [5, 8, 10, 12, 15, 16, 20, 21, 22, 25]  # PREREG K grid {5,10,15,20,25} plus budget-matching K
RS = [1, 2, 3, "all"]
TAGS = list(Qs)


def job_draws(job):
    ti, si, K, ri, c = job; Qn, Qo = Qs[TAGS[ti]]
    rng = np.random.default_rng([79, ti, si, K, ri, c]); n = min(CH, DRAWS - c * CH)
    return job, [one(nat if si == 0 else old, Qn if si == 0 else Qo, rng, K, RS[ri]) for _ in range(n)]  # QA fix: 200 draws in every cell (incl. K=25)


if __name__ == "__main__":
    from multiprocessing import Pool
    nch = -(-DRAWS // CH)
    jobs = [(ti, 0, K, ri, c) for ti in range(len(TAGS)) for K in KS for ri in range(4) for c in range(nch)]
    jobs += [(ti, 1, K, 3, c) for ti, t in enumerate(TAGS) if Qs[t][0] is not None and Qs[t][1] is not None for K in KS for c in range(nch)]
    jobs.sort(key=lambda j: -(TAGS[j[0]].startswith("ref")) * 1000 - j[2] * j[2])  # slowest first
    acc = {}
    with Pool(int(os.environ.get("EXP79_PROCS", os.cpu_count()))) as P:
        for i, (j, ds_) in enumerate(P.imap_unordered(job_draws, jobs)):
            acc.setdefault(j[:4], []).extend(ds_)
            if i % 50 == 0: print("jobs", i + 1, "/", len(jobs), flush=True)
    for (ti, si, K, ri), ds_ in sorted(acc.items()):
        assert len(ds_) == DRAWS
        res["native" if si == 0 else "old"].setdefault(TAGS[ti], {})[f"K{K}_r{RS[ri]}"] = {k: float(np.median([d[k] for d in ds_])) for k in ds_[0]} | {"frac_hi_rps_lt_0": float(np.mean([d["hi_rps"] < 0 for d in ds_]))}
    for tag in TAGS:
        g = res["native"][tag]
        x = np.log([5, 10, 15, 20, 25]); y = np.log([g[f"K{K}_rall"]["wrps"] for K in (5, 10, 15, 20, 25)])
        allK = {K: g[f"K{K}_rall"] for K in KS}
        matched = {}
        for r in (1, 2, 3):
            c = g[f"K25_r{r}"]; Kb = min(KS, key=lambda K: abs(allK[K]["n_ratings"] - c["n_ratings"]))
            matched[f"K25_r{r}_vs_K{Kb}_rall"] = {"more_tasks": {"n_ratings": c["n_ratings"], "wrps": c["wrps"], "wce": c["wce"], "wtvd": c["wtvd"]},
                                                 "more_raters": {"n_ratings": allK[Kb]["n_ratings"], "wrps": allK[Kb]["wrps"], "wce": allK[Kb]["wce"], "wtvd": allK[Kb]["wtvd"]},
                                                 "more_tasks_narrower_rps": c["wrps"] < allK[Kb]["wrps"]}
        res.setdefault("summary", {})[tag] = {"slope_logwidth_logK_rall": float(np.polyfit(x, y, 1)[0]), "budget_matched": matched,
                                              "ratio_width_K25_rall_over_r1": g["K25_rall"]["wrps"] / g["K25_r1"]["wrps"],
                                              "budget_~100: K25_r1 vs K8_rall": [g["K25_r1"]["wrps"], g["K25_r1"]["n_ratings"], g["K8_rall"]["wrps"], g["K8_rall"]["n_ratings"]],
                                              "budget_~200: K25_r2 vs K16_rall": [g["K25_r2"]["wrps"], g["K25_r2"]["n_ratings"], g["K16_rall"]["wrps"], g["K16_rall"]["n_ratings"]]}
        print(tag, pick.get(tag, ""), res["summary"][tag], flush=True)
    json.dump(res, open(OUT / "exp79_learning_curve.json", "w"), indent=1)
    print("DONE")
