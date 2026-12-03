"""Exp 77 scoring: every same-prompt arm on native_main (LOTO, sealed test) and old (LOTO-old); paired group comparisons; format comparison."""
import json, sys
from pathlib import Path
import numpy as np
import cj_lib as L

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
nat, old = L.load_native(), L.load_old(); B = 2000
arms = L.load_arms(); cl_n, cl_o = L.const_loto(nat), L.const_loto(old)
tr = nat.split == "train"; te = np.where(nat.split == "test")[0]; sub_te = nat.subset(te); cq_te = L.const_from(nat.counts[tr], nat.n)[te]
res = {"coverage": {}, "arms": {}}
M = {}
for a, v in arms.items():
    Qn, mn = L.matrix(v["probs"], nat); Qo, mo = L.matrix(v["probs"], old)
    sums = [abs(q.sum() - 1) for q in v["probs"].values()]
    res["coverage"][a] = {"label": v["label"], "harness": v["harness"], "group": v["group"], "native_main": f"{100 - mn}/100", "old_fresh": f"{75 - mo}/75",
                          "n_rows_invalid_probs": v["n_bad"], "max_abs_sum_minus_1": float(max(sums)) if sums else None, "complete": mn == 0 and mo == 0}
    if mn or mo:
        continue
    M[a] = (Qn, Qo)
    res["arms"][a] = {"label": v["label"], "harness": v["harness"], "group": v["group"],
                      "native_loto": L.report(Qn, nat, cl_n, seed=7700, B=B), "native_sealed_test": L.report(Qn[te], sub_te, cq_te, seed=7701, B=B),
                      "old_loto": L.report(Qo, old, cl_o, seed=7702, B=B)}
    r = res["arms"][a]; print(a, v["group"], round(r["native_loto"]["rps"], 4), r["native_loto"]["drps"]["hi"] < 0, round(r["old_loto"]["rps"], 4), r["old_loto"]["drps"]["hi"] < 0, flush=True)


def paired(a, b, ds_key):
    ds = nat if ds_key == "native_main" else old; k = 0 if ds_key == "native_main" else 1
    La = L.item_losses(M[a][k], ds.counts); Lb = L.item_losses(M[b][k], ds.counts); nt = len(ds.all_tasks); out = {}
    for i, m in enumerate(("rps", "ce", "tvd")):
        mm, lo, hi = L.boot_ci(L.task_mean(La[m], ds.tidx, nt) - L.task_mean(Lb[m], ds.tidx, nt), B, 7710 + i)
        out[f"d{m}"] = {"mean": mm, "lo": lo, "hi": hi}
    return out


best = {}
for g in ("frontier", "api", "api_native", "open_weight_extra"):
    c = [a for a in M if res["arms"][a]["group"] == g]
    if c:
        best[g] = min(c, key=lambda a: res["arms"][a]["native_loto"]["rps"])
res["best_by_group_selected_on_native_loto_rps"] = best
pairs = {}
for g1, g2 in (("frontier", "api"), ("frontier", "open_weight_extra"), ("api", "open_weight_extra"), ("api", "api_native")):
    if g1 in best and g2 in best:
        pairs[f"{best[g1]}_minus_{best[g2]}"] = {"native_main": paired(best[g1], best[g2], "native_main"), "old_fresh": paired(best[g1], best[g2], "old_fresh")}
for v, n in (("api_verbal_gpt_4_1", "api_native_gpt_4_1"), ("api_verbal_gpt_5_4", "api_native_gpt_5_4"), ("ow_verbal_qwen3_8b", "ow_native_qwen3_8b"),
             ("h4_codex_astra", "h4_codex_astra_rerun_1202")):
    if v in M and n in M:
        pairs[f"{v}_minus_{n}"] = {"native_main": paired(v, n, "native_main"), "old_fresh": paired(v, n, "old_fresh")}
res["paired"] = pairs
if "h4_codex_astra" in M and "h4_codex_astra_rerun_1202" in M:
    a, b = M["h4_codex_astra"], M["h4_codex_astra_rerun_1202"]
    ea = np.concatenate([(a[0] * L.K6).sum(1), (a[1] * L.K6).sum(1)]); eb = np.concatenate([(b[0] * L.K6).sum(1), (b[1] * L.K6).sum(1)])
    res["test_retest_codex_astra"] = {"expected_score_pearson": L.pearson(ea, eb), "expected_score_spearman": L.spearman(ea, eb),
                                      "mean_tvd_between_runs": float(0.5 * np.abs(np.vstack(a) - np.vstack(b)).sum(1).mean())}
json.dump(res, open(OUT / "exp77_eval.json", "w"), indent=1)
print(json.dumps(best)); print("DONE")
