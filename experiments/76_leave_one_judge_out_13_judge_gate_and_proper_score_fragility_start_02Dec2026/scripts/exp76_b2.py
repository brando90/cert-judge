"""Exp 76 Part B2: leave-one-judge-out fragility of the proper-score selection and ensemble verdicts on native_main.
Primary (PREREG): drop each judge ARM in turn. QA addition: drop each underlying MODEL (all its arms together), and report raw and ce_map ensembles."""
import json, sys
from pathlib import Path
import numpy as np
import cj_lib as L, panel as PN

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
nat = L.load_native(); pan = PN.native_panel(nat); V = PN.variants(pan, nat)
val = {k: PN.split_rps(Q, nat, "val") for k, (Q, j) in V.items()}


def run(drop_arms):
    keys = [k for k, (Q, j) in V.items() if j not in drop_arms]
    sel = min(keys, key=lambda k: (val[k][0], val[k][1], k))
    out = {"selected": sel, "selected_val_rps": val[sel][0], "selected_test": PN.test_report(V[sel][0], nat, seed=7600)}
    for kind in ("ce_map", "raw"):
        out[f"ensemble_{kind}_logit_avg_test"] = PN.test_report(PN.logit_avg([V[k][0] for k in keys if k.endswith(":" + kind)]), nat, seed=7601)
    return out


ENS = ("selected_test", "ensemble_ce_map_logit_avg_test", "ensemble_raw_logit_avg_test")
full = run(set())
loo = {j: run({j}) for j in pan}
models = sorted(set(v["model"] for v in pan.values()))
lomo = {m: run({j for j, v in pan.items() if v["model"] == m}) for m in models}
flips = lambda D: {e: [d for d, r in D.items() if r[e]["beats_const_rps"] != full[e]["beats_const_rps"]] for e in ENS}
fa, fm = flips(loo), flips(lomo)
res = {"judges": {j: {"label": v["label"], "group": v["group"], "model": v["model"]} for j, v in pan.items()}, "n_judges": len(pan), "n_models": len(models),
       "full": full, "leave_one_judge_out": loo, "leave_one_model_out": lomo, "flips_by_arm": fa, "flips_by_model": fm,
       "flips_selection": fa["selected_test"], "flips_ensemble": fa["ensemble_ce_map_logit_avg_test"],
       "F76_2_fired": bool(fa["selected_test"] or fa["ensemble_ce_map_logit_avg_test"]),
       "F76_2_fired_any_variant_incl_model_drops": bool(any(fa.values()) or any(fm.values()))}
json.dump(res, open(OUT / "exp76_b2_proper_score_lojo.json", "w"), indent=1)
print("n_judges", len(pan), "n_models", len(models), "full sel", full["selected"], full["selected_test"]["drps"])
print("flips arm", fa, "flips model", fm)
