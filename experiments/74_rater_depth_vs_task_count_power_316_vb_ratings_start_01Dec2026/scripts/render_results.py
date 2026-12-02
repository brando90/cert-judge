#!/usr/bin/env python3
"""Render experiment 74 results.md from the JSON/CSV aggregates in results/ (every number in results.md comes from those files).

harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5; all statistics are deterministic CPU code, no model call produced any score.
Usage: python3 scripts/render_results.py   (writes ../results.md)
"""
from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
RES = Path(os.environ.get("EXP74_RESULTS", EXP / "results"))

SENTENCE = "harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5; all statistics are deterministic CPU code, no model call produced any score"
PRIMARY = ["api_gpt_4_1:ce_map", "api_gpt_5_4:ce_map", "snap_qwen3_8b:ce_map", "api_gpt_4_1_cot:ce_map",
           "ens_logit_avg_cemap", "H3_astra_native_probs:native", "h4_codex_astra:native"]
TRACE = [("N100_single_random", "N=100", 1.0), ("N200_T05_T08", "N=200", 2.0), ("N250", "N=250", 2.5), ("N251", "N=251", 2.51), ("N316_live", "N=316", 3.16)]
METRICS = ["rps", "ce", "tvd", "spearman", "pearson"]
MNAME = {"rps": "dRPS", "ce": "dCE", "tvd": "dTVD", "spearman": "Spearman", "pearson": "Pearson"}
FRAMES = [("loto", "25-task leave-one-task-out (LOTO)"), ("test", "10 sealed test tasks")]


def jl(name):
    return json.loads((RES / name).read_text())


def rcsv(name):
    with open(RES / name) as fh:
        return list(csv.DictReader(fh))


def g(x, nd=4):
    """General number format: 4 significant digits, plain notation for readability."""
    if x is None or x == "":
        return "n/a"
    x = float(x)
    if x != x:
        return "n/a"
    if x == 0:
        return "0"
    a = abs(x)
    if a >= 1000:
        return f"{x:,.0f}"
    if a >= 1:
        return f"{x:.3f}"
    return f"{x:.{nd}g}" if a >= 1e-3 else f"{x:.3g}"


def pw(x):
    """Power or probability with 2 decimals (no scientific notation)."""
    return "n/a" if x in (None, "") else f"{float(x):.2f}"


def pct(x):
    return "n/a" if x is None else f"{100 * float(x):.1f}%"


def ci(r):
    return f"{g(r['point'])} [{g(r['one']['lo'])}, {g(r['one']['hi'])}]"


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def arm_label(a):
    return a.replace(":native", " (native)").replace(":ce_map", " (ce_map)")


def med(xs):
    xs = sorted(x for x in xs if x is not None and x == x)
    n = len(xs)
    return float("nan") if n == 0 else (xs[n // 2] if n % 2 else 0.5 * (xs[n // 2 - 1] + xs[n // 2]))


def render() -> str:
    an, hyp, ks = jl("analysis_by_cohort.json"), jl("hypotheses.json"), jl("k_scaling.json")
    cv, log, meta = jl("cv_formulation.json"), jl("pins_and_fetch_log.json"), jl("run_meta.json")
    mproj = rcsv("m_projection_N316.csv")
    wr = rcsv("width_ratio_N316_over_N250.csv")
    kstar = rcsv("k_star.csv")
    hyp_eff = rcsv("hypothetical_effect_power.csv")
    ksp = rcsv("k_scaling_and_power.csv")
    L316 = an["N316_live"]
    H1, H2, H3, H4, SR = hyp["H1"], hyp["H2"], hyp["H3"], hyp["H4"], hyp["SUPPORTS_rule"]
    cohorts_present = [(k, lab, m) for k, lab, m in TRACE if k in an]

    def mp(frame, arm, metric):
        return next(r for r in mproj if r["frame"] == frame and r["arm"] == arm and r["metric"] == metric)

    def wrow(frame, arm, metric):
        return next(r for r in wr if r["frame"] == frame and r["arm"] == arm and r["metric"] == metric)

    out = []
    w = out.append

    # ------------------------------------------------------------------ title and bottom line
    w("# Experiment 74 results: rater depth versus task count, 316 live VeriBench ratings")
    w("")
    w(f"Date: 12-01-2026 (America/Los_Angeles). Pre-registration: `PREREG.md` (not edited). {SENTENCE}. Cost: $0, no API, no model call.")
    w("")
    w("## Bottom line")
    w("")
    med_w_rps = {fr: med([float(wrow(fr, a, 'rps')['width_ratio_N316_over_N250']) for a in PRIMARY]) for fr, _ in FRAMES}
    med_w_ce = {fr: med([float(wrow(fr, a, 'ce')['width_ratio_N316_over_N250']) for a in PRIMARY]) for fr, _ in FRAMES}
    med_w_tvd = {fr: med([float(wrow(fr, a, 'tvd')['width_ratio_N316_over_N250']) for a in PRIMARY]) for fr, _ in FRAMES}
    c1, c2, c3 = SR["C1_median_between_task_share"], SR["C2_median_predicted_width_ratio_m32"], SR["C3_median_beta_rps"]
    verdict_txt = SR["verdict"]
    if verdict_txt.startswith("NEITHER"):
        verdict_txt = "NOT SUPPORTED as pre-registered (the SUPPORTS rule is not met, and the REFUTES rule is not met either)"
    c3_dir = "more slowly" if c3 > -0.35 else "faster"
    beta_all = [H3["beta_rps"][a] for a in PRIMARY]
    w(f"**Verdict on the task-count bottleneck claim (the SUPPORTS rule in PREREG section 4): {verdict_txt}.** "
      f"C1 between-task share of the variance of dRPS vs CONST, median over the 7 representative arms: {pct(c1['loto'])} (25-task LOTO) and {pct(c1['test'])} (10 test tasks), threshold at least 70%: {'pass' if SR['C1_pass'] else 'FAIL'}. "
      f"C2 predicted CI-width ratio when ratings per item go from 3.16 to 32 on the same tasks (RPS): median {g(c2['loto'])} (LOTO) and {g(c2['test'])} (test), threshold above 0.85: {'pass' if SR['C2_pass'] else 'FAIL'}. "
      f"C3 width ~ K^beta over K = 5, 10, 15, 20, 25, median beta for dRPS: {g(c3)} (per arm {g(min(beta_all))} to {g(max(beta_all))}), required range -0.65 to -0.35: {'pass' if SR['C3_pass'] else 'FAIL'}"
      + ("" if SR["C3_pass"] else f" (the width falls {c3_dir} than K^-0.35)") + ". "
      f"The REFUTES rule (within-item share above 30% and ratio at most 0.85) {'fired' if SR['refutes_rule_fired'] else 'did not fire'}. "
      "In words: more raters on the same 100 files are not what would narrow the dRPS CIs (C1 and C2 agree with the task-count claim), but the measured task-count curve is shallower than the 1/sqrt(K) the claim relies on, so it does not fully pass either.")
    w("")
    w("What the numbers say, RPS first, then CE, then TVD (Spearman and Pearson are secondary columns in the tables below):")
    w("")
    w(f"- Adding 66 ratings on the same 100 files (N=250 to N=316) changed the one-stage task-bootstrap 95% CI width, median over the 7 representative arms, to {g(med_w_rps['loto'])} x (dRPS, LOTO), {g(med_w_ce['loto'])} x (dCE, LOTO), {g(med_w_tvd['loto'])} x (dTVD, LOTO); on the 10 test tasks {g(med_w_rps['test'])} x, {g(med_w_ce['test'])} x, {g(med_w_tvd['test'])} x. A ratio above 0.95 is labelled task-limited, 0.85 to 0.95 modestly tighter, at most 0.85 materially tighter.")
    w(f"- The within-item rater share of the dRPS variance at N=316 (analytic law of total variance) is {pct(SR['within_share_median']['loto'])} (LOTO) and {pct(SR['within_share_median']['test'])} (test), medians over the 7 arms. The projection to 10 and 32 raters per item gives a dRPS width ratio of {g(med([float(mp('loto', a, 'rps')['predicted_width_ratio_m10']) for a in PRIMARY]))} and {g(med([float(mp('loto', a, 'rps')['predicted_width_ratio_m32']) for a in PRIMARY]))} (LOTO medians); even infinitely many raters would leave {g(med([float(mp('loto', a, 'rps')['predicted_width_ratio_m_inf']) for a in PRIMARY]))} of the width.")
    pt_loto = {a: L316["loto"][a] for a in PRIMARY}
    worse = [a for a in PRIMARY if pt_loto[a]["rps"]["point"] > 0]
    w(f"- Observed effect on the 25 tasks (LOTO, N=316): " + "; ".join(f"{arm_label(a)} dRPS {g(pt_loto[a]['rps']['point'])} (CI [{g(pt_loto[a]['rps']['one']['lo'])}, {g(pt_loto[a]['rps']['one']['hi'])}]), dCE {g(pt_loto[a]['ce']['point'])}, dTVD {g(pt_loto[a]['tvd']['point'])}" for a in PRIMARY) + ".")
    if worse:
        w(f"- Also against reading task count as the fix: {len(worse)} of the 7 arms ({', '.join(arm_label(a) for a in worse)}) have a positive dRPS vs CONST (the judge is worse than the marginal-fit baseline) on the 25-task LOTO frame, so more tasks cannot give them a CI with hi < 0 at the observed effect; the K* needed for 80% power is infinite for them (table in section 6). Task count only helps to resolve the sign of the effect, it does not make a worse-than-CONST judge win.")
    ncf = H3["n_arms_beta_in_range"]
    fr_k80 = H3["K_power80_continuous_observed_effect"]
    w(f"- Against the task-count claim as stated: H3 is {H3['verdict']}. beta for dRPS is inside -0.65 to -0.35 for {ncf['rps']} of 7 arms and for Spearman for {ncf['spearman']} of 7 arms; the K needed to halve the 10-task width from the fitted beta is inside 30 to 50 for {H3['n_arms_K_half_in_30_50']} of 7 arms (fitted values {g(min(v for v in H3['K_half_continuous_fitted_beta'].values() if v))} to {g(max(v for v in H3['K_half_continuous_fitted_beta'].values() if v))} tasks, versus 40 under 1/sqrt(K)). At the observed effect the 80%-power K is {g(fr_k80['H3_astra_native_probs:native'])} for H3_astra_native_probs and {g(fr_k80['h4_codex_astra:native'])} for h4_codex_astra (the H3 claim was 15 or fewer for both: {'true' if all(H3['frontier_K_power80_le_15'].values()) else 'false'}); at the assumed |dRPS| = 0.025 the planning numbers are in section 6.")
    wl = {a: float(wrow('loto', a, 'rps')['width_ratio_N316_over_N250']) for a in PRIMARY}
    w(f"- Width did not shrink with the extra ratings: the one-stage dRPS CI width at N=316 is {g(min(wl.values()))} to {g(max(wl.values()))} x the N=250 width across the 7 arms on LOTO (median {g(med_w_rps['loto'])}). The 66 new ratings change the item histograms and, because ce_map and CONST are refit, the effect estimates themselves, so this is not a clean rater-depth effect; it does show the width is driven by the tasks and the effect size, not by the rater count.")
    cvp, cv3 = H4["N316_live"]["rps3_minus_pearson3_pooled"], H4["N316_live"]["rps3_minus_rps4_pooled"]
    ce_alt = cv["N316_live"]["pooled"]["rps_3_minus_rps_4_20"]["ce"]
    w(f"- Formulation 3 versus 4 (N=316, pooled 7 arms): RPS selection beats Pearson selection under formulation 3 (dRPS {g(cvp['diff'])}, CI [{g(cvp['lo'])}, {g(cvp['hi'])}], dCE and dTVD agree); rps_3 minus rps_4 is {g(cv3['diff'])} [{g(cv3['lo'])}, {g(cv3['hi'])}] in dRPS, a tie, so 4 is kept. On CE, matched-budget 4_20 beats 3 (rps_3 minus rps_4_20 in CE {g(ce_alt['diff'])} [{g(ce_alt['lo'])}, {g(ce_alt['hi'])}], {ce_alt['verdict']}); under formulation 3 the selection picks CONST in many folds for the ce_map judges (section 7), formulation 4 almost never, without a measurable RPS cost.")
    w(f"- H1 {H1['verdict']}, H2 {H2['verdict']}, H3 {H3['verdict']}, H4 on N=316: {H4['N316_live']['verdict']} (on N=250: {H4['N250']['verdict']}).")
    w("")

    # ------------------------------------------------------------------ hypotheses and rule
    w("## 1. What was pre-registered (plain statement)")
    w("")
    w("Decision rules (PREREG section 4):")
    w("")
    w("- Gain / beats: mean paired task difference below 0 and 95% CI upper end below 0. In formulation 3 versus 4, ties go to 4 (AGENTS.md line 73).")
    w("- Tighter CI: width ratio at most 0.85 is materially tighter; between 0.85 and 0.95 modestly tighter; above 0.95 task-limited / unchanged.")
    w("- SUPPORTS the task-count bottleneck claim if C1 (between-task variance at least 70% of the variance of dRPS vs CONST for the representative ce_map and frontier arms at N=316), C2 (predicted width ratio above 0.85 when m goes from 3.16 to 32) and C3 (width ~ K^beta with beta in [-0.65, -0.35] over K = 5..25) all hold. If the within-item rater variance is above 30% and m = 32 gives a ratio at most 0.85, the result REFUTES the task-only bottleneck and favours more raters on the existing 100 files.")
    w("")
    w("Hypotheses:")
    w("")
    w("- H1: between-task variance is at least 75% of the dRPS estimator variance for api_gpt_4_1 (ce_map), ens_logit_avg_cemap and H3_astra_native_probs at N=316.")
    w("- H2: going from m = 3.16 to m = 32 ratings per item on the fixed tasks shrinks the 25-task dRPS CI width by less than 15% (ratio above 0.85).")
    w("- H3: for K = 5..25 (200 random task subsets per K) RPS and Spearman widths scale as K^(-0.5 +- 0.15); K* of about 30 to 50 tasks halves the 10-task width and gives 80% power for modest ce_map gains (|dRPS| 0.0025 to 0.005); strong frontier gains (|dRPS| about 0.025) reach 80% power by K* of 15 or fewer.")
    w("- H4: in 5x5 task CV on N=316, RPS selection beats Pearson selection under formulation 3 (dRPS < 0, hi < 0), while formulations 3 and 4 are tied (CI on rps_3 - rps_4 covers 0).")
    w("")
    w("### Verdicts")
    w("")
    h1rows = [[arm_label(a), pct(H1["between_task_share_dRPS"]["loto"][a]), pct(H1["between_task_share_dRPS"]["test"][a])] for a in H1["between_task_share_dRPS"]["loto"]]
    w("**H1 " + H1["verdict"] + ".** Between-task share of dRPS variance (needs at least 75% in each frame):")
    w("")
    w(table(["arm", "LOTO, 25 tasks", "test, 10 tasks"], h1rows))
    w("")
    h2rows = [[arm_label(a), g(H2["predicted_width_ratio_m32_dRPS"]["loto"][a]), g(H2["predicted_width_ratio_m32_dRPS"]["test"][a])] for a in PRIMARY]
    w("**H2 " + H2["verdict"] + ".** Predicted dRPS width ratio, m = 3.16 to 32 (needs above 0.85 for every arm in each frame; medians LOTO " + g(H2["median_by_frame"]["loto"]) + ", test " + g(H2["median_by_frame"]["test"]) + "):")
    w("")
    w(table(["arm", "LOTO, 25 tasks", "test, 10 tasks"], h2rows))
    w("")
    h3rows = []
    for a in PRIMARY:
        h3rows.append([arm_label(a), g(H3["beta_rps"][a]), g(H3["beta_spearman"].get(a)),
                       g(H3["K_half_continuous_fitted_beta"].get(a)),
                       g(H3["K_power80_continuous_observed_effect"].get(a)) if H3["K_power80_continuous_observed_effect"].get(a) is not None else "never (effect not below 0)"])
    w("**H3 " + H3["verdict"] + ".** Components: (a) beta in range for all arms and both metrics: " + str(H3["components"]["a_beta_in_range_all_arms"]) + "; (b) fitted-beta K to halve the 10-task width in 30 to 50 for all arms: " + str(H3["components"]["b_K_half_in_30_50_all_arms"]) + "; (c) frontier arms reach 80% power by K = 15 at the observed effect: " + str(H3["components"]["c_frontier_power80_by_15"]) + ".")
    w("")
    w(table(["arm", "beta dRPS", "beta Spearman", "K to halve 10-task width (fitted beta)", "K for 80% power at observed LOTO dRPS (1/sqrt(K) planning law)"], h3rows))
    w("")
    for n in ("N316_live", "N250"):
        h = H4[n]
        a, b = h["rps3_minus_pearson3_pooled"], h["rps3_minus_rps4_pooled"]
        w(f"**H4 on {n.replace('_live', '')}: {h['verdict']}.** Pooled over the 7 judge arms, mean paired 25-task difference: rps_3 minus pearson_3 = {g(a['diff'])} [{g(a['lo'])}, {g(a['hi'])}] ({a['verdict']}); rps_3 minus rps_4 = {g(b['diff'])} [{g(b['lo'])}, {g(b['hi'])}] ({b['verdict']}).")
        w("")

    # ------------------------------------------------------------------ main tables
    w("## 2. Judges versus CONST at N=316 (point and 95% one-stage task-bootstrap CI)")
    w("")
    w("dX_vs_CONST = judge minus CONST, lower is better, negative means the judge beats CONST. CONST is the Laplace-smoothed marginal fit on the training tasks. Primary metrics first (dRPS, dCE, dTVD), then Spearman and Pearson (diagnostic, higher is better). B = 2,000, seed 69.")
    w("")
    for fr, lab in FRAMES:
        w(f"**{lab}**")
        w("")
        rows = []
        for a in PRIMARY:
            r = L316[fr][a]
            rows.append([arm_label(a)] + [ci(r[m]) for m in METRICS])
        w(table(["arm", "dRPS", "dCE", "dTVD", "Spearman", "Pearson"], rows))
        w("")
    w("All 13 arms (native and ce_map for 6 judges plus the ensemble) and all cohorts are in `results/ci_trace_by_cohort.csv`.")
    w("")

    w("## 3. CI width along the real arrival trajectory, N=100 to N=316")
    w("")
    w("Each cell is the 95% CI width of the one-stage task bootstrap (tasks resampled, observed rating lists held fixed). N=100 is one rater per item (seeded random pick of T05 or T08, per item); N=200 is T05 + T08; N=250 and N=251 are the two committed snapshots; N=316 is the frozen live snapshot. The two-stage (task-then-rater) width for dRPS is in the last column; at m = 1 the rater stage is degenerate and not computed. Widths for all metrics and arms: `results/ci_trace_by_cohort.csv`.")
    w("")
    for fr, lab in FRAMES:
        w(f"**{lab}**")
        w("")
        rows = []
        for a in PRIMARY:
            for ck, lab2, mm in cohorts_present:
                r = an[ck][fr][a]
                two = r["rps"]["two"]["width"] if r["rps"].get("two") else None
                rows.append([arm_label(a), lab2, mm] + [g(r[m]["one"]["width"]) for m in METRICS] + [g(two) if two is not None else "n/a (m=1)"])
        w(table(["arm", "cohort", "ratings per item", "dRPS width", "dCE width", "dTVD width", "Spearman width", "Pearson width", "dRPS two-stage width"], rows))
        w("")
    w("**N=250 to N=316 width ratio (one-stage), per frame and metric, median over the 7 arms** (label by the rule in section 1):")
    w("")
    rows = []
    for fr, lab in FRAMES:
        for m in METRICS:
            vals = [float(wrow(fr, a, m)["width_ratio_N316_over_N250"]) for a in PRIMARY]
            lo, hi, md = min(vals), max(vals), med(vals)
            lab_m = "materially tighter" if md <= 0.85 else ("modestly tighter" if md < 0.95 else "task-limited / unchanged")
            rows.append([lab, MNAME[m], g(md), f"{g(lo)} to {g(hi)}", lab_m])
    w(table(["frame", "metric", "median ratio", "range over 7 arms", "label (of the median)"], rows))
    w("")
    w("Per-arm ratios and labels: `results/width_ratio_N316_over_N250.csv`.")
    w("")

    # ------------------------------------------------------------------ variance split
    w("## 4. Variance split at N=316: between-task versus within-item rater")
    w("")
    w("Between-task share = (V_total - V_within) / V_total, with V_total the one-stage task-bootstrap-equivalent variance of the mean task difference. For dRPS and dCE V_within is the exact unbiased law-of-total-variance estimate. For dTVD, Spearman and Pearson (not linear in the rating histogram) V_within is the plug-in variance of a rater-only bootstrap, which is biased low, so their within shares are lower bounds. Within share = 1 - between share.")
    w("")
    for fr, lab in FRAMES:
        w(f"**{lab}: within-item rater share of variance**")
        w("")
        rows = []
        for a in PRIMARY:
            r = L316[fr][a]
            rows.append([arm_label(a)] + [pct(r[m]["decomp"]["share_within"]) for m in METRICS])
        w(table(["arm", "dRPS", "dCE", "dTVD (plug-in)", "Spearman (plug-in)", "Pearson (plug-in)"], rows))
        w("")

    w("## 5. Rater depth: projected width at m = 10 and m = 32 ratings per item on the same tasks")
    w("")
    w("Predicted width ratio = sqrt((V_between + V_within(m)) / V_total) with V_within(m) = V_within at one rating per item divided by m. This is an extrapolation (no data exist at m = 10 or 32): the denominator for m = 32 is 3,200 cells, 316 are scored. 'm to infinity' is the floor sqrt(V_between / V_total). 'Literal two-stage' recomputes the ratio treating the two-stage bootstrap variance (which counts within-item noise twice) as the baseline.")
    w("")
    for fr, lab in FRAMES:
        w(f"**{lab}**")
        w("")
        rows = []
        for a in PRIMARY:
            rr = {m: mp(fr, a, m) for m in METRICS}
            rows.append([arm_label(a), g(rr["rps"]["predicted_width_ratio_m10"]), g(rr["rps"]["predicted_width_ratio_m32"]), g(rr["rps"]["predicted_width_ratio_m_inf"]),
                         g(rr["rps"]["literal_two_stage_ratio_m32"]), g(rr["ce"]["predicted_width_ratio_m32"]), g(rr["tvd"]["predicted_width_ratio_m32"]),
                         g(rr["spearman"]["predicted_width_ratio_m32"]), g(rr["pearson"]["predicted_width_ratio_m32"])])
        w(table(["arm", "dRPS m=10", "dRPS m=32", "dRPS m to infinity", "dRPS m=32 literal two-stage", "dCE m=32", "dTVD m=32", "Spearman m=32 (approx.)", "Pearson m=32 (approx.)"], rows))
        w("")
    w("Spearman and Pearson projections use the rater-only plug-in within variance with a 1/m scaling approximation. Full table: `results/m_projection_N316.csv` (N=250 version: `results/m_projection_N250.csv`).")
    w("")

    # ------------------------------------------------------------------ K scaling
    w("## 6. Task count: measured scaling (K <= 25) and planning projection (K > 25)")
    w("")
    w("Measured part: for each K in {5, 10, 15, 20, 25}, 200 random subsets of the 25 LOTO tasks (K = 25 is the single full set), each with a one-stage task bootstrap (B = 2,000, seed 69); width is the mean over subsets. beta is the slope of log(width) on log(K). Subsets of the same 25 tasks overlap strongly near K = 25, so the measured spread near 25 is understated. The planning projection beyond K = 25 is NOT measured: it assumes width proportional to 1/sqrt(K) from the measured K = 25 width.")
    w("")
    rows = []
    for a in PRIMARY:
        raw = ks["raw"][a]["rps"]
        b = ks["beta"][a]
        rows.append([arm_label(a)] + [g(raw[str(K)]["mean_width"]) for K in (5, 10, 15, 20, 25)] + [g(raw["25"]["mean_width"] / raw["10"]["mean_width"])] + [g(b[m]) for m in METRICS])
    w(table(["arm", "dRPS width K=5", "K=10", "K=15", "K=20", "K=25", "K=25 / K=10", "beta dRPS", "beta dCE", "beta dTVD", "beta Spearman", "beta Pearson"], rows))
    w("")
    w("**Planning projection (NOT measured), dRPS, effect = observed LOTO dRPS at N=316.** Width from the measured K = 25 width times sqrt(25 / K); power = P(point + 1.96 se < 0) with a normal approximation.")
    w("")
    rows = []
    for a in PRIMARY:
        base = {int(r["K"]): r for r in ksp if r["arm"] == a and r["metric"] == "rps" and r["kind"] == "planning_projection"}
        meas = {int(r["K"]): r for r in ksp if r["arm"] == a and r["metric"] == "rps" and r["kind"] == "measured_empirical_subsets"}
        rows.append([arm_label(a), g(L316["loto"][a]["rps"]["point"])] + [f"{g(base[K]['mean_width'])} / {pw(base[K]['power_ci_hi_lt0'])}" for K in (35, 50, 75)] + [g(meas[25]["power_ci_hi_lt0"], 2)])
    w(table(["arm", "observed dRPS", "K=35 width / power", "K=50", "K=75", "measured power at K=25"], rows))
    w("")
    w("**K* (RPS).** 'Halve' = width at most 0.50 of the K = 10 width. 'Grid' reads the first K in {5, 10, 15, 20, 25, 35, 50, 75} meeting the rule (kind tells whether it is measured or a planning projection). Under the 1/sqrt(K) law the width halves at K = 40 exactly. Power K at the observed effect is infinite when the observed dRPS is not below 0.")
    w("")
    rows = []
    for a in PRIMARY:
        r = next(x for x in kstar if x["arm"] == a and x["metric"] == "rps")
        k80 = r["K_power80_continuous_sqrt_law"]
        rows.append([arm_label(a), g(r["effect_mu_LOTO25"]), g(r["beta"]), r["K_half_grid"] or "above 75", r["K_half_grid_kind"] or "", g(r["K_half_continuous_fitted_beta"]),
                     "never (effect not below 0)" if k80 in ("", None) else g(k80), r["K_power80_grid"] or "none up to 75"])
    w(table(["arm", "observed dRPS", "beta", "K half (grid)", "grid kind", "K half (fitted beta, continuous)", "K for 80% power (1/sqrt(K), continuous)", "K for 80% power (grid)"], rows))
    w("")
    w("**Hypothetical effects** (what H3 assumed: modest ce_map gains 0.0025 to 0.005, strong frontier gains 0.025), using each arm's measured K = 25 width and the 1/sqrt(K) law. Planning numbers, not measurements.")
    w("")
    rows = []
    for a in PRIMARY:
        for r in hyp_eff:
            if r["arm"] == a:
                rows.append([arm_label(a), r["assumed_dRPS"], pw(r["power_at_K10"]), pw(r["power_at_K25"]), g(r["K_power80_continuous_sqrt_law"]), r["K_power80_grid"] or "none up to 75"])
    w(table(["arm", "assumed dRPS", "power at K=10", "power at K=25", "K for 80% power (continuous)", "K for 80% power (grid)"], rows))
    w("")
    w("Full measured tables for all arms and metrics, with p10 and p90 widths: `results/k_scaling_and_power.csv`, `results/k_star.csv`.")
    w("")

    # ------------------------------------------------------------------ CV
    w("## 7. Repeated 5x5 task CV: formulation 3 versus 4, RPS versus Pearson selection")
    w("")
    w("5 repeats (seeded permutations default_rng(69 + r)) of 5 disjoint folds of 5 tasks. For each outer test fold the next fold is the validation set and the other 15 tasks are train. Formulation 4 fits and selects on the 15 train tasks (4_20: fits and selects on all 20 non-test tasks); formulation 3 fits on the 15 train tasks and selects on the 5 validation tasks. Candidates per judge: native, ce_map, pearson_map and CONST (ensemble: log pool of ce_maps and CONST). Out-of-fold losses are averaged over the 5 repeats per task; differences are paired over the 25 tasks (B = 2,000, seed 69). const_15 is CONST fitted on the 15 train tasks. 'first_beats' means the first arm has mean < 0 and CI hi < 0; otherwise tie (ties go to formulation 4).")
    w("")
    for n in ("N316_live", "N250"):
        cs = cv[n]
        w(f"**{n.replace('_live', '')}: mean out-of-fold test loss per arm, pooled over the 7 judge arms** (lower is better)")
        w("")
        rows = [[k, g(v["rps"]), g(v["ce"]), g(v["tvd"])] for k, v in cs["mean_test_loss_per_arm_pooled"].items()]
        w(table(["arm (objective_formulation)", "RPS", "CE", "TVD"], rows))
        w("")
        w(f"**{n.replace('_live', '')}: paired differences, pooled over the 7 judge arms (mean [95% CI], verdict)**")
        w("")
        rows = []
        for cname, d in cs["pooled"].items():
            rows.append([cname] + [f"{g(d[m]['diff'])} [{g(d[m]['lo'])}, {g(d[m]['hi'])}] {d[m]['verdict']}" for m in ("rps", "ce", "tvd")])
        w(table(["difference", "RPS", "CE", "TVD"], rows))
        w("")
        w(f"**{n.replace('_live', '')}: per judge verdicts on RPS**")
        w("")
        rows = []
        for j, d in cs["per_judge"].items():
            sc = cs["selection_counts"][j]
            const3 = sc["rps_3"].get("const", 0)
            const4 = sc["rps_4"].get("const", 0)
            rows.append([j, f"{g(d['rps_3_minus_pearson_3']['rps']['diff'])} {d['rps_3_minus_pearson_3']['rps']['verdict']}", f"{g(d['rps_3_minus_rps_4']['rps']['diff'])} {d['rps_3_minus_rps_4']['rps']['verdict']}",
                         f"{const3} / 25", f"{const4} / 25"])
        w(table(["judge", "rps_3 - pearson_3", "rps_3 - rps_4", "folds picking CONST under rps_3", "folds picking CONST under rps_4"], rows))
        w("")
    w("Everything (all comparisons, per-judge, selection counts): `results/cv_formulation.json`.")
    w("")

    # ------------------------------------------------------------------ pins and fetch log
    w("## 8. Data, pins and fetch log")
    w("")
    w(f"- Ratings source: {log['source']}; snapshot SHA-256 {log['snapshot_file_sha256']}. Fetched {log['fetched_utc']} = {log['fetched_pacific']}. The snapshot itself is not committed; only aggregates are.")
    w(f"- Sheets listed: {log['sheets_listed']} ({log['sheets_listed_non_A1']} excluding A1, who is excluded from all analyses); fetched without error: {log['sheets_fetched_ok']}. Failed: " + "; ".join(f"{k}: {v}" for k, v in log["sheets_failed"].items()) + ". T30 failed with HTTP 401 and is counted as unmeasured, not dropped.")
    w(f"- Denominators: {log['sheets_listed_non_A1']} non-A1 sheets x 100 files = {log['denominator_cells_non_A1_sheets']:,} cells; {log['denominator_cells_accessible_non_A1']:,} accessible; {log['total_non_A1_scored']} scored ({pct(log['fraction_scored_of_all_cells'])} of all cells, {pct(log['total_non_A1_scored'] / log['denominator_cells_accessible_non_A1'])} of accessible cells). {len(log['sheets_zero_scores'])} accessible sheets had zero scores.")
    w("- Scored ratings per rater ID (IDs only, no names): " + ", ".join(f"{k}: {v}" for k, v in log["per_rater_id_scored_counts"].items()) + ".")
    w("")
    rows = []
    for k, lab, mm in [("N100_single_random", "N=100 (one rater per item, seeded random pick)", 1.0)] + [(k, lab, m) for k, lab, m in TRACE[1:]] + [("N100_single_T05", "N=100 T05 only (sensitivity)", 1.0), ("N100_single_T08", "N=100 T08 only (sensitivity)", 1.0)]:
        if k in log["cohort_n_ratings"]:
            rows.append([k, log["cohort_n_ratings"][k], g(log["cohort_mean_raters_per_item"][k]), ", ".join(f"{a}: {b}" for a, b in sorted(log["cohort_rater_id_counts"][k].items())),
                         ", ".join(f"{a} raters: {b} items" for a, b in log["cohort_raters_per_item_distribution"][k].items())])
    w(table(["cohort", "ratings", "mean raters per item", "ratings by rater ID", "items by number of ratings"], rows))
    w("")
    w("All SHA-256 pins checked before the run (the script refuses to run on a mismatch):")
    w("")
    w(table(["file", "expected prefix", "actual SHA-256", "ok"], [[f["name"], f["expected_prefix"][:12], f["actual_sha256"][:16] + "...", f["ok"]] for f in log["pins"]["files"]]))
    w("")
    w(f"cert-judge HEAD at run time {log['pins']['cert_judge_head'][:12]} (PREREG pin c44586a87 is an ancestor: {log['pins']['cert_judge_pinned_commit_is_ancestor_of_head']}); trustworthy-theorem-judges HEAD {log['pins']['ttj_head'][:12]} (matches PREREG pin: {log['pins']['ttj_head_matches_pin']}).")
    w("")
    w("![variance and power](results/fig_variance_and_power_316.png)")
    w("")
    w("Figure: `results/fig_variance_and_power_316.png`. Panel 1: dRPS CI width versus ratings per item (measured N=100, 200, 250, 251 to 316, projected m = 10, 32). Panel 2: width versus task count K (measured up to 25, dashed planning projection beyond). Panel 3: power (share of subsets with CI hi < 0 at the observed effect). `ax.grid(True)` is on every axis. After the main run the figure was re-drawn from the saved result files with one change, the panel 1 title (it said width barely moves; the measured width rose from N=250 to N=316, see section 3), so the title now reads no narrowing, measured or projected.")
    w("")

    # ------------------------------------------------------------------ deviations and caveats
    w("## 9. Deviations from the PREREG, stated plainly")
    w("")
    for s in DEVIATIONS:
        w("- " + s)
    w("")
    w("## 10. Caveats and what was not checked")
    w("")
    for s in CAVEATS:
        w("- " + s)
    w("")
    w("## 11. Reproduction")
    w("")
    w(f"`unset OPENAI_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY XAI_API_KEY; $HOME/.venvs/cj72/bin/python scripts/run_exp74.py` then `python3 scripts/render_results.py`. B = {meta['B']}, seed {meta['seed']}, {meta['subsets_per_K']} random task subsets per K; wall time {meta['wall_seconds'] / 60:.0f} minutes on CPU; run {meta['run_date']}. Python {meta['python'].split()[0]}, numpy {meta['numpy']}, scipy {meta['scipy']}, matplotlib {meta['matplotlib']}. {SENTENCE}; cost $0.")
    w("")
    return "\n".join(out)


DEVIATIONS = [
    "Fetch time. The PREREG header says the live readback was at 11:51:44 PST; the frozen snapshot manifest says 12-01-2026 11:47:42 PST (2026-12-01T19:47:42Z). The analysis uses the frozen snapshot (shared with experiments 72 and 73), as instructed, and no new fetch was made; the optional read-only live mode in `run_exp74.py` (`--live-fetch`) was not run. The 316-rating count matches the PREREG.",
    "Repository pin. The PREREG pins cert-judge HEAD c44586a8; the checkout used is a later commit that has c44586a8 as an ancestor. All pinned file SHA-256 values match.",
    "N100_single. The PREREG says 'random/paired single rater from T05/T08'. The main N=100 cohort is one seeded random pick (seed 69) of T05 or T08 per item; T05-only and T08-only cohorts are computed as sensitivities and are in `results/analysis_by_cohort.json`. N=100 has no two-stage interval (the rater stage is degenerate at m = 1).",
    "The two-stage bootstrap is reported as specified, but it counts within-item noise twice (the observed item histograms already carry rater noise, so resampling raters inside a task-bootstrap draw adds it again). The primary decomposition is therefore the exact law-of-total-variance split (unbiased for dRPS and dCE), and the predicted m = 32 ratios use it; the literal two-stage ratios are given next to them.",
    "H2 is judged on the analytic m = 32 projection of the 25-task dRPS CI width because no data exist at m = 32. The PREREG wording 'two-stage CI width' is read as that projection; the literal two-stage ratio is in section 5.",
    "K beyond 25 is not measurable with 25 tasks. Everything for K = 30 to 75 is a labelled planning projection (width proportional to 1/sqrt(K) from the measured K = 25 width); the measured subsets (K = 5..25) are never mixed with it.",
    "The figure has three panels (rater depth; width versus K; power versus K) rather than two, so that width and power are not on one axis. All panels have `ax.grid(True)`.",
    "PREREG item 3 of the research question mentions a per-judge test as in 69C; here formulations 3 and 4 are compared in pooled form over the 7 judge arms and per judge, each with 25-task paired bootstrap, in the 5x5 CV. The 69C selection candidates (native, ce_map, pearson_map, CONST) are used.",
    "Spearman and Pearson subset-width curves and beta values exist for the 7 representative arms only (RPS, CE, TVD for all 13 arms).",
    "H1, H2 and H3 are scored 'HOLDS' only if every named arm passes in every frame (LOTO and 10-task test). The tables show every arm so a reader can apply a looser rule; this is stricter than a median rule. The SUPPORTS rule uses medians over the 7 representative arms, as the PREREG words 'across the representative judges'.",
]

CAVEATS = [
    "Cohort-to-cohort width comparisons (section 3) mix rater depth with which ratings were added and with refitting of ce_map and CONST on each cohort's own ratings. The new N=316 ratings (mainly T10 and V04) are not a random draw of extra raters, so a wider interval at N=316 than at N=250 is not evidence that more raters widen intervals; it only shows the width is not rater-count-limited.",
    "The forecasts are frozen: only the evaluation side (which tasks, which raters) is resampled. Sampling variation from fitting ce_map on the training tasks, and from the judges' own sampling, is not part of the CIs. The within-item rater component therefore covers evaluation-side rater sampling only.",
    "For dTVD, Spearman and Pearson the within-item share is a rater-only bootstrap plug-in and is biased low (lower bound); the 70% / 30% thresholds were applied to dRPS only, where the split is exact.",
    "H3_astra_native_probs has exactly zero probabilities. It is scored as is with the canonical 1e-12 floor in CE, so its dCE is dominated by that floor; dRPS and dTVD are not affected in that way.",
    "Random subsets of 25 tasks drawn without replacement from the same 25 tasks overlap heavily as K approaches 25, so the measured width spread and power near K = 25 are optimistic, and K = 25 is a single set. The 1/sqrt(K) projections additionally assume the observed effect and variance carry over to new tasks.",
    "Power in section 6 is computed at the observed LOTO effect, which for several arms is positive (judge worse than CONST). Observed effects are noisy estimates; the hypothetical-effect table separates that from the PREREG's assumed effects.",
    "H2 is scored on its quantitative m = 3.16 to 32 width_ratio > 0.85 clause only (the earlier m = 1 to 2 to 3.16 part of the PREREG sentence is described in section 3, where the measured widths rose). H3 width-halving uses the K = 10 mean width of random 25-task subsets as the baseline, because K = 15, 20, 25 cannot be drawn from the 10 test tasks.",
    "The LOTO frame refits ce_map and CONST on 24 tasks per fold; the test frame fits on the train tasks only. N=100 and N=200 cohorts refit on their own ratings.",
    "In the CV, validation has 5 tasks (20 files; fixed 69C split at N=316: train 10 tasks / 40 files / 129 ratings [101 at N=250], validation 5 tasks / 20 files / 63 ratings [47], test 10 tasks / 40 files / 124 ratings [102]), the same small-validation setting as 69C, so formulation 3's selection is noisy by construction; ties go to formulation 4.",
    "Reproduction checks against earlier experiments (in `tests/test_exp74.py`): the N=250 LOTO dRPS, dCE, dTVD, Spearman and Pearson of api_gpt_4_1 native with CI match 69B to 1e-9 or better; the train-fit ens_logit_avg_cemap test RPS matches 71A to about 3e-7 (iterative ce_map fit, single-thread BLAS here).",
    "Not checked: the live sheets were not re-read (frozen snapshot only); T30 (HTTP 401) is unmeasured. No rater-level analysis was done and none is possible without rater rows, which are intentionally not stored.",
    "No model, API or Lean call was made; there is nothing to audit on that side.",
]


def main():
    text = render()
    (EXP / "results.md").write_text(text)
    print(f"wrote {EXP / 'results.md'} ({len(text.splitlines())} lines)")


if __name__ == "__main__":
    main()
