"""Exp 75: falsification suite (T1-T6) for every complete same-prompt arm; primary judge h4_codex_astra."""
import json, sys
from pathlib import Path
import numpy as np
import cj_lib as L

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
P = 2000; B = 2000
PRIMARY = "h4_codex_astra"
nat, old = L.load_native(), L.load_old()


def perm_stats(Q, ds, perms_counts):
    """Task-mean RPS/CE/TVD for each permuted target array (P,n,6)."""
    A_rps, A_ce = L.loss_tables(Q)
    n = perms_counts.sum(2)
    rps = (A_rps[None] * perms_counts).sum(2) / n
    ce = (A_ce[None] * perms_counts).sum(2) / n
    tvd = 0.5 * np.abs(Q[None] - perms_counts / n[..., None]).sum(2)
    nt = len(ds.all_tasks); cnt = np.bincount(ds.tidx, minlength=nt)
    agg = lambda v: np.stack([np.bincount(ds.tidx, weights=row, minlength=nt) / cnt for row in v]).mean(1)
    return {"rps": agg(rps), "ce": agg(ce), "tvd": agg(tvd)}


def make_perms(ds, kind, seed):
    rng = np.random.default_rng(seed); out = np.empty((P, ds.n, 6))
    groups = [np.where(ds.tasks == t)[0] for t in ds.all_tasks]
    for b in range(P):
        if kind == "global":
            out[b] = ds.counts[rng.permutation(ds.n)]
        elif kind == "within_task":
            c = ds.counts.copy()
            for g in groups:
                c[g] = ds.counts[rng.permutation(g)]
            out[b] = c
        elif kind == "rating_pool_within_task":
            c = np.zeros((ds.n, 6))
            for g in groups:
                pool = np.concatenate([np.repeat(np.arange(6), ds.counts[i].astype(int)) for i in g]); rng.shuffle(pool); s = 0
                for i in g:
                    k = int(ds.nr[i]); c[i] = np.bincount(pool[s:s + k], minlength=6); s += k
            out[b] = c
    return out


PERMS = {ds.name: {k: make_perms(ds, k, 751 + j) for j, k in enumerate(("global", "within_task", "rating_pool_within_task"))} for ds in (nat, old)}


def controls(Q, ds):
    L0 = L.item_losses(Q, ds.counts); nt = len(ds.all_tasks)
    real = {k: float(L.task_mean(L0[k], ds.tidx, nt).mean()) for k in ("rps", "ce", "tvd")}
    out = {}
    for kind, pc in PERMS[ds.name].items():
        st = perm_stats(Q, ds, pc)
        out[kind] = {k: {"real": real[k], "perm_mean": float(st[k].mean()), "perm_q05": float(np.quantile(st[k], .05)),
                         "p": float((1 + np.sum(st[k] <= real[k] + 1e-15)) / (1 + P))} for k in ("rps", "ce", "tvd")}
    return out


def oracle_task_marginal(ds, alpha=0.5):
    Q = np.zeros((ds.n, 6))
    for i in range(ds.n):
        g = (ds.tasks == ds.tasks[i]); g[i] = False
        c = ds.counts[g].sum(0); Q[i] = (c + alpha) / (c.sum() + 6 * alpha)
    return Q


def sealed(Q, ds):
    tr = ds.split == "train"; te = np.where(ds.split == "test")[0]
    Qc = L.const_from(ds.counts[tr], ds.n)
    sub = ds.subset(te)
    return L.report(Q[te], sub, Qc[te], seed=753, B=B)


arms = L.load_arms()
pa = L.load_panel_a()
res = {"primary": PRIMARY, "P": P, "B": B, "datasets": {d.name: {"n_items": d.n, "n_tasks": len(d.all_tasks), "n_ratings": int(d.counts.sum())} for d in (nat, old)}, "arms": {}, "coverage": {}}
cl_nat, cl_old = L.const_loto(nat), L.const_loto(old)
ct_old = L.const_from(nat.counts, old.n)
orc_nat, orc_old = oracle_task_marginal(nat), oracle_task_marginal(old)
res["oracle_task_marginal"] = {"native_main": L.report(orc_nat, nat, cl_nat, seed=760, B=B, corr=False), "old_fresh": L.report(orc_old, old, cl_old, seed=761, B=B, corr=False)}
res["const_transfer_on_old"] = L.report(ct_old, old, cl_old, seed=762, B=B, corr=False)
for a, info in arms.items():
    Qn, mn = L.matrix(info["probs"], nat); Qo, mo = L.matrix(info["probs"], old)
    res["coverage"][a] = {"native_main": 100 - mn, "old_fresh": 75 - mo, "n_bad_rows": info["n_bad"], "complete": mn == 0 and mo == 0}
    if mn or mo:
        print("SKIP incomplete", a, mn, mo, flush=True); continue
    sc_nat = (Qn * L.K6).sum(1); sc_old = (Qo * L.K6).sum(1)
    ce_map_transfer = L.M.fit_ce_ordinal(sc_nat, nat.rating_lists())(sc_old)
    r = {"label": info["label"], "harness": info["harness"], "group": info["group"],
         "T1_native_loto": L.report(Qn, nat, cl_nat, seed=770, B=B), "T1_native_sealed_test": sealed(Qn, nat),
         "T2_T4_native": controls(Qn, nat), "T2_T4_old": controls(Qo, old),
         "T5_old_vs_const_loto_old": L.report(Qo, old, cl_old, seed=771, B=B),
         "T5_old_vs_const_transfer": L.report(Qo, old, ct_old, seed=772, B=B, corr=False),
         "T5_old_ce_map_transfer_vs_const_loto_old": L.report(ce_map_transfer, old, cl_old, seed=773, B=B, corr=False),
         "T6_native_vs_oracle_task_marginal": L.report(Qn, nat, orc_nat, seed=774, B=B, corr=False),
         "T6_old_vs_oracle_task_marginal": L.report(Qo, old, orc_old, seed=775, B=B, corr=False)}
    res["arms"][a] = r
    print(a, "nat dRPS", round(r["T1_native_loto"]["drps"]["mean"], 4), r["T1_native_loto"]["drps"]["hi"] < 0,
          "old dRPS", round(r["T5_old_vs_const_loto_old"]["drps"]["mean"], 4), r["T5_old_vs_const_loto_old"]["drps"]["hi"] < 0,
          "p_glob", r["T2_T4_native"]["global"]["rps"]["p"], r["T2_T4_old"]["global"]["rps"]["p"],
          "p_within", r["T2_T4_native"]["within_task"]["rps"]["p"], r["T2_T4_old"]["within_task"]["rps"]["p"], flush=True)
# reference: prior repo headline api_gpt_4_1 ce_map (native only, LOTO map)
if "api_gpt_4_1" in pa:
    Qr, m = L.matrix(pa["api_gpt_4_1"], nat)
    if not m:
        Qm = L.ce_map_loto((Qr * L.K6).sum(1), nat)
        res["reference_api_gpt_4_1_ce_map_native"] = {"label": "gpt-4.1 69B native 6-class logprobs + LOTO ce_map (Exp 69B prompt)", "harness": "OpenAI API, committed Exp 69B forecasts",
                                                      "T1_native_loto": L.report(Qm, nat, cl_nat, seed=776, B=B), "T2_T4_native": controls(Qm, nat)}
p = res["arms"].get(PRIMARY)
if p:
    fa = p["T5_old_vs_const_loto_old"]["drps"]["hi"] >= 0
    fb = p["T2_T4_native"]["global"]["rps"]["p"] >= 0.05 or p["T2_T4_old"]["global"]["rps"]["p"] >= 0.05
    fw = p["T2_T4_native"]["within_task"]["rps"]["p"] < 0.05 and p["T2_T4_old"]["within_task"]["rps"]["p"] < 0.05
    res["decision"] = {"F_a_fresh_task_fails": fa, "F_b_global_shuffle_fails": fb, "verdict": "NEGATIVE" if (fa or fb) else "POSITIVE",
                       "file_level_claim_supported": fw}
    print("DECISION", res["decision"])
json.dump(res, open(OUT / "exp75_falsification.json", "w"), indent=1)
print("DONE")
