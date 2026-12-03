#!/usr/bin/env python3
"""Exp 82 (12-02-2026): join every label-free per-file proxy input on item_id -> results/features.csv, results/candidates.json.

Deterministic CPU code, no model call. Reads NO human rating values: the item list comes from the identifier columns of
the Exp 72 histogram CSV and is handed to the Exp 72 loaders with a dummy rating list [0] per item (the loaders need the
item records, not the ratings). Judge forecasts come from the committed files via Exp 72's own loaders (imported).
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = EXP.parents[1]
WORK = REPO.parent
TTJ = WORK / "ttj"
sys.path.insert(0, str(REPO / "experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/scripts"))
import run_exp72 as X  # noqa: E402  (reuses 69B common.py split, 68 metrics.py, Exp 72 loaders)

HIST = REPO / "experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/results/ratings_item_hist_N_live.csv"
E28 = TTJ / "experiments/28_multi_family_distributional_judge_and_open_weight_lora_on_new_ratings_start_26Nov2026"
STRUCT = E28 / "data_11-26-2026/structural_features_11-26-2026.csv"
QWEN = {"qwen3_4b_zs": E28 / "results/qwen3_4b_logit_6144.json", "qwen3_8b_zs": E28 / "results/qwen3_8b_logit_6144.json"}
LEAN_TESTS = EXP / "results/lean_test_pass.csv"
STRUCT_COLS = ["n_gold_theorems", "n_cand_theorems", "thm_ratio", "excess_thm_log", "cand_sorry_count", "cand_lines", "gold_lines", "ident_jaccard", "stmt_seq_sim", "edit_similarity"]

PANEL_A = list(X.PANEL_A_JUDGES)
H2 = ["H2_astra", "H2_opus"]
H4 = ["h4_codex_astra", "h4_agy_opus", "h4_agy_argon"]
QW = list(QWEN)
H3 = ["H3_astra_native_probs"]
JUDGES = PANEL_A + H2 + H4 + QW + H3
FRONTIER5 = H2 + H4
HEUR = [f"struct_{c}" for c in STRUCT_COLS] + ["edit_similarity_seqmatcher", "edit_similarity_levenshtein", "length_ratio_capped", "n_examples", "compile_ok", "test_pass_frac"]
MULTI_HEUR_COLS = ["struct_thm_ratio", "struct_cand_sorry_count", "compile_ok", "test_pass_frac", "struct_edit_similarity", "cand_over_gold_lines"]
MAPS = ["ce_map", "pearson_map", "iso_map"]


def items() -> list[dict]:
    out = []
    with HIST.open(newline="") as fh:
        for r in csv.DictReader(fh):  # identifier columns only; c0..c5 are not read
            out.append({"item_id": r["item_id"], "task": r["task"], "split": X.C.SPLIT[r["task"]], "candidate_file": r["candidate_file"],
                        "gold_file": f"{r['task']}/gold_lean/reference.lean", "ratings": [0]})
    return sorted(out, key=lambda it: it["item_id"])


def candidate_list(features: dict) -> list[dict]:
    """Every candidate: name, kind, inputs, map, pools."""
    cands = []

    def add(name, kind, inputs, mp, leak=False, judge_free=False, has_h4=False):
        cands.append({"name": name, "kind": kind, "inputs": inputs, "map": mp, "leak_risk": leak, "judge_free": judge_free, "has_h4": has_h4})

    scalars = [(j, [j], j in H3, False, j in H4) for j in JUDGES]
    scalars += [("AGG13", JUDGES[:7] + H2 + H3 + H4, True, False, True), ("AGG12", PANEL_A + H2 + H4, False, False, True), ("AGG_FRONTIER5", FRONTIER5, False, False, True)]
    scalars += [(h, [h], False, True, False) for h in HEUR]
    scalars += [("seeded_random_uniform", ["seeded_random_uniform"], False, False, False)]
    for name, inputs, leak, jf, h4 in scalars:
        for mp in MAPS:
            add(f"{name}|{mp}", "scalar", inputs, mp, leak, jf, h4)
    for j in JUDGES:  # native 6-class probabilities
        for mp in ("raw", "temp_map"):
            add(f"{j}|{mp}", "probs", [j], mp, j in H3, False, j in H4)
    add("MULTI_JUDGE5|ce_multi", "multi", FRONTIER5, "ce_multi", False, False, True)
    add("MULTI_HEUR|ce_multi", "multi", MULTI_HEUR_COLS, "ce_multi", False, True, False)
    add("ENS_UNIFORM_F5|ce_map", "ens_uniform", FRONTIER5, "ce_map", False, False, True)
    add("ENS_SIMPLEX_F5|ce_map", "ens_simplex", FRONTIER5, "ce_map", False, False, True)
    return cands


def main() -> None:
    its = items()
    data = X.Data(its, "labels_stripped")
    pa, cov_a = X.load_panel_a(data)
    pb, cov_b = X.load_panel_b(data, TTJ)
    ids = data.ids
    n = len(ids)
    cols: dict[str, np.ndarray] = {}
    probs: dict[str, np.ndarray] = {}
    log = {"coverage": cov_a + cov_b, "missing": []}
    for j in PANEL_A:
        probs[j] = pa[j]["probs"]
        cols[j] = pa[j]["probs"] @ np.arange(6)  # expected score 0-5
    for j in H2 + H3 + H4:
        probs[j] = pb[j]["probs"]
        cols[j] = 5.0 * pb[j]["scalar_fit"]  # H2: median repeat x5; H3: h3_score; h4: final_score_0_5
    for j, p in QWEN.items():
        rows = {r["item"]: r for r in json.loads(p.read_text())}
        miss = [i for i in ids if i not in rows]
        if miss:
            log["missing"].append({"input": j, "n_missing": len(miss)})
        probs[j] = np.vstack([X.M.validate_probs(rows[i]["probs"]) for i in ids])
        cols[j] = np.asarray([float(rows[i]["expected_score"]) for i in ids])
    cols["AGG13"] = np.mean([cols[j] for j in PANEL_A + H2 + H3 + H4], axis=0)
    cols["AGG12"] = np.mean([cols[j] for j in PANEL_A + H2 + H4], axis=0)
    cols["AGG_FRONTIER5"] = np.mean([cols[j] for j in FRONTIER5], axis=0)
    with STRUCT.open(newline="") as fh:
        st = {r["item"]: r for r in csv.DictReader(fh)}
    for c in STRUCT_COLS:
        cols[f"struct_{c}"] = np.asarray([float(st[i][c]) for i in ids])
    cols["cand_over_gold_lines"] = cols["struct_cand_lines"] / np.maximum(1.0, cols["struct_gold_lines"])
    for nm in ("edit_similarity_seqmatcher", "edit_similarity_levenshtein", "length_ratio_capped", "seeded_random_uniform"):
        cols[nm] = pb[nm]["scalar_fit"]
    with LEAN_TESTS.open(newline="") as fh:
        lt = {r["item_id"]: r for r in csv.DictReader(fh)}
    miss = [i for i in ids if i not in lt]
    if miss:
        raise SystemExit(f"lean_test_pass.csv misses {len(miss)} items")
    cols["n_examples"] = np.asarray([float(lt[i]["n_examples"]) for i in ids])
    cols["compile_ok"] = np.asarray([float(lt[i]["compile_ok_packet"]) for i in ids])
    cols["test_pass_frac"] = np.asarray([float(lt[i]["test_pass_frac"]) for i in ids])
    log["test_pass_frac_rules"] = dict(zip(*np.unique([lt[i]["rule"] for i in ids], return_counts=True)))
    log["test_pass_frac_computed_from_lean_run"] = int(sum(1 for i in ids if lt[i]["status"] == "ok"))
    log["compile_ok_packet_vs_here_disagree"] = int(sum(1 for i in ids if lt[i]["compile_ok_packet"] != lt[i]["compile_ok_here"]))
    out = EXP / "results/features.csv"
    names = sorted(cols)
    with out.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["item_id", "task", "split"] + names + [f"{j}__p{k}" for j in JUDGES for k in range(6)])
        for i, iid in enumerate(ids):
            w.writerow([iid, data.tasks[i], data.split[i]] + [repr(float(cols[c][i])) for c in names] + [repr(float(probs[j][i, k])) for j in JUDGES for k in range(6)])
    cands = candidate_list(cols)
    X.write_json(EXP / "results/candidates.json", {"date": "12-02-2026", "n_candidates_total": len(cands),
                                                    "n_primary": sum(1 for c in cands if not c["leak_risk"]),
                                                    "n_leak_risk_only": sum(1 for c in cands if c["leak_risk"]),
                                                    "judges": JUDGES, "heuristics": HEUR, "multi_heur_cols": MULTI_HEUR_COLS, "candidates": cands})
    X.write_json(EXP / "results/build_log.json", log)
    print("items", n, "columns", len(names), "candidates", len(cands), "primary", sum(1 for c in cands if not c["leak_risk"]))
    print(json.dumps(log["missing"]), log["test_pass_frac_rules"])


if __name__ == "__main__":
    main()
