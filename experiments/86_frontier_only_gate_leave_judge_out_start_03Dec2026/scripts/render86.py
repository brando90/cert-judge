"""12-03-2026 Exp 86: render markdown tables and figures from results/summary86.json (CPU, no model call)."""
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

EXP = Path(__file__).resolve().parents[1]
RES = Path(sys.argv[1]) if len(sys.argv) > 1 else EXP / "results"
R = json.loads((RES / "summary86.json").read_text())
f = lambda b, d=4: f"{b['mean']:.{d}f} [{b['lo']:.{d}f}, {b['hi']:.{d}f}]"  # noqa: E731
sg = lambda b, d=4: f"{b['mean']:+.{d}f} [{b['lo']:+.{d}f}, {b['hi']:+.{d}f}]"  # noqa: E731
L = ["# 12-03-2026 — Exp 86 generated result tables\n"]
D = R["decision"]
L.append(f"Decision: **{D['verdict']}**. G86 full panel pass: {D['G86_full_pass']} (sealed {D['sealed_pass']}, LOTO {D['loto_pass']}). "
         f"Single drops keeping the pass in both frames: {D['single_drops_keeping_pass']}; model drops: {D['model_drops_keeping_pass']}; "
         f"pairs: {D['pairs_keeping_pass_both_frames']} (sealed {D['pairs_keeping_pass_by_frame']['sealed']}, LOTO {D['pairs_keeping_pass_by_frame']['loto']}). F1 fires: {D['F1_fires']}.\n")
order = [f"AGG ({len(R['complete_configs'])}-config linear pool)", "AGG logit pool [sensitivity]", "AGG PF/COT-only pool [sensitivity]", "best single frontier config (selected)",
         "X_fable_PF [EXTRA, gateway, not in gate]", "CONST", "length_ratio_baseline", "ref_gpt41_cemap [EXTRA]",
         "older_ensemble7 [EXTRA, E81 inputs]", "old_frontier_H4_pool [old outputs]", "ORACLE histogram [diagnostic]", "UNIFORM [diagnostic]", "SHUFFLED aggregate [diagnostic]"]
for fr, title in (("sealed", "Sealed 10 test tasks (40 files)"), ("loto", "25-task leave-one-task-out (100 files)")):
    F = R["frames"][fr]; m = F["methods"]
    L.append(f"\n### {title}: aggregate, baselines and comparison arms\n")
    L.append("| Method | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | dRPS vs CONST [95% CI] | dCE vs CONST | dTVD vs CONST | Spearman (secondary) | Pearson (secondary) |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for k in order:
        if k in m:
            v = m[k]; dc = v["d_const"]
            L.append(f"| {k} | {f(v['abs']['rps'])} | {f(v['abs']['ce'],3)} | {f(v['abs']['tvd'])} | {sg(dc['rps'])} | {sg(dc['ce'],3)} | {sg(dc['tvd'])} | "
                     f"{v['corr']['spearman']['mean']:.3f} [{v['corr']['spearman']['lo']:.3f}, {v['corr']['spearman']['hi']:.3f}] | {v['corr']['pearson']['mean']:.3f} |")
    L.append("\n| Method | Mean judge score (0–5) | Mean human score (0–5) | Bias judge minus human [95% task interval] |\n|---|---|---|---|")
    for k in [order[0], "best single frontier config (selected)", "CONST", "length_ratio_baseline"]:
        v = m[k]
        L.append(f"| {k} | {v['judge_mean']:.4f} | {v['human_mean']:.4f} | {sg(v['bias'])} |")
    L.append(f"\nSelected best single configuration ({fr}): " + (F["selection"]["picked"] if fr == "sealed" else
             ", ".join(sorted(set(F["selection"]["picked"].values()))) + " (per held-out task, chosen on the other 24)"))
    L.append(f"\n### {title}: paired differences, AGG minus comparator (negative favours AGG)\n")
    L.append("| Comparator | dRPS [95% CI] | dCE [95% CI] | dTVD [95% CI] |\n|---|---|---|---|")
    for k in order[1:]:
        if k in F["paired_agg_minus"]:
            p = F["paired_agg_minus"][k]; L.append(f"| {k} | {sg(p['rps'])} | {sg(p['ce'],3)} | {sg(p['tvd'])} |")
    L.append(f"\n### {title}: each complete configuration\n")
    L.append("| Config | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | dRPS vs CONST [95% CI] | Spearman (secondary) |\n|---|---|---|---|---|---|")
    for c in R["complete_configs"] + ["CONST", "length_ratio_baseline"]:
        v = m[c]; L.append(f"| {c} | {f(v['abs']['rps'])} | {f(v['abs']['ce'],3)} | {f(v['abs']['tvd'])} | {sg(v['d_const']['rps'])} | {v['corr']['spearman']['mean']:.3f} |")
L.append("\n### Gate under drops (G86 pass needs dRPS CI upper bound < 0 and dCE, dTVD point < 0; both frames)\n")
L.append("| Dropped | sealed dRPS [95% CI] | sealed dCE | sealed dTVD | sealed pass | LOTO dRPS [95% CI] | LOTO dCE | LOTO dTVD | LOTO pass | both | sealed Spearman (secondary) |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|")
S, Lo = R["frames"]["sealed"], R["frames"]["loto"]
rows = [("none (full panel)", S["full_gate"], Lo["full_gate"])] + [(k, S["drops"][k], Lo["drops"][k]) for k in S["drops"]]
for name, a, b in rows:
    L.append(f"| {name} | {sg(a['d']['rps'])} | {a['d']['ce']['mean']:+.3f} | {a['d']['tvd']['mean']:+.4f} | {a['pass']} | {sg(b['d']['rps'])} | {b['d']['ce']['mean']:+.3f} | "
             f"{b['d']['tvd']['mean']:+.4f} | {b['pass']} | {a['pass'] and b['pass']} | {a['spearman']['mean']:.3f} [{a['spearman']['lo']:.3f}, {a['spearman']['hi']:.3f}] |")
L.append("\n### Removal influence (positive change means the removed judge helped the pool)\n")
L.append("| Removed configuration/model | Change in sealed dRPS vs full | Change in LOTO dRPS vs full | Both-frame gate retained |\n|---|---|---|---|")
for key in S["drops"]:
    a, b = S["drops"][key], Lo["drops"][key]
    da = a['d']['rps']['mean'] - S['full_gate']['d']['rps']['mean']
    db = b['d']['rps']['mean'] - Lo['full_gate']['d']['rps']['mean']
    L.append(f"| {key} | {da:+.6f} | {db:+.6f} | {a['pass'] and b['pass']} |")
L.append("The preceding removal table gives paired task intervals versus CONST; influence changes here are descriptive points, not separate significance tests.")
pairs = list(csv.DictReader((RES / "pairs.csv").open()))
L.append("\n### Leave-two-out (all complete-configuration pairs) and random subsets\n")
for fr in ("sealed", "loto"):
    pr = [p for p in pairs if p["frame"] == fr]; d = np.array([float(p["drps_mean"]) for p in pr]); hi = np.array([float(p["drps_hi"]) for p in pr])
    L.append(f"- {fr}: {sum(p['pass'] == 'True' for p in pr)}/{len(pr)} pairs pass; dRPS point range [{d.min():+.4f}, {d.max():+.4f}]; largest CI upper bound {hi.max():+.4f}.")
L.append("\n| Subset size | frame | subsets | pass fraction | dRPS point 2.5/50/97.5% | dRPS CI-upper 2.5/50/97.5% |\n|---|---|---|---|---|---|")
for fr in ("sealed", "loto"):
    for k, v in R["frames"][fr]["subsets"].items():
        q = v["drps_mean_quantiles_2.5_50_97.5"]; h = v["drps_hi_quantiles_2.5_50_97.5"]
        L.append(f"| {k} | {fr} | {v['n_subsets']} | {v['pass_fraction']:.3f} | {q[0]:+.4f} / {q[1]:+.4f} / {q[2]:+.4f} | {h[0]:+.4f} / {h[1]:+.4f} / {h[2]:+.4f} |")
L.append("\nJoint G86 subset pass fractions (both frames): " + json.dumps(R["joint_subsets"]))
pm = R["peer_agreement_meta"]
L.append(f"\nSecondary, E58-shaped label-free meta-correlation across {len(R['complete_configs'])} configurations: Spearman(peer agreement, -sealed RPS) = {pm['spearman']:.3f}, "
         f"configuration-permutation one-sided p = {pm['perm_p_one_sided']:.4f}; passes the old 0.45 bar with p < 0.05: {pm['passes_old_bar']}.")
(RES / "tables86.md").write_text(("\n".join(L) + "\n").replace("nan", "undefined"))
# figures
fig, axes = plt.subplots(1, 2, figsize=(13, 7), sharey=True)
for ax, fr in zip(axes, ("sealed", "loto")):
    F = R["frames"][fr]; names = ["full"] + list(F["drops"]); ys = np.arange(len(names))[::-1]
    for y, n in zip(ys, names):
        d = F["full_gate"]["d"]["rps"] if n == "full" else F["drops"][n]["d"]["rps"]
        ok = F["full_gate"]["pass"] if n == "full" else F["drops"][n]["pass"]
        ax.errorbar(d["mean"], y, xerr=[[d["mean"] - d["lo"]], [d["hi"] - d["mean"]]], fmt="o", color="tab:blue" if ok else "tab:red", capsize=3)
    ax.axvline(0, color="k", lw=1); ax.set_yticks(ys); ax.set_yticklabels(names, fontsize=8); ax.set_title(f"{fr}: dRPS (AGG - CONST), 95% task CI")
    ax.set_xlabel("dRPS (negative = beats CONST); red = gate fails"); ax.grid(True)
plt.tight_layout(); plt.savefig(EXP / "figures/drops_drps.png", dpi=130)
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for ax, fr in zip(axes, ("sealed", "loto")):
    for k, v in R["frames"][fr]["subsets"].items():
        ax.hist(v["drps_mean_all"], bins=40, alpha=0.5, label=f"size {k}")
    ax.axvline(R["frames"][fr]["full_gate"]["d"]["rps"]["mean"], color="k", ls="--", label="full panel")
    ax.axvline(0, color="r", lw=1); ax.set_title(f"{fr}: random-subset pools, dRPS vs CONST"); ax.set_xlabel("dRPS"); ax.legend(); ax.grid(True)
plt.tight_layout(); plt.savefig(EXP / "figures/subsets_drps.png", dpi=130)
print("\n".join(L[:3]))
