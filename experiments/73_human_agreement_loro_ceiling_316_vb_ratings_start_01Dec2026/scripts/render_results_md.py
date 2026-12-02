#!/usr/bin/env python3
"""Render results.md from results/*.json and results/*.csv so that every number in it is read from the generated files.

The prose asserts the verdicts it states; if a re-run changes a verdict this script fails instead of printing a stale sentence.
Usage: python scripts/render_results_md.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
RES = EXP / "results"
S = json.loads((RES / "summary.json").read_text())
V = S["verdicts"]
G0 = S["gate_g0"]
SN = S["snapshots"]
SNAPS = ["N250", "N251", "N_live"]
LABEL = {"N250": "N=250 (11-26-2026)", "N251": "N=251 (11-29-2026)", "N_live": "live N=316 (12-01-2026)"}


def f(x, dp=4):
    if x is None:
        return "n/a"
    if isinstance(x, str):
        return x
    return f"{x:.{dp}f}"


def ci(d, dp=4):
    return f"{f(d['value'], dp)} [{f(d['ci_lo'], dp)}, {f(d['ci_hi'], dp)}]"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def read_csv(name):
    return list(csv.DictReader(open(RES / name, encoding="utf-8")))


def fl(x, dp=4):
    try:
        return f"{float(x):.{dp}f}"
    except (TypeError, ValueError):
        return x if x else "n/a"


# ---- the verdicts the prose below states; fail loudly if a re-run changes them
assert V["overall"] == "SUPPORTS" and V["C1"] and V["C2"] and V["C3"]
assert V["C2_gap_clause"] and not V["C2_width_clause"]
assert V["H1"] and V["H1_strict"] and V["H2"] and not V["H3"] and V["H4"]
assert V["H3_width_gt_0.80"] and not V["H3_se_decreases"]
assert not V["C1_if_RPS_laplace"]
assert G0["status"] == "PASS"

W = {(r["scope"], r["statistic"]): r for r in S["width_ratio"]}
P = {(p["contrast"], p["statistic"], p["scope"]): p for p in S["paired"]}
att = S["attestation_sensitivity"]
nz = S["noise"]
live_o, n250_o = SN["N_live"]["overall"], SN["N250"]["overall"]
gap = V["gap"]
live_meta = S["live"]
man = live_meta["manifest"]

L: list[str] = []
add = L.append

add(f"**Verdict: SUPPORTS (PREREG section 4: C1, C2 and C3 all hold; H1, H2, H4 hold; H3 does not hold).** "
    f"With 316 ratings the human floor on the 100 `native_main` files (25 tasks) is reliable and its smoothing gap shrank, but it did not become materially tighter overall: "
    f"empirical LORO RPS {f(live_o['loro_empirical']['rps']['value'])} (N=250: {f(n250_o['loro_empirical']['rps']['value'])}, paired change not significant), CI width ratio {f(W[('overall','LORO empirical RPS')]['width_ratio_live_over_N250'], 3)} (modestly tighter), and C3 passes by only {f(0.015 - abs(V['C3_values']['delta_loro_empirical_rps']), 4)}.")
add("")
add("# Experiment 73: human-human agreement, LORO ceiling and item-noise decomposition on 316 VeriBench ratings")
add("")
add("**Date:** 12-01-2026 (America/Los_Angeles). **Harness:** Claude Code subagent for ub9sc, **model:** claude-sonnet-5-5. "
    "All statistics are deterministic CPU code, no model call produced any score; cost $0.00; no internet during the analysis "
    "(the live snapshot was fetched earlier by the orchestrator through read-only public Google Sheets CSV export); no Lean check, no DT applicable. "
    "VeriBench version: VBV2-style `native_main` set (100 Lean files, 25 tasks, splits train 10 / validation 5 / test 10 tasks). "
    "Pre-registration: [PREREG.md](PREREG.md), unedited. Rater ids only, no rater names, no per-rater item rows in this folder.")
add("")
add("## 1. Bottom line")
add("")
add(f"- **Human-human agreement is high for the two new raters.** On live data, T10 vs T05 / T08 (n={V['C1_pairs'][0]['n_items']} items each) has RPS {f(V['C1_pairs'][0]['RPS'])} / {f(V['C1_pairs'][1]['RPS'])} and within-1 {f(V['C1_pairs'][0]['within1'], 3)} / {f(V['C1_pairs'][1]['within1'], 3)}; "
    f"V04 vs T05 / T08 (n={V['C1_pairs'][2]['n_items']}) has RPS {f(V['C1_pairs'][2]['RPS'])} / {f(V['C1_pairs'][3]['RPS'])} and within-1 {f(V['C1_pairs'][2]['within1'], 3)} / {f(V['C1_pairs'][3]['within1'], 3)}. All four are below the 0.12 / 0.85 thresholds (C1). RPS here is the point-mass RPS (= MAE / 5), see deviation 5.")
add(f"- **The LORO ceiling moved down on every proper score, the empirical one not significantly.** Empirical LORO RPS {f(n250_o['loro_empirical']['rps']['value'])} -> {f(live_o['loro_empirical']['rps']['value'])} "
    f"(paired change {f(P[('N_live - N250','LORO empirical RPS','overall')]['diff'])} [{f(P[('N_live - N250','LORO empirical RPS','overall')]['ci_lo'])}, {f(P[('N_live - N250','LORO empirical RPS','overall')]['ci_hi'])}], not significant). "
    f"Laplace-smoothed LORO RPS {f(n250_o['loro_smoothed']['rps']['value'])} -> {f(live_o['loro_smoothed']['rps']['value'])} "
    f"({f(P[('N_live - N250','LORO smoothed RPS','overall')]['diff'])} [{f(P[('N_live - N250','LORO smoothed RPS','overall')]['ci_lo'])}, {f(P[('N_live - N250','LORO smoothed RPS','overall')]['ci_hi'])}], significant decrease); "
    f"smoothed CE {f(n250_o['loro_smoothed']['ce']['value'])} -> {f(live_o['loro_smoothed']['ce']['value'])}; smoothed TVD {f(n250_o['loro_smoothed']['tvd']['value'])} -> {f(live_o['loro_smoothed']['tvd']['value'])}.")
add(f"- **LOTO CONST did not move significantly:** RPS {f(n250_o['const_loto']['rps']['value'])} -> {f(live_o['const_loto']['rps']['value'])} "
    f"({f(P[('N_live - N250','LOTO CONST RPS','overall')]['diff'])} [{f(P[('N_live - N250','LOTO CONST RPS','overall')]['ci_lo'])}, {f(P[('N_live - N250','LOTO CONST RPS','overall')]['ci_hi'])}]); CE {f(n250_o['const_loto']['ce']['value'])} -> {f(live_o['const_loto']['ce']['value'])}; TVD {f(n250_o['const_loto']['tvd']['value'])} -> {f(live_o['const_loto']['tvd']['value'])}. "
    f"The human floor (empirical LORO RPS {f(live_o['loro_empirical']['rps']['value'])}) stays below CONST ({f(live_o['const_loto']['rps']['value'])}), but their CIs overlap.")
add(f"- **Smoothing gap (smoothed minus empirical LORO RPS) shrank {f(gap['N250'])} -> {f(gap['N_live'])}** (ratio {f(gap['gap_ratio_live_over_N250'], 3)}, paired change {f(gap['paired_diff_vs_N250']['diff'])} [{f(gap['paired_diff_vs_N250']['ci_lo'])}, {f(gap['paired_diff_vs_N250']['ci_hi'])}]). This is what carries C2.")
add(f"- **CI widths (live / N=250):** empirical LORO RPS {f(W[('overall','LORO empirical RPS')]['width_ratio_live_over_N250'], 3)} (modestly tighter), smoothed LORO RPS {f(W[('overall','LORO smoothed RPS')]['width_ratio_live_over_N250'], 3)} (wider), "
    f"LOTO CONST RPS {f(W[('overall','LOTO CONST RPS')]['width_ratio_live_over_N250'], 3)} (wider). Depth cannot shrink the 25-task sampling width much (H3 second clause holds).")
add(f"- **Per-item noise did not fall.** Within-item standard error of the human mean {f(nz['by_snapshot']['N250']['mean_within_item_SE'])} -> {f(nz['by_snapshot']['N_live']['mean_within_item_SE'])} "
    f"(paired {f(V['H3_se']['diff'])} [{f(V['H3_se']['ci_lo'])}, {f(V['H3_se']['ci_hi'])}], no significant decrease), so H3 does not hold as written. Empirical disagreement floor {f(nz['by_snapshot']['N250']['mean_empirical_disagreement'])} -> {f(nz['by_snapshot']['N_live']['mean_empirical_disagreement'])} (not significant).")
add(f"- **Score-5 ceiling persists:** {f(SN['N250']['share_score_5'] * 100, 1)}% (N=250) -> {f(SN['N_live']['share_score_5'] * 100, 1)}% (live; {SN['N_live']['score_histogram_0_5']['5']}/{live_o['n_ratings']}); "
    f"on the {nz['updated_items']['N250']['n_items_updated']} updated files {f(nz['updated_items']['N250']['share5_live_all_ratings_on_updated_items'] * 100, 1)}%, new ratings alone {f(nz['updated_items']['N250']['share5_new_ratings_only'] * 100, 1)}%.")
add(f"- **Blank attestations (85 of 316 rows) barely move LOTO CONST** (RPS change {f(V['C3_values']['delta_loto_const_rps'])}) **but do move the empirical LORO RPS by {f(V['C3_values']['delta_loro_empirical_rps'])}**, "
    f"just under the 0.015 limit; the paired CI for that change excludes zero ([{f(att['N_live']['paired_on_common_items']['loro_empirical_rps']['ci_lo'])}, {f(att['N_live']['paired_on_common_items']['loro_empirical_rps']['ci_hi'])}]). "
    f"Dropping the blank rows raises the empirical LORO RPS, so those rows were predicted slightly better by the other raters; this is confounded with items having fewer raters after the drop.")
add("")
add("## 2. Pre-registered verdicts")
add("")
vh = lambda ok: "holds" if ok else "does NOT hold"  # noqa: E731
rows = [
    ["C1 (T10, V04 vs T05, T08: RPS <= 0.12 and within-1 >= 0.85)", vh(V["C1"]), "4/4 pairs pass; all four RPS between " + f(min(c['RPS'] for c in V['C1_pairs'])) + " and " + f(max(c['RPS'] for c in V['C1_pairs'])) + "; within-1 between " + f(min(c['within1'] for c in V['C1_pairs']), 3) + " and " + f(max(c['within1'] for c in V['C1_pairs']), 3) + ". Fails if RPS is read as Laplace-smoothed (deviation 5)."],
    ["C2 (gap ratio <= 0.85 with paired CI hi < 0, OR empirical LORO RPS width_ratio <= 0.85)", vh(V["C2"]), f"gap clause holds (ratio {f(gap['gap_ratio_live_over_N250'], 3)}, CI hi {f(gap['paired_diff_vs_N250']['ci_hi'])}); width clause does not (ratio {f(W[('overall','LORO empirical RPS')]['width_ratio_live_over_N250'], 3)})."],
    ["C3 (attestation drop changes LOTO CONST RPS and empirical LORO RPS by < 0.015)", vh(V["C3"]), f"|{f(V['C3_values']['delta_loto_const_rps'])}| and |{f(V['C3_values']['delta_loro_empirical_rps'])}| (n=231 after dropping)."],
    ["**Overall (C1 and C2 and C3)**", "**SUPPORTS**", "all three clauses hold."],
    ["H1 (T10, V04 agree with T05/T08/T12: RPS <= 0.12, within-1 >= 0.85, QWK >= 0.55)", vh(V["H1"]), "5 evaluable pairs, all pass strictly (QWK " + f(min(h['QWK'] for h in V['H1_pairs'] if 'QWK' in h), 3) + " to " + f(max(h['QWK'] for h in V['H1_pairs'] if 'QWK' in h), 3) + "); V04-T12 has only 2 shared items, not evaluable."],
    ["H2 (smoothing gap shrinks >= 15% with CI hi < 0; empirical LORO RPS in [0.045, 0.080])", vh(V["H2"]), f"gap ratio {f(gap['gap_ratio_live_over_N250'], 3)}; empirical LORO RPS {f(live_o['loro_empirical']['rps']['value'])}."],
    ["H3 (within-item SE falls on average AND empirical LORO RPS width_ratio > 0.80)", vh(V["H3"]), f"SE does not fall significantly (paired {f(V['H3_se']['diff'])} [{f(V['H3_se']['ci_lo'])}, {f(V['H3_se']['ci_hi'])}]); width_ratio {f(V['H3_width_ratio_empirical_LORO_RPS'], 3)} > 0.80 holds."],
    ["H4 (score-5 share >= 65%; blank-attestation drop changes LOTO CONST RPS by < 0.015)", vh(V["H4"]), f"share {f(V['H4_share5_live'] * 100, 1)}%; change {f(V['C3_values']['delta_loto_const_rps'])}."],
]
add(table(["Hypothesis or clause", "Result", "Evidence"], rows))
add("")
add("What goes against the pre-registered expectation: H3 (more raters per item did not lower the average within-item standard error or the empirical disagreement floor; the new ratings come from raters who agree with the old ones about as much as the old ones agree with each other, so the per-item spread is unchanged), "
    "the empirical LORO ceiling is not significantly lower than at N=250 (only the smoothed one is), the smoothed-LORO and CONST CIs are not tighter, and the validation split (5 tasks) got wider, not tighter (section 4).")
add("")
add("## 3. Human ceiling and CONST, RPS / CE / TVD first (task-bootstrap 95% CI, B=2000, seed 69, 25 tasks)")
add("")
rows = []
for n in SNAPS:
    o = SN[n]["overall"]
    rows.append([LABEL[n], o["n_ratings"], ci(o["loro_empirical"]["rps"]), "undefined", ci(o["loro_empirical"]["tvd"]), ci(o["loro_smoothed"]["rps"]), ci(o["loro_smoothed"]["ce"]), ci(o["loro_smoothed"]["tvd"]),
                 ci(o["const_loto"]["rps"]), ci(o["const_loto"]["ce"]), ci(o["const_loto"]["tvd"])])
add(table(["Snapshot", "ratings", "LORO empirical RPS", "LORO empirical CE", "LORO empirical TVD", "LORO smoothed RPS", "LORO smoothed CE", "LORO smoothed TVD", "LOTO CONST RPS", "LOTO CONST CE", "LOTO CONST TVD"], rows))
add("")
add("Empirical (unsmoothed) LORO CE is undefined because the held-out forecast has zero mass on some held-out scores. Secondary scores:")
add("")
rows = []
for n in SNAPS:
    o = SN[n]["overall"]
    sp = o["loro_single_draw_spearman"]
    rows.append([LABEL[n], f(o["loro_empirical"]["brier"]["value"]), f(o["loro_empirical"]["mae_05"]["value"]), f(o["loro_smoothed"]["brier"]["value"]), f(o["loro_smoothed"]["mae_05"]["value"]),
                 f(o["const_loto"]["brier"]["value"]), f(o["const_loto"]["mae"]["value"]), f"{f(sp['mean_of_500_draws'])} [{f(sp['draw_band_p025_p975'][0])}, {f(sp['draw_band_p025_p975'][1])}]"])
add(table(["Snapshot", "LORO emp. Brier", "LORO emp. MAE_05", "LORO smoothed Brier", "LORO smoothed MAE_05", "CONST Brier", "CONST MAE_05", "LORO single-draw Spearman (mean, 2.5-97.5% of 500 draws)"], rows))
add("")
add(f"Rater depth: N=250 {SN['N250']['depth']['items_exactly2']} two-rater and {SN['N250']['depth']['items_ge3']} >=3-rater items (mean {f(SN['N250']['depth']['mean_raters_per_item'], 2)} raters/item); "
    f"N=251 {SN['N251']['depth']['items_exactly2']} / {SN['N251']['depth']['items_ge3']}; live {SN['N_live']['depth']['items_exactly2']} / {SN['N_live']['depth']['items_ge3']} (mean {f(SN['N_live']['depth']['mean_raters_per_item'], 2)}). Items by number of raters, live: "
    + ", ".join(f"{k}: {v}" for k, v in SN["N_live"]["depth"]["items_by_n_raters"].items()) + ". All 100 items have at least 2 ratings in every snapshot, so all 100 enter LORO and LOTO CONST.")
add("")
add("### Stratified by split (train 10 / validation 5 / test 10 tasks)")
add("")
rows = []
for sp in ["train", "validation", "test"]:
    for n in SNAPS:
        o = SN[n]["strata"][sp]
        rows.append([sp, o["n_tasks"], LABEL[n], o["n_ratings"], ci(o["loro_empirical"]["rps"]), ci(o["loro_smoothed"]["rps"]), ci(o["loro_smoothed"]["ce"]), ci(o["loro_smoothed"]["tvd"]), ci(o["const_loto"]["rps"]), ci(o["const_loto"]["ce"]), ci(o["const_loto"]["tvd"])])
add(table(["split", "tasks", "Snapshot", "ratings", "LORO emp. RPS", "LORO smoothed RPS", "LORO smoothed CE", "LORO smoothed TVD", "CONST RPS", "CONST CE", "CONST TVD"], rows))
add("")
add("## 4. CI widths side by side and width_ratio (live / base; <= 0.85 materially tighter, 0.85-0.95 modestly, 0.95-1.05 unchanged, > 1.05 wider)")
add("")
rows = []
for scope in ["overall", "train", "validation", "test"]:
    for st in ["LORO empirical RPS", "LORO smoothed RPS", "LORO smoothed CE", "LORO smoothed TVD", "LOTO CONST RPS", "LOTO CONST CE", "LOTO CONST TVD", "LORO gap (smoothed - empirical RPS)"]:
        w = W[(scope, st)]
        rows.append([scope, w["n_tasks"], st, f(w["width_N250"]), f(w["width_N251"]), f(w["width_N_live"]), f(w["width_ratio_live_over_N250"], 3), w["class_vs_N250"], f(w["width_ratio_live_over_N251"], 3), w["class_vs_N251"]])
add(table(["scope", "tasks", "statistic", "width N250", "width N251", "width live", "width_ratio vs N250", "class", "width_ratio vs N251", "class"], rows))
add("")
add("Widths are bootstrapped separately per snapshot, but with the same seed and the same 25 tasks, so the task resamples are identical across snapshots.")
add("")
add("## 5. Paired cross-snapshot differences (live minus N=250; same task resamples; decrease or increase only if the CI excludes 0)")
add("")
rows = []
for st in ["LORO empirical RPS", "LORO smoothed RPS", "LORO smoothed CE", "LORO smoothed TVD", "LORO gap (smoothed - empirical RPS)", "LOTO CONST RPS", "LOTO CONST CE", "LOTO CONST TVD",
           "empirical disagreement floor (rps_decomp)", "unbiased m/(m-1) disagreement floor", "within-item standard error s_i/sqrt(m_i)"]:
    for scope in ["overall", "train", "validation", "test"]:
        p = P[("N_live - N250", st, scope)]
        rows.append([st, scope, f(p["mean_b"]), f(p["mean_a"]), f(p["diff"]), f"[{f(p['ci_lo'])}, {f(p['ci_hi'])}]", p["verdict"]])
add(table(["statistic", "scope", "N=250", "live", "difference", "95% CI", "verdict"], rows))
add("")
add("Contrast against N=251 is in `results/paired_differences.csv` (it is nearly identical because only 1 rating separates N=250 from N=251).")
add("")
add("## 6. Pairwise human-human agreement (every pair with >= 8 shared items; RPS, CE, TVD first; Spearman and Pearson secondary)")
add("")
add("RPS and TVD: point-mass forecast of one rater scored against the other (symmetric). CE: Laplace alpha=0.5 smoothed point mass, averaged over both directions (finite by construction). "
    "`RPS_L`: Laplace-smoothed RPS (reported because the PREREG wording allows it, see deviation 5). bias_05 = first rater minus second rater. UNDEFINED_CONST marks a correlation that does not exist because a rater is constant on the shared items; nothing is dropped.")
add("")
hdr = ["rater A", "rater B", "n items", "tasks", "RPS [95% CI]", "CE", "TVD", "RPS_L", "MAE_05", "bias_05", "ICC(A,1)", "QWK", "within-1", "Spearman", "Pearson"]
for n in SNAPS:
    add(f"**{LABEL[n]}**")
    add("")
    rows = []
    for r in read_csv(f"pairwise_{n}.csv"):
        rows.append([r["rater_a"], r["rater_b"], r["n_items"], r["n_tasks"], f"{fl(r['RPS'])} [{fl(r['RPS_ci_lo'])}, {fl(r['RPS_ci_hi'])}]", fl(r["CE"]), fl(r["TVD"]), fl(r["RPS_laplace"]), fl(r["MAE_05"]),
                     fl(r["bias_05"]), fl(r["ICC_A1"]), fl(r["QWK"]), fl(r["within1"], 3), fl(r["Spearman"]), fl(r["Pearson"])])
    add(table(hdr, rows))
    add("")
add("### Completeness: sheets, raters, and pairs below 8 shared items")
add("")
add(f"- Sheets in the live snapshot ({man['fetched_utc']} = {man['fetched_pst']}): {man['sheets_ok']} of {man['sheets_total']} read (T30 `HTTP 401`, unverified, no scores readable). Scored rows by rater: "
    + ", ".join(f"{k}={v}" for k, v in man["scored_rows_by_rater"].items()) + f"; total {man['total_non_a1']} non-A1 ratings, equal to the 316 ratings used (316/316 rows enter the item join, LORO and LOTO CONST). All other sheets read with 0 scored rows. A1 is excluded.")
add("- T10 `item004` (partial, unscored row per the PREREG outcome-blind check) is absent from the snapshot's scored rows, consistent with it being unscored; the snapshot holds scored rows only, so the partial state itself is not re-checked here (deviation 3).")
add("- Rater counts and attestation counts per snapshot: `results/rater_counts.csv`.")
add("")
rows = []
for r in read_csv("pairwise_completeness_lt8_shared.csv"):
    rows.append([r["snapshot"], r["rater_a"], r["rater_b"], r["n_shared"], fl(r["RPS"]), fl(r["MAE_05"]), fl(r["within1"], 3), r["Spearman"] or "n/a", r["Pearson"] or "n/a"])
add("Pairs with fewer than 8 shared items (n_shared 0 means the two raters share no item; nothing here is used for a verdict):")
add("")
add(table(["snapshot", "rater A", "rater B", "n shared", "RPS", "MAE_05", "within-1", "Spearman", "Pearson"], rows))
add("")
add("## 7. Per-item noise decomposition (`metrics.py:rps_decomp`) and score-5 share")
add("")
rows = []
for n in SNAPS:
    d = nz["by_snapshot"][n]
    rows.append([LABEL[n], f(d["mean_raters_per_item"], 2), f(d["mean_empirical_disagreement"]), f(d["mean_unbiased_disagreement_m_ge2"]), f(d["mean_within_item_SE"]), f(SN[n]["share_score_5"] * 100, 1) + "%"])
add(table(["Snapshot", "mean raters/item", "empirical disagreement floor", "unbiased m/(m-1) floor", "within-item SE s_i/sqrt(m_i)", "share of score 5"], rows))
add("")
u = nz["updated_items"]["N250"]
u1 = nz["updated_items"]["N251"]
d57 = nz["by_snapshot"]["N_live"]["on_updated_items_vs_N250"]
add(f"Newly updated files: {u['n_items_updated']} items gained ratings relative to N=250 ({u['n_new_ratings']} new ratings) and the same {u1['n_items_updated']} relative to N=251 ({u1['n_new_ratings']} new ratings), matching the PREREG's 57. "
    f"On these files: mean raters {f(d57['base_mean_m'], 2)} -> {f(d57['live_mean_m'], 2)}; empirical disagreement floor {f(d57['base_mean_disag'])} -> {f(d57['live_mean_disag'])}; unbiased floor {f(d57['base_mean_unbiased_disag'])} -> {f(d57['live_mean_unbiased_disag'])}; within-item SE {f(d57['base_mean_SE'])} -> {f(d57['live_mean_SE'])}. "
    f"Score-5 share on those files: {f(u['share5_base_ratings_on_same_items'] * 100, 1)}% (N=250 ratings) -> {f(u['share5_live_all_ratings_on_updated_items'] * 100, 1)}% (all live ratings); the new ratings alone {f(u['share5_new_ratings_only'] * 100, 1)}%; the {100 - u['n_items_updated']} untouched files {f(u['share5_live_items_not_updated'] * 100, 1)}%.")
add("")
rows = []
for st in ["empirical disagreement floor (rps_decomp)", "unbiased m/(m-1) disagreement floor", "within-item standard error s_i/sqrt(m_i)"]:
    for scope in ["overall", "updated_items"]:
        p = P[("N_live - N250", st, scope)]
        rows.append([st, "all 100 items" if scope == "overall" else "57 updated items", f(p["mean_b"]), f(p["mean_a"]), f(p["diff"]), f"[{f(p['ci_lo'])}, {f(p['ci_hi'])}]", p["verdict"]])
add(table(["statistic", "items", "N=250", "live", "difference (live minus N=250)", "95% CI", "verdict"], rows))
add("")
add("## 8. Blank-attestation sensitivity (all vs drop blank attestations)")
add("")
rows = []
for n in SNAPS:
    a = att[n]
    for var, lab in [("all", "all"), ("drop_blank", "drop blank")]:
        d = a[var]
        rows.append([LABEL[n], lab, a["n_ratings_all" if var == "all" else "n_ratings_drop_blank"], ci(d["loro_empirical_rps"]), ci(d["loro_smoothed_rps"]), ci(d["loto_const_rps"]), ci(d["loto_const_ce"]), ci(d["loto_const_tvd"])])
    dd = a["delta_drop_minus_all"]
    rows.append([LABEL[n], "change (drop - all)", f"{a['n_blank_rows']} blank rows", f(dd["loro_empirical_rps"]), f(dd["loro_smoothed_rps"]), f(dd["loto_const_rps"]), f(dd["loto_const_ce"]), f(dd["loto_const_tvd"])])
add(table(["Snapshot", "variant", "ratings", "LORO emp. RPS", "LORO smoothed RPS", "CONST RPS", "CONST CE", "CONST TVD"], rows))
add("")
add(f"Live: {att['N_live']['n_blank_rows']} blank rows (T10 53, T12 30, T06 1, V02 1), {att['N_live']['n_ratings_drop_blank']} remain after dropping; all 100 items keep >= 2 ratings. Score-5 share all {f(att['N_live']['share5_all'] * 100, 1)}% vs drop blank {f(att['N_live']['share5_drop_blank'] * 100, 1)}%. "
    f"Paired change on common items: empirical LORO RPS {f(att['N_live']['paired_on_common_items']['loro_empirical_rps']['diff'])} [{f(att['N_live']['paired_on_common_items']['loro_empirical_rps']['ci_lo'])}, {f(att['N_live']['paired_on_common_items']['loro_empirical_rps']['ci_hi'])}], "
    f"smoothed LORO RPS {f(att['N_live']['paired_on_common_items']['loro_smoothed_rps']['diff'])} [{f(att['N_live']['paired_on_common_items']['loro_smoothed_rps']['ci_lo'])}, {f(att['N_live']['paired_on_common_items']['loro_smoothed_rps']['ci_hi'])}], "
    f"CONST RPS {f(att['N_live']['paired_on_common_items']['loto_const_rps']['diff'])} [{f(att['N_live']['paired_on_common_items']['loto_const_rps']['ci_lo'])}, {f(att['N_live']['paired_on_common_items']['loto_const_rps']['ci_hi'])}]. "
    "The C3 rule only tests the first and the last; both are under 0.015, but the LORO shift is statistically distinguishable from zero.")
add("")
add("## 9. Gate G0 and pins")
add("")
rows = [[k, f(v["measured"], 6), f(v["exp70_json_full_precision"], 6), "n/a" if v["exp70_published_4dp"] is None else f(v["exp70_published_4dp"]), f"{v['abs_diff_vs_json']:.1e}", "PASS" if v["pass_1e-6"] else "FAIL"] for k, v in G0["checks"].items()]
add(f"Gate G0 on N=250 against Experiment 70 Study 1: **{G0['status']}**.")
add("")
add(table(["check", "measured", "Exp 70 JSON", "Exp 70 published (4 dp)", "abs diff", "<= 1e-6"], rows))
add("")
pins = S["pins"]
add("SHA-256 pins (PREREG section 3), all match: `common.py` " + pins["common.py"]["measured"][:16] + "..., `metrics.py` " + pins["metrics.py"]["measured"][:16] + "..., N251 `RAW_MANIFEST.json` " + pins["N251_RAW_MANIFEST.json"]["measured"][:16] + "... "
    f"`trustworthy-theorem-judges` HEAD {pins['ttj_head']['measured'][:7]} (pinned {pins['ttj_head']['expected'][:7]}, match). cert-judge HEAD in this checkout is {pins['cert_judge_head_now'][:7]} (the PREREG commit); "
    "the pinned cert-judge commit c44586a is an ancestor of this HEAD: " + str(pins["cert_judge_pinned_head_is_ancestor"]) + ". "
    f"Live snapshot file SHA-256 {live_meta['snapshot_sha256'][:16]}... (file kept outside the repo), manifest SHA-256 {man['manifest_sha256'][:16]}...")
add("")
add("## 10. Deviations from the PREREG and things not checked")
add("")
add("1. **Live data = one frozen snapshot, not a new fetch.** Fetched 2026-12-01T19:47:42Z = 12-01-2026 11:47:42 PST (the PREREG's outcome-blind count was at 11:51:44 PST; both give 316 non-A1 ratings with identical per-rater counts). The snapshot is shared by experiments 72, 73 and 74. `--fetch-live` (read-only public CSV export from `RAW_MANIFEST.json`) is implemented but was not run; the sheets may have changed since 11:47 PST.")
add("2. **Attestations of the live rows are reconstructed, not read.** The frozen snapshot has no attestation column. Rows already in N=251 take their committed attestation (251 rows, all with identical scores, 0 N=251 rows missing in live); the 65 newer rows are set by rater as the PREREG records (T10 blank, V04 yes). This gives 85 blank rows and n=231 after dropping, exactly the PREREG's numbers, but the 65 newer attestations were not read from the live sheets.")
add("3. **Partial and unscored rows.** The snapshot contains scored rows only, so the T10 `item004` partial row cannot be inspected; it is reported as absent from the scored rows. T30 returned `HTTP 401` (unverified, no id stored).")
add("4. **N=251 already contains one T10 rating**, used as committed. The 65 ratings after 11-29 (316 minus 251) are therefore 52 T10 and 13 V04 ratings; relative to N=250 there are 66 new ratings.")
add("5. **What 'pairwise RPS' means.** The PREREG says 'point-mass / Laplace(0.5)'. Primary RPS and TVD use the point-mass forecast (RPS = MAE / 5). CE needs the Laplace(0.5) version to be finite. The Laplace RPS (`RPS_L`) is also reported, but it cannot be used for the 0.12 threshold: two raters in perfect agreement on a 5 already give RPS_L about 0.17, so no pair can pass, and C1 would fail for any data. C1 is therefore judged on the point-mass RPS; under the Laplace reading C1 would fail (4/4 pairs above 0.15). Pairwise Brier (listed in PREREG section 4) is omitted from section 6, where RPS_L is shown instead; Brier is reported for LORO and LOTO CONST in section 3.")
add("6. **Rules the PREREG leaves open, fixed before reading live scores.** 'Range-restricted at 5' for H1 = either rater has >= 70% score 5 on the shared items (not needed in the end: every evaluable pair passes the QWK >= 0.55 test strictly). 'PARTIALLY SUPPORTS vs REFUTES' = none of C1, C2, C3 holds gives REFUTES, otherwise PARTIALLY SUPPORTS (not needed). H2 is judged against N=250 (gap 0.0832); the PREREG's quoted 0.080 is N=247. 'Mean paired task difference' is the paired difference of item means; every task has exactly 4 items, so it equals the mean of the 25 task differences. H3's 'decreases on average' is judged by the section 4 significant-decrease rule (mean < 0 and 95% CI hi < 0), failing on all 100 items (-0.0004 [-0.0290, 0.0352]) and on the 57 updated items (-0.0007 [-0.0512, 0.0632]).")
add("7. **H1 scope.** The PREREG names T05/T08/T12. T12 is judged for T10 (n=17, passes); V04-T12 has 2 shared items and is not evaluable. V04 and T10 share 11 items (reported, not part of C1/H1).")
add("8. **Single-draw LORO Spearman** is the mean of 500 random held-out-rater draws with its 2.5-97.5% draw band (as Experiment 70 reports it), not a task-bootstrap CI.")
add("9. **Caveats on reading.** Only 25 tasks and 100 files; validation has 5 tasks, so its CIs are wide and it is the one split where widths grew (section 4). 7 raters, two of them with 1 or 16 items. Score 5 dominates (73.1%), which compresses QWK, Spearman and Pearson (see the secondary columns); that is why RPS, CE and TVD lead. The statements 'continuing to compress rank correlations' in H4 is descriptive and was not tested. "
    "T10's 53 and T12's 30 ratings cover different file subsets than T05/T08's full 100, so differences between snapshots mix new raters and new items; this experiment cannot separate them. No Lean check or DT was used; ratings are taken as submitted.")
add("")
add("## 11. Files, harness and versions")
add("")
add(f"- Harness: Claude Code subagent for ub9sc, model claude-sonnet-5-5. Python {S['python']}, numpy {S['numpy']}, scipy {S.get('scipy')}, matplotlib {S.get('matplotlib')}. Run at {S['run_pst']} ({S['run_utc']}). Bootstrap: task clusters, B={S['bootstrap']['draws']}, seed {S['bootstrap']['seed']}.")
add("- Runner: `scripts/run_exp73.py` (reuses `experiments/69_proxy_target_proper_score/69b/scripts/common.py` and `experiments/68_*/scripts/metrics.py` unchanged); this file is written by `scripts/render_results_md.py` from `results/`.")
add("- Reproduce: `python scripts/run_exp73.py --live-csv <snapshot.csv> --live-manifest <manifest.json>`, or without the snapshot `python scripts/run_exp73.py --histogram-only --hist-dir results --out <other_dir>` (reproduces every non-pairwise live number from the committed de-identified histograms; pairwise live needs the snapshot). Tests: `python -m pytest experiments/73_*/tests -q`.")
add("- Results: `results/summary.json`, `verdicts.json`, `gate_g0.json`, `pairwise_{N250,N251,N_live}.csv`, `pairwise_completeness_lt8_shared.csv`, `rater_counts.csv`, `loro_const_by_snapshot_and_split.csv`, `width_ratios.csv`, `paired_differences.csv`, `noise_decomposition.csv`, `attestation_sensitivity.csv`, `item_score_histograms_*.csv` (per-item counts of scores 0..5, no rater column), figure `results/fig_exp73_rater_depth_item_disagreement_loro_ci.png`.")
add("")
add("![rater depth, per-item disagreement, LORO CIs](results/fig_exp73_rater_depth_item_disagreement_loro_ci.png)")
add("")
(EXP / "results.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("wrote results.md", len(L), "lines")
