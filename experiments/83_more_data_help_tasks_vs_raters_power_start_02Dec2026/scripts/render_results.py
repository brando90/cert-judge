#!/usr/bin/env python3
"""Render clean Markdown tables from Experiment 83 JSON outputs (12-02-2026)."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = EXP / "results"


def fmt_ci(b: dict, nd: int = 4, signed: bool = True) -> str:
    s = "+" if signed else ""
    return f"{b['point']:{s}.{nd}f} [{b['lo']:{s}.{nd}f}, {b['hi']:{s}.{nd}f}]"


def fmt_corr(b: dict) -> str:
    return f"{b['point']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['finite_draws']}/{b['draws']})"


def main() -> None:
    g0 = json.loads((OUT / "g0.json").read_text())
    sa = json.loads((OUT / "a_paired_251_vs_316.json").read_text())
    sb = json.loads((OUT / "b_k_curve.json").read_text())
    sc = json.loads((OUT / "c_rater_curve.json").read_text())
    sd = json.loads((OUT / "d_variance_components_mde.json").read_text())
    se = json.loads((OUT / "e_rater_minutes.json").read_text())
    sv = json.loads((OUT / "verdict_summary.json").read_text())

    lines: list[str] = []
    lines.append("# Rendered Tables from Experiment 83 JSONs (12-02-2026)\n")
    lines.append(f"- **H1 Verdict:** `{sv['H1_verdict']}` (G0={sv['G0_pass']}, C1={sv['C1_both_pass']}, C2={sv['C2_both_pass']}, C3={sv['C3_both_pass']}, F1={sv['F1_fires']})")
    lines.append(f"- **Plain answer on 65-rating increment:** `{sv['does_65_rating_increment_help']}`\n")

    # Table 0: Decision Rule Summary
    lines.append("## Decision Rule Summary (LOTO25, N=316)\n")
    lines.append("| Arm | C1: Between-task dRPS share (>=70%) | C2: K-curve exponent b [95% CI] (hi < -0.20) | C3: Rater Ratio(3->all) (>0.90) | F1 fires? |")
    lines.append("|---|---|---|---|---|")
    for arm, r in sv["per_arm"].items():
        lines.append(
            f"| `{arm}` | {100*r['share_between_exp74']:.1f}% ({'PASS' if r['C1_pass_ge_0p70'] else 'FAIL'}) "
            f"| {r['b_point']:+.4f} [{r['b_lo']:+.4f}, {r['b_hi']:+.4f}] ({'PASS' if r['C2_pass_b_hi_lt_minus_0p2'] else 'FAIL'}) "
            f"| {r['ratio_3_to_all_rps']:.4f} ({'PASS' if r['C3_pass_gt_0p90'] else 'FAIL'}) "
            f"| {'YES' if r['F1_fires_arm'] else 'no'} |"
        )
    lines.append("")

    # Table 1: Headline comparison (CONST, lev_cemap, ref_gpt41_cemap, best_frontier, plus key frontier/69B arms)
    key_arms = [
        ("edit_similarity_levenshtein:ce_map", "lev_cemap (judge-free baseline)"),
        ("length_ratio_capped:ce_map", "length_ratio_capped:ce_map (judge-free)"),
        ("api_gpt_4_1:ce_map", "ref_gpt41_cemap (GPT-4.1 ce_map)"),
        ("api_gpt_4_1_cot:ce_map", "api_gpt_4_1_cot:ce_map"),
        ("api_gpt_5_4:ce_map", "api_gpt_5_4:ce_map"),
        ("snap_qwen3_8b:ce_map", "snap_qwen3_8b:ce_map"),
        ("h4_agy_argon:raw", "best_frontier (h4_agy_argon raw)"),
        ("h4_codex_astra:raw", "h4_codex_astra:raw"),
        ("H3_astra_native_probs:raw", "H3_astra_native_probs:raw"),
        ("h4_agy_opus:raw", "h4_agy_opus:raw"),
    ]

    for frame, title in (("loto", "25-Task LOTO (`LOTO25`)"), ("test", "10-Task Sealed Test (`TEST10`)")):
        fr = sa["frames"][frame]
        by_arm = {r["arm"]: r for r in fr["rows"]}
        c = fr["const"]
        lines.append(f"## Paired N=251 vs N=316 Proper Scores — {title}\n")
        lines.append("| Method | RPS N=316 | CE N=316 | TVD N=316 | dRPS N=251 [95% CI] | dRPS N=316 [95% CI] | Paired Delta dRPS (316-251) [95% CI] | Width ratio | Verdict 251->316 | dCE N=316 [95% CI] | dTVD N=316 [95% CI] | Spearman N=316 (sec.) | Pearson N=316 (sec.) |")
        lines.append("|---|---:|---:|---:|---|---|---|---:|---|---|---|---|---|")
        lines.append(
            f"| `CONST` (training marginal) | {fmt_ci(c['rps']['N316'], 4, False)} | {fmt_ci(c['ce']['N316'], 3, False)} | {fmt_ci(c['tvd']['N316'], 3, False)} "
            f"| reference | reference | {fmt_ci(c['rps']['delta'], 4)} (abs) | {c['rps']['width_ratio']:.3f} | - | reference | reference | n/a | n/a |"
        )
        for arm_id, label in key_arms:
            r = by_arm[arm_id]
            lines.append(
                f"| `{label}` | {r['abs_loss']['rps']['N316']['point']:.4f} | {r['abs_loss']['ce']['N316']['point']:.3f} | {r['abs_loss']['tvd']['N316']['point']:.3f} "
                f"| {fmt_ci(r['rps']['N251'], 4)} | {fmt_ci(r['rps']['N316'], 4)} | {fmt_ci(r['rps']['delta'], 4)} "
                f"| {r['rps']['width_ratio']:.3f} | {r['rps']['verdict_N251']}->{r['rps']['verdict_N316']} "
                f"| {fmt_ci(r['ce']['N316'], 3)} | {fmt_ci(r['tvd']['N316'], 3)} "
                f"| {fmt_corr(r['spearman']['N316'])} | {fmt_corr(r['pearson']['N316'])} |"
            )
        lines.append("")

        # Flips & Kendall summary
        lines.append(f"### Verdict Flips and Kendall Ranking Stability — {title}\n")
        for met in ("rps", "ce", "tvd"):
            kd = fr["kendall"][met]
            kd_ce = fr["kendall_subsets_diagnostic"]["ce_map_17"][met]
            kd_raw = fr["kendall_subsets_diagnostic"]["raw_17"][met]
            fl = fr["flips"][met]
            fl_str = ", ".join(f"`{x['arm']}` ({x['from']}->{x['to']})" for x in fl) if fl else "none (0/51)"
            lines.append(
                f"- **{met.upper()}**: flips = {len(fl)}/51 ({fl_str}); "
                f"all-51 Kendall tau(251, 316) = `{kd['tau_251_vs_316']:.4f}` vs task-bootstrap ref median `{kd['boot_ref_tau_316_vs_316boot']['median']:.4f}` "
                f"[`{kd['boot_ref_tau_316_vs_316boot']['lo']:.4f}`, `{kd['boot_ref_tau_316_vs_316boot']['hi']:.4f}`] "
                f"(ce_map-17 tau = `{kd_ce['tau_251_vs_316']:.4f}` vs ref [`{kd_ce['boot_ref_tau_316_vs_316boot']['lo']:.4f}`, `{kd_ce['boot_ref_tau_316_vs_316boot']['hi']:.4f}`]; "
                f"raw-17 tau = `{kd_raw['tau_251_vs_316']:.4f}` vs ref [`{kd_raw['boot_ref_tau_316_vs_316boot']['lo']:.4f}`, `{kd_raw['boot_ref_tau_316_vs_316boot']['hi']:.4f}`])."
            )
        lines.append("")

    # Table B: Task learning curve
    lines.append("## Task Learning Curve (`LOTO25`, N=316, 2,000 Subsets per K)\n")
    lines.append("| Arm | Metric | K=5 width | K=10 width | K=15 width | K=20 width | K=25 width | Exponent b | Outer-boot 95% CI on b | b_median | b_hi < -0.20? |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---|---:|:---:|")
    for arm, by_m in sb.items():
        for met, d in by_m.items():
            c = d["curve"]
            lines.append(
                f"| `{arm}` | {met.upper()} | {c['5']['mean_width']:.5f} | {c['10']['mean_width']:.5f} | {c['15']['mean_width']:.5f} "
                f"| {c['20']['mean_width']:.5f} | {c['25']['mean_width']:.5f} | {d['b']:+.4f} "
                f"| [{d['b_lo']:+.4f}, {d['b_hi']:+.4f}] | {d['b_median']:+.4f} | {'yes' if d['ci_entirely_below_minus_0p2'] else 'NO'} |"
            )
    lines.append("")

    # Table C: Rater learning curve
    lines.append("## Rater Learning Curve Inside Tasks (`LOTO25`, N=316, 200 Subsamples)\n")
    lines.append("| Arm | Metric | r=1 width (100 rat.) | r=2 width (200 rat.) | r=3 width (276 rat.) | all width (316 rat.) | Ratio(1->all) | Ratio(2->all) | Ratio(3->all) |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for arm, rc in sc.items():
        for met in ("rps", "ce", "tvd"):
            lines.append(
                f"| `{arm}` | {met.upper()} | {rc['r1'][met]['mean_width']:.5f} | {rc['r2'][met]['mean_width']:.5f} "
                f"| {rc['r3'][met]['mean_width']:.5f} | {rc['all'][met]['width']:.5f} "
                f"| {rc['ratio_all_over_r']['r1'][met]:.4f} | {rc['ratio_all_over_r']['r2'][met]:.4f} | {rc['ratio_all_over_r']['r3'][met]:.4f} |"
            )
    lines.append("")

    # Table D1: Variance components
    lines.append("## Variance Components of Per-Rating dRPS (`N=316`)\n")
    lines.append("| Frame | Arm | mean dRPS | sigma2_T [95% CI] | sigma2_F [95% CI] | sigma2_R [95% CI] | 3-level Task / File / Rater share | Exp-74 Between-Task Share [95% CI] |")
    lines.append("|---|---|---:|---|---|---|---|---|")
    for frame in ("loto", "test"):
        for arm, vc in sd["N316"][frame].items():
            bt = vc["boot"]
            sh = vc["three_level_shares_of_task_mean_var"]
            lines.append(
                f"| {frame.upper()} | `{arm}` | {vc['mean_d']:+.5f} "
                f"| {vc['sigma2_T']:.3e} [{bt['sigma2_T']['lo']:.2e}, {bt['sigma2_T']['hi']:.2e}] "
                f"| {vc['sigma2_F']:.3e} [{bt['sigma2_F']['lo']:.2e}, {bt['sigma2_F']['hi']:.2e}] "
                f"| {vc['sigma2_R']:.3e} [{bt['sigma2_R']['lo']:.2e}, {bt['sigma2_R']['hi']:.2e}] "
                f"| {100*sh['task']:.1f}% / {100*sh['file']:.1f}% / {100*sh['rater']:.1f}% "
                f"| {100*vc['share_between_exp74']:.1f}% [{100*bt['share_between_exp74']['lo']:.1f}%, {100*bt['share_between_exp74']['hi']:.1f}%] |"
            )
    lines.append("")

    # Table D2: MDE and Tasks Needed
    lines.append("## Minimum Detectable |dRPS| (80% Power) and Tasks Needed (`N=316`, `f=4` files/task)\n")
    lines.append("| Frame | Arm | r | MDE80 K=25 | MDE80 K=40 | MDE80 K=60 | MDE80 K=100 | K80 at |dRPS|=0.0029 | K50 at |dRPS|=0.0029 | K80 at observed dRPS | K50 at observed dRPS |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for frame in ("loto", "test"):
        for arm in ("ref_gpt41_cemap", "best_frontier", "lev_cemap", "h4_codex_astra_raw", "H3_astra_raw"):
            vc = sd["N316"][frame][arm]
            by_kr = {(row["f"], row["r"], row["K"]): row["mde80"] for row in vc["mde_table"]}
            for r in (3, 5):
                nd = vc["tasks_needed"][f"f4_r{r}"]
                k80_obs = str(nd["K80_at_observed"]) if nd["K80_at_observed"] is not None else "never (d>=0)"
                k50_obs = str(nd["K50_at_observed"]) if nd["K50_at_observed"] is not None else "never (d>=0)"
                lines.append(
                    f"| {frame.upper()} | `{arm}` | {r} "
                    f"| {by_kr[(4, r, 25)]:.5f} | {by_kr[(4, r, 40)]:.5f} | {by_kr[(4, r, 60)]:.5f} | {by_kr[(4, r, 100)]:.5f} "
                    f"| {nd['K80_at_0.0029']} | {nd['K50_at_0.0029']} | {k80_obs} | {k50_obs} |"
                )
    lines.append("")

    # Table E: Rater minutes and hour budgets
    lines.append("## Rater Time and Next-Wave Hour Budgets (`f=4` files/task)\n")
    lines.append(f"- Parsed non-blank `minutes_spent` rows: `{se['n_with_minutes']}` of `{se['total_scored_non_a1_rows_checked']}` non-A1 scored main rows (`kinds={se['kinds']}`).")
    lines.append(f"- Minutes per rating: median `{se['median_minutes']}`, IQR `[p25={se['p25_minutes']}, p75={se['p75_minutes']}]`, mean `{se['mean_minutes']:.2f}`, range `[{se['min_minutes']}, {se['max_minutes']}]`.\n")
    lines.append("| K tasks | f files/task | r ratings/file | Total ratings | Hours at median min/rating | Hours at mean min/rating |")
    lines.append("|---:|---:|---:|---:|---:|---:|")
    for b in se["hour_budgets"]:
        lines.append(f"| {b['K_tasks']} | {b['f_files_per_task']} | {b['r_ratings_per_file']} | {b['total_ratings']} | {b['rater_hours_at_median']:.1f} h | {b['rater_hours_at_mean']:.1f} h |")
    lines.append("")

    (OUT / "rendered_tables.md").write_text("\n".join(lines).rstrip() + "\n")
    print("Wrote", OUT / "rendered_tables.md")


if __name__ == "__main__":
    main()
