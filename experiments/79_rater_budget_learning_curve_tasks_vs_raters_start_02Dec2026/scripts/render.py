"""Render results tables (markdown) straight from the result JSONs, so every number in results.md comes from the JSON."""
import json, sys
from pathlib import Path

f3 = lambda x: f"{x:.3f}"; f4 = lambda x: f"{x:.4f}"
ci = lambda d, f=f4: f"{f(d['mean'])} [{f(d['lo'])}, {f(d['hi'])}]"
cc = lambda d: f"{d['point']:.3f} [{d['lo']:.3f}, {d['hi']:.3f}]"


def rep_row(name, r, lab=""):
    s = cc(r["spearman"]) if "spearman" in r else "n/a"; p = cc(r["pearson"]) if "pearson" in r else "n/a"
    sc = r.get("scalar"); sx = f"{sc['judge_mean_05']:.2f} / {sc['human_mean_05']:.2f} / {sc['bias_05']:+.2f} / {sc['mae_05']:.2f} / {sc['icc_a1']:.2f}" if sc else "n/a"
    return f"| {name} | {f4(r['rps'])} | {f4(r['const_rps'])} | {f3(r['norm_rps'])} | {ci(r['drps'])} | {ci(r['dce'], f3)} | {ci(r['dtvd'], f3)} | {s} | {p} | {sx} |"


HDR = "| arm | RPS | CONST RPS | norm RPS | dRPS [95% CI] | dCE nats [95% CI] | dTVD [95% CI] | Spearman [CI] | Pearson [CI] | judge mean / human mean / bias / MAE / ICC(A,1), 0-5 scale |\n|---|---|---|---|---|---|---|---|---|---|"


def arms_legend(arms):
    out = ["| arm | model | harness | group |", "|---|---|---|---|"]
    for a, v in arms.items():
        out.append(f"| {a} | {v['label']} | {v['harness']} | {v['group']} |")
    return "\n".join(out)


def r75(j):
    A = j["arms"]; o = []
    o.append("### Arms (model and harness)\n" + arms_legend(A))
    for key, title in (("T1_native_loto", "T1 native_main (100 files, 25 tasks, 316 ratings), vs CONST_LOTO"),
                       ("T1_native_sealed_test", "T1 native_main sealed 69C test split (10 tasks), vs CONST fit on train"),
                       ("T5_old_vs_const_loto_old", "T5 FRESH old set (75 files, 25 disjoint tasks, 195 expert ratings), vs CONST_LOTO_old"),
                       ("T5_old_vs_const_transfer", "T5 old set vs CONST transferred from native_main"),
                       ("T5_old_ce_map_transfer_vs_const_loto_old", "T5 old set, ce_map fitted on native_main then frozen, vs CONST_LOTO_old"),
                       ("T6_native_vs_oracle_task_marginal", "T6 native_main vs ORACLE task marginal (leave-one-file-out within task; 'baseline' column = oracle)"),
                       ("T6_old_vs_oracle_task_marginal", "T6 old vs ORACLE task marginal")):
        o.append(f"### {title}\n{HDR}")
        for a, v in A.items():
            o.append(rep_row(a, v[key]))
    o.append("### T2-T4 permutation controls (P=2000; p = (1+#perm<=real)/(1+P); statistic task-mean RPS, CE, TVD)\n| arm | set | control | real RPS | perm mean RPS | p RPS | p CE | p TVD |\n|---|---|---|---|---|---|---|---|")
    for a, v in A.items():
        for s in ("native", "old"):
            for k, c in v[f"T2_T4_{s}"].items():
                o.append(f"| {a} | {s} | {k} | {f4(c['rps']['real'])} | {f4(c['rps']['perm_mean'])} | {c['rps']['p']:.4f} | {c['ce']['p']:.4f} | {c['tvd']['p']:.4f} |")
    if "reference_api_gpt_4_1_ce_map_native" in j:
        R = j["reference_api_gpt_4_1_ce_map_native"]
        o.append(f"### Reference: {R['label']} ({R['harness']})\n{HDR}\n" + rep_row("ref_api_gpt_4_1_ce_map", R["T1_native_loto"]))
        o.append("| control | p RPS | p CE | p TVD |\n|---|---|---|---|")
        for k, c in R["T2_T4_native"].items():
            o.append(f"| {k} | {c['rps']['p']:.4f} | {c['ce']['p']:.4f} | {c['tvd']['p']:.4f} |")
    o.append("### Baselines\n" + "\n".join(f"- oracle task marginal on {k}: RPS {f4(v['rps'])} (CONST_LOTO {f4(v['const_rps'])})" for k, v in j["oracle_task_marginal"].items())
             + f"\n- CONST transferred native->old: RPS {f4(j['const_transfer_on_old']['rps'])}")
    o.append("### Coverage\n" + "\n".join(f"- {a}: native {c['native_main']}/100, old {c['old_fresh']}/75, invalid rows {c['n_bad_rows']}, complete={c['complete']}" for a, c in j["coverage"].items()))
    o.append(f"### Decision (preregistered, primary {j['primary']})\n```\n{json.dumps(j.get('decision'), indent=1)}\n```")
    return "\n\n".join(o)


def r76(j, b2):
    A = j["part_A_e58_gate"]; o = []
    fp = A["full_panel"]
    o.append(f"### Part A: E58 13-judge gate (C_ms_gold vs held-out criterion Spearman; gate rho>=0.45 and perm p<0.05)\n"
             f"Reproduction: committed {A['reproduction']['committed_spearman']:.4f}, ours {A['reproduction']['ours']:.4f}, units {A['reproduction']['n_ours']}, match={A['reproduction']['match_1e-3']}.\n\n"
             f"Full panel: rho {fp['spearman']:.3f}, p {fp['permutation_p']:.4f}, unit CI [{fp['unit_ci'][0]:.3f}, {fp['unit_ci'][1]:.3f}], model-cluster CI [{fp['model_ci'][0]:.3f}, {fp['model_ci'][1]:.3f}], PASS={fp['PASS']}.\n\n"
             "| dropped judge | units | rho | perm p | unit CI | model CI | PASS |\n|---|---|---|---|---|---|---|")
    for m, r in sorted(A["leave_one_model_out"].items(), key=lambda x: x[1]["spearman"]):
        o.append(f"| {m} | {r['n_units']} | {r['spearman']:.3f} | {r['permutation_p']:.4f} | [{r['unit_ci'][0]:.3f}, {r['unit_ci'][1]:.3f}] | [{r['model_ci'][0]:.3f}, {r['model_ci'][1]:.3f}] | {r['PASS']} |")
    l2 = A["leave_two_out"]
    o.append(f"\nSingle drops failing: {A['n_single_drops_failing']} of 13. F76-1 fired: {A['F76_1_fired']}. Leave-two-out (full permutation test and CIs per pair): {l2['n_pass']}/{l2['n_pairs']} pairs pass the full gate, {A.get('n_pairs_pass_rho_only', 'n/a')} have rho >= 0.45 (rho range {l2['min_spearman']:.3f} to {l2['max_spearman']:.3f}). Any unit-CI lower bound >= 0.45: full {A['full_unit_ci_lo_ge_0.45']}, single drops {A['any_single_drop_unit_ci_lo_ge_0.45']}, pair drops {A.get('any_pair_drop_unit_ci_lo_ge_0.45', 'n/a')}.")
    o.append("#### Leave-two-out pairs failing the gate\n| dropped pair | units | rho | perm p | unit CI | model CI |\n|---|---|---|---|---|---|")
    for k, r in sorted(l2["pairs"].items(), key=lambda x: x[1]["spearman"]):
        if not r["PASS"]:
            uc = r.get("unit_ci") or [float("nan")] * 2; mc = r.get("model_ci") or [float("nan")] * 2; pp = r["permutation_p"]
            o.append(f"| {k} | {r['n_units']} | {r['spearman']:.3f} | {('%.4f' % pp) if pp is not None else 'n/a'} | [{uc[0]:.3f}, {uc[1]:.3f}] | [{mc[0]:.3f}, {mc[1]:.3f}] |")
    o.append("### Part B1: same gate statistic against E60 proper-score targets (Exp 70 study3 units)\n| units / index / target | full rho | full p | full PASS | drops failing | min LOO rho | max LOO rho |\n|---|---|---|---|---|---|---|")
    for k, r in j["part_B1_e60_proper_targets"].items():
        f = r["full"]
        o.append(f"| {k} | {f['spearman']:.3f} | {f['permutation_p']:.4f} | {f['PASS']} | {r['n_single_drops_failing']} of {f['n_models']} | {r['min_loo_spearman']:.3f} | {r['max_loo_spearman']:.3f} |")
    if b2:
        F = b2["full"]
        o.append(f"### Part B2: VeriBench proper-score selection and ensembles under leave-one-judge-out ({b2['n_judges']} judge arms, {b2['n_models']} underlying models, native_main sealed test, 10 tasks)\n"
                 f"Full panel: selected `{F['selected']}`, test dRPS {ci(F['selected_test']['drps'])}, dCE {ci(F['selected_test']['dce'], f3)}, dTVD {ci(F['selected_test']['dtvd'], f3)}; "
                 f"logit-average ce_map ensemble dRPS {ci(F['ensemble_ce_map_logit_avg_test']['drps'])}; logit-average raw ensemble dRPS {ci(F['ensemble_raw_logit_avg_test']['drps'])}.")
        for key, title in (("leave_one_judge_out", "drop one judge ARM (preregistered)"), ("leave_one_model_out", "drop one underlying MODEL, all its arms (QA addition)")):
            o.append(f"#### {title}\n| dropped | selected | sel dRPS [CI] | sel dCE [CI] | sel dTVD [CI] | ce_map ensemble dRPS [CI] | raw ensemble dRPS [CI] |\n|---|---|---|---|---|---|---|")
            for d, r in b2[key].items():
                st = r["selected_test"]
                o.append(f"| {d} | {r['selected']} | {ci(st['drps'])} | {ci(st['dce'], f3)} | {ci(st['dtvd'], f3)} | {ci(r['ensemble_ce_map_logit_avg_test']['drps'])} | {ci(r['ensemble_raw_logit_avg_test']['drps'])} |")
        o.append(f"\nVerdict flips by arm: {json.dumps(b2['flips_by_arm'])}; by model: {json.dumps(b2['flips_by_model'])}. F76-2 fired (preregistered arm drops): {b2['F76_2_fired']}; any variant incl. model drops: {b2['F76_2_fired_any_variant_incl_model_drops']}.")
    return "\n\n".join(o)


def r77(j):
    o = ["### Coverage (gate: 175/175 = 100 native + 75 old, valid probability vectors)\n| arm | model | harness | group | native | old | invalid rows | max abs(sum-1) | complete |\n|---|---|---|---|---|---|---|---|---|"]
    for a, c in j["coverage"].items():
        o.append(f"| {a} | {c['label']} | {c['harness']} | {c['group']} | {c['native_main']} | {c['old_fresh']} | {c['n_rows_invalid_probs']} | {c['max_abs_sum_minus_1']} | {c['complete']} |")
    for key, title in (("native_loto", "native_main, vs CONST_LOTO (25 tasks)"), ("native_sealed_test", "native_main sealed 69C test (10 tasks)"), ("old_loto", "FRESH old set, vs CONST_LOTO_old (25 tasks)")):
        o.append(f"### {title}\n{HDR}")
        for a, v in sorted(j["arms"].items(), key=lambda x: x[1][key]["rps"]):
            o.append(rep_row(f"{a} ({v['group']})", v[key]))
    o.append(f"### Paired comparisons (A minus B, task bootstrap; best per group selected on native LOTO RPS: {json.dumps(j['best_by_group_selected_on_native_loto_rps'])})\n| pair | set | dRPS [CI] | dCE [CI] | dTVD [CI] |\n|---|---|---|---|---|")
    for p, v in j["paired"].items():
        for s, d in v.items():
            o.append(f"| {p} | {s} | {ci(d['drps'])} | {ci(d['dce'], f3)} | {ci(d['dtvd'], f3)} |")
    if "test_retest_codex_astra" in j:
        t = j["test_retest_codex_astra"]
        o.append(f"### Test-retest, gpt-6-astra via Codex CLI (11-26 run vs 12-02 rerun, same prompt, 175 items)\nmean TVD between the two runs' forecasts {t['mean_tvd_between_runs']:.3f}; paired dRPS/dCE/dTVD in the table above (`h4_codex_astra_minus_h4_codex_astra_rerun_1202`); expected-score Pearson {t['expected_score_pearson']:.3f}, Spearman {t['expected_score_spearman']:.3f} (secondary).")
    return "\n\n".join(o)


def r78(j):
    o = [f"### Validation ranking (top 15 of {j['n_candidates']}; CONST val RPS {f4(j['const_val_rps'])})\n| rank | proxy | kind | val RPS | val norm RPS | val CE | val Spearman |\n|---|---|---|---|---|---|---|"]
    for i, x in enumerate(j["ranking_by_val_norm_rps"][:15]):
        o.append(f"| {i+1} | {x['proxy']} | {x['kind']} | {f4(x['val_rps'])} | {f3(x['val_norm_rps'])} | {f3(x['val_ce'])} | {x['val_spearman']:.3f} |")
    o.append(f"### Single sealed test evaluation (10 tasks); decision uses top-1 `{j['selected']}` only\n{HDR}")
    for k, r in j["test"].items():
        o.append(rep_row(k + (" (SELECTED)" if k == j["selected"] else "") + (" (Spearman-selected, contrast)" if k == j["selected_by_val_spearman"] else ""), r))
    fr = j["fresh_old_check_of_selected"]
    if fr:
        o.append(f"### Fresh old-set check of `{j['selected']}` (vs CONST_LOTO_old)\n{HDR}\n" + rep_row(j["selected"], fr))
    o.append(f"### Decision\n```\n{json.dumps(j['decision'], indent=1)}\n```")
    return "\n\n".join(o)


def r79(j):
    o = [f"Picks: {json.dumps(j['picks'])}. Draws per cell {j['draws']}, inner bootstrap {j['bootstrap']}. Cells report medians over draws."]
    for tag, g in j["native"].items():
        o.append(f"### native_main, {tag}\n| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |\n|---|---|---|---|---|---|---|---|")
        for c, v in g.items():
            o.append(f"| {c} | {v['n_ratings']:.0f} | {f4(v['rps'])} | {f4(v['drps'])} | {f4(v['wrps'])} | {f3(v['wce'])} | {f3(v['wtvd'])} | {v['frac_hi_rps_lt_0']:.2f} |")
    for tag, g in j["old"].items():
        o.append(f"### old (fresh), {tag}\n| cell | ratings | judge RPS | dRPS | CI width RPS | width CE | width TVD | frac draws hi<0 |\n|---|---|---|---|---|---|---|---|")
        for c, v in g.items():
            o.append(f"| {c} | {v['n_ratings']:.0f} | {f4(v['rps'])} | {f4(v['drps'])} | {f4(v['wrps'])} | {f3(v['wce'])} | {f3(v['wtvd'])} | {v['frac_hi_rps_lt_0']:.2f} |")
    o.append("### Summary: slope and rater ratio\n| judge | slope log width vs log K (r=all; PREREG K 5,10,15,20,25) | width ratio K25 all/r1 |\n|---|---|---|")
    for tag, s_ in j["summary"].items():
        o.append(f"| {tag} | {s_['slope_logwidth_logK_rall']:.3f} | {s_['ratio_width_K25_rall_over_r1']:.3f} |")
    o.append("### Summary: budget-matched allocations (25 tasks x r ratings per file vs fewer tasks with all ratings; closest rating count)\n| judge | comparison | more-tasks ratings | width RPS / CE / TVD | more-raters ratings | width RPS / CE / TVD | more tasks narrower (RPS) |\n|---|---|---|---|---|---|---|")
    for tag, s_ in j["summary"].items():
        for c, v in s_["budget_matched"].items():
            a, b = v["more_tasks"], v["more_raters"]
            o.append(f"| {tag} | {c} | {a['n_ratings']:.0f} | {a['wrps']:.4f} / {a['wce']:.3f} / {a['wtvd']:.3f} | {b['n_ratings']:.0f} | {b['wrps']:.4f} / {b['wce']:.3f} / {b['wtvd']:.3f} | {v['more_tasks_narrower_rps']} |")
    return "\n\n".join(o)


if __name__ == "__main__":
    which, out = sys.argv[1], Path(sys.argv[-1])
    J = [json.load(open(p)) for p in sys.argv[2:-1]]
    txt = {"75": lambda: r75(J[0]), "76": lambda: r76(J[0], J[1] if len(J) > 1 else None), "77": lambda: r77(J[0]), "78": lambda: r78(J[0]), "79": lambda: r79(J[0])}[which]()
    while "|\n\n|" in txt:
        txt = txt.replace("|\n\n|", "|\n|")
    out.write_text(txt + "\n"); print("wrote", out, len(txt))
