"""Exp 76 Part A + B1: leave-one-judge-out of the E58 13-judge gate, and the same drops for E60 proper-score targets."""
import json, itertools, sys
from pathlib import Path
import numpy as np
from scipy import stats
import cj_lib as L

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
DRAWS = 10000
A = json.load(open(next(L.EXP.glob("58_*")) / "results/full_13_judges_2026-10-30/ANALYSIS.json"))


def sp(x, y):
    return float(stats.spearmanr(x, y).statistic)


def perm_p(x, y, seed, draws=DRAWS):
    rng = np.random.default_rng(seed); r0 = sp(x, y); ry = stats.rankdata(y); rx = stats.rankdata(x)
    rx = (rx - rx.mean()) / rx.std(); cnt = 0
    for _ in range(draws):
        yy = rng.permutation(ry); yy = (yy - yy.mean()) / yy.std()
        if (rx * yy).mean() >= r0 - 1e-12:
            cnt += 1
    return (cnt + 1) / (draws + 1)


def unit_boot(x, y, seed, draws=DRAWS):
    rng = np.random.default_rng(seed); n = len(x); v = []
    for _ in range(draws):
        i = rng.integers(0, n, n)
        if np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0:
            v.append(sp(x[i], y[i]))
    return float(np.quantile(v, .025)), float(np.quantile(v, .975)), len(v)


def model_boot(x, y, models, seed, draws=DRAWS):
    rng = np.random.default_rng(seed); ms = sorted(set(models)); idx = {m: np.where(models == m)[0] for m in ms}; v = []
    for _ in range(draws):
        pick = rng.choice(ms, len(ms)); i = np.concatenate([idx[m] for m in pick])
        if np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0:
            v.append(sp(x[i], y[i]))
    return float(np.quantile(v, .025)), float(np.quantile(v, .975)), len(v)


def gate(x, y, models, seed, full=True):
    r = sp(x, y); p = perm_p(x, y, seed) if full else None
    out = {"n_units": int(len(x)), "n_models": int(len(set(models))), "spearman": r, "permutation_p": p}
    if full:
        lo, hi, n = unit_boot(x, y, seed + 1); mlo, mhi, mn = model_boot(x, y, models, seed + 2)
        out.update(unit_ci=[lo, hi], unit_ci_valid=n, model_ci=[mlo, mhi], model_ci_valid=mn)
    out["PASS"] = bool(r >= 0.45 and (p is None or p < 0.05))
    return out


# ---- Part A: E58
units = [u for u in A["units"] if u["indices"].get("C_ms_gold") is not None and u["criteria"]["heldout"].get("spearman") is not None]
x = np.array([u["indices"]["C_ms_gold"] for u in units]); y = np.array([u["criteria"]["heldout"]["spearman"] for u in units])
mods = np.array([u["model_key"] for u in units])
full = gate(x, y, mods, 58)
repro = {"committed_spearman": A["gate"]["plain"]["spearman"], "ours": full["spearman"], "n_committed": A["gate"]["plain"]["n_units"], "n_ours": full["n_units"],
         "match_1e-3": abs(full["spearman"] - A["gate"]["plain"]["spearman"]) < 1e-3 and full["n_units"] == A["gate"]["plain"]["n_units"]}
print("repro", repro, flush=True)
assert repro["match_1e-3"], "reproduction failed; stop"
ms = sorted(set(mods))
loo = {}
for k, m in enumerate(ms):
    keep = mods != m
    loo[m] = gate(x[keep], y[keep], mods[keep], 580 + 10 * k)
    print(m, round(loo[m]["spearman"], 3), loo[m]["permutation_p"], loo[m]["PASS"], flush=True)
pairs = {}
for a, b in itertools.combinations(ms, 2):
    keep = (mods != a) & (mods != b)
    pairs[f"{a}+{b}"] = gate(x[keep], y[keep], mods[keep], 5800 + len(pairs), full=True)  # QA fix: full perm test and CIs for every pair
n_fail = sum(1 for v in loo.values() if not v["PASS"])
res_a = {"source": "experiments/58_*/results/full_13_judges_2026-10-30/ANALYSIS.json (units[].indices.C_ms_gold vs criteria.heldout.spearman)",
         "gate": "Spearman >= 0.45 and permutation p < 0.05", "draws": DRAWS, "reproduction": repro, "full_panel": full, "leave_one_model_out": loo,
         "n_single_drops_failing": n_fail, "F76_1_fired": n_fail > 0,
         "leave_two_out": {"n_pairs": len(pairs), "n_pass": sum(v["PASS"] for v in pairs.values()), "min_spearman": min(v["spearman"] for v in pairs.values()),
                           "max_spearman": max(v["spearman"] for v in pairs.values()), "pairs": pairs},
         "any_single_drop_unit_ci_lo_ge_0.45": any(v["unit_ci"][0] >= 0.45 for v in loo.values()),
         "any_pair_drop_unit_ci_lo_ge_0.45": any(v["unit_ci"][0] >= 0.45 for v in pairs.values()),
         "n_pairs_pass_rho_only": sum(v["spearman"] >= 0.45 for v in pairs.values()),
         "full_unit_ci_lo_ge_0.45": full["unit_ci"][0] >= 0.45}

# ---- Part B1: E60 proper-score targets
S3 = json.load(open(next(L.EXP.glob("70_*")) / "results/study3_e60_e58_replication.json"))
res_b1 = {}
for split in ("e60_seed0_units", "e60_seed1_units"):
    us = S3[split]
    for proxy in ("C_ms_gold", "P_e39_fullcov_brier"):
        for target in ("raw_all5_rps", "ce_cal_all5_rps"):
            rows = [u for u in us if u["proxies"].get(proxy) is not None and u["targets"].get(target) is not None]
            if len(rows) < 8:
                continue
            xx = np.array([u["proxies"][proxy] for u in rows]); yy = -np.array([u["targets"][target] for u in rows]); mm = np.array([u["family"] for u in rows])
            key = f"{split}|{proxy}|-{target}"
            f = gate(xx, yy, mm, 600)
            lo1 = {m: gate(xx[mm != m], yy[mm != m], mm[mm != m], 601 + i, full=True) for i, m in enumerate(sorted(set(mm)))}
            res_b1[key] = {"full": f, "leave_one_model_out": lo1, "n_single_drops_failing": sum(1 for v in lo1.values() if not v["PASS"]),
                           "min_loo_spearman": min(v["spearman"] for v in lo1.values()), "max_loo_spearman": max(v["spearman"] for v in lo1.values())}
            print(key, round(f["spearman"], 3), f["PASS"], "fails", res_b1[key]["n_single_drops_failing"], "of", len(lo1), flush=True)
json.dump({"part_A_e58_gate": res_a, "part_B1_e60_proper_targets": res_b1}, open(OUT / "exp76_gate_lojo.json", "w"), indent=1)
print("DONE")
