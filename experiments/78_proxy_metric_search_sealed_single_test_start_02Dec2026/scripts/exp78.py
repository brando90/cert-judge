"""Exp 78: proxy-metric search; select by normalized validation RPS on the 69C split; single sealed test eval; fresh old-set check."""
import csv, json, sys
from pathlib import Path
import numpy as np
import cj_lib as L, panel as PN

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
nat, old = L.load_native(), L.load_old()
pan = PN.native_panel(nat); V = {k: {"Q": Q, "judge": j, "kind": "judge"} for k, (Q, j) in PN.variants(pan, nat).items()}
# cheap proxies (175 items, TTJ Exp 28 frozen features), mapped with ce_map on train tasks
feat = {}
for r in csv.DictReader(open(L.E28 / "data_11-26-2026/structural_features_11-26-2026.csv")):
    feat[r["item"]] = r
EDIT = Path(__file__).resolve().parent.parent / "data" / "edit_sim_features_175.csv"  # QA fix: both registered edit similarities, ref vs candidate full text
if not EDIT.exists():
    EDIT = Path(__file__).resolve().parent / "edit_sim_features_175.csv"
for r in csv.DictReader(open(EDIT)):
    feat[r["item"]]["seqmatcher_ratio"] = r["seqmatcher_ratio_ref_vs_cand"]; feat[r["item"]]["levenshtein_sim"] = r["levenshtein_norm_sim_ref_vs_cand"]
CHEAP = ["edit_similarity", "seqmatcher_ratio", "levenshtein_sim", "thm_ratio", "excess_thm_log", "cand_sorry_count", "ident_jaccard", "stmt_seq_sim"]
tr = np.where(nat.split == "train")[0]; rl = nat.rating_lists()
cheap_maps = {}
for c in CHEAP + ["length_ratio_capped", "seeded_random_uniform"]:
    if c == "length_ratio_capped":
        f = lambda ds: np.array([min(1.0, float(feat[i]["cand_lines"]) / max(1.0, float(feat[i]["gold_lines"]))) for i in ds.ids])
    elif c == "seeded_random_uniform":
        f = lambda ds, _s={}: np.random.default_rng(78 if ds.name == "native_main" else 79).uniform(0, 1, ds.n)
    else:
        f = (lambda cc: (lambda ds: np.array([float(feat[i][cc]) for i in ds.ids])))(c)
    s = f(nat); mp = L.M.fit_ce_ordinal(s[tr], [rl[i] for i in tr])
    V[f"cheap_{c}:ce_map"] = {"Q": mp(s), "judge": None, "kind": "cheap"}; cheap_maps[c] = (f, mp)
Qc = PN.const_train(nat)
V["const"] = {"Q": Qc, "judge": None, "kind": "const"}
cv_rps, cv_ce = PN.split_rps(Qc, nat, "val")
rows = []
for k, v in V.items():
    r, c = PN.split_rps(v["Q"], nat, "val")
    ev = (v["Q"] * L.K6).sum(1); vi = nat.split == "val"
    rows.append({"proxy": k, "kind": v["kind"], "val_rps": r, "val_norm_rps": r / cv_rps, "val_ce": c, "val_spearman": L.spearman(ev[vi], nat.h05[vi])})
rows.sort(key=lambda x: (x["val_norm_rps"], x["val_ce"]))
sel = rows[0]["proxy"]
sp_rows = sorted([x for x in rows if np.isfinite(x["val_spearman"])], key=lambda x: (-x["val_spearman"], x["val_rps"], x["proxy"]))  # QA fix: deterministic tie-break (raw vs ce_map share Spearman)
sel_sp = sp_rows[0]["proxy"]; sp_ties = [x["proxy"] for x in sp_rows if abs(x["val_spearman"] - sp_rows[0]["val_spearman"]) < 1e-12]
_lst = [x["proxy"] for x in rows[:5]]
_lst += [k for k in sp_ties if k not in _lst]
test = {k: PN.test_report(V[k]["Q"], nat, seed=7800 + i) for i, k in enumerate(_lst)}
# fresh old-set check of the top-1
cl_old = L.const_loto(old)
name, var = sel.split(":") if ":" in sel else (sel, "raw")
fresh = None
if V[sel]["kind"] == "judge":
    arms = L.load_arms(); j = V[sel]["judge"]
    if j in arms:
        Qo, m = L.matrix(arms[j]["probs"], old)
        if not m:
            if var == "ce_map":
                s_n = (pan[j]["Q"] * L.K6).sum(1); Qo = L.M.fit_ce_ordinal(s_n[tr], [rl[i] for i in tr])((Qo * L.K6).sum(1))
            fresh = L.report(Qo, old, cl_old, seed=7810)
elif V[sel]["kind"] == "cheap":
    f, mp = cheap_maps[name.replace("cheap_", "")]; fresh = L.report(mp(f(old)), old, cl_old, seed=7810)
t1 = test[sel]
dec = {"i_beats_const_test": t1["drps"]["hi"] < 0, "ii_norm_test_rps_le_0.90": t1["norm_rps"] <= 0.90,
       "iii_beats_const_loto_old": (fresh is not None and fresh["drps"]["hi"] < 0), "fresh_computable": fresh is not None}
dec["GOOD_PROXY_FOUND"] = all(dec[k] for k in ("i_beats_const_test", "ii_norm_test_rps_le_0.90", "iii_beats_const_loto_old"))
res = {"n_candidates": len(rows), "const_val_rps": cv_rps, "ranking_by_val_norm_rps": rows, "selected": sel, "selected_by_val_spearman": sel_sp, "val_spearman_ties": sp_ties,
       "test": test, "fresh_old_check_of_selected": fresh, "decision": dec}
json.dump(res, open(OUT / "exp78_proxy_search.json", "w"), indent=1)
print("selected", sel, "test", t1["drps"], "norm", t1["norm_rps"], "fresh", fresh and fresh["drps"], dec)
print("spearman-selected", sel_sp, test[sel_sp]["drps"], test[sel_sp]["norm_rps"])
for x in rows[:10]:
    print(x)
