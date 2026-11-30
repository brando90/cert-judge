#!/usr/bin/env python3
"""Render RESULTS.md from the 71A/71B JSON receipts."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def fmt_ci(block: dict) -> str:
    return f"{block['diff']:+.4f} [{block['lo']:+.4f}, {block['hi']:+.4f}]"


def beats(flag: bool) -> str:
    return "Yes" if flag else "No"


def maybe(x, digits=4):
    if x is None or (isinstance(x, float) and (x != x)):
        return "n/a"
    return f"{x:.{digits}f}"


def method_table(methods: list[dict]) -> str:
    lines = [
        "| Method | Test RPS (↓) | vs CONST RPS [95% CI] | Beats CONST? | vs `api_gpt_4_1` `ce_map` RPS [95% CI] | Beats ref? | Test CE | Test TVD | Spearman | Pearson |",
        "|---|---:|---|:---:|---|:---:|---:|---:|---:|---:|",
    ]
    for m in methods:
        extra = m.get("selected") or (f"w={m['weights']}" if "weights" in m else "")
        name = m["method"]
        if extra and m["method"] not in {"const", "ref_gpt41_cemap"} and "ens_" not in m["method"]:
            name = f"{name} ({extra})"
        lines.append(
            f"| `{name}` | {m['test_rps']:.4f} | {fmt_ci(m['vs_const_rps'])} | {beats(m['beats_const_rps'])} | "
            f"{fmt_ci(m['vs_ref_gpt41_cemap_rps'])} | {beats(m['beats_ref_gpt41_cemap_rps'])} | "
            f"{m['test_ce']:.4f} | {m['test_tvd']:.4f} | {maybe(m.get('spearman_test'))} | {maybe(m.get('pearson_test'))} |"
        )
    return "\n".join(lines)


def context_table(rows: list[dict]) -> str:
    lines = [
        "| Judge / form | Test RPS (↓) | vs CONST RPS [95% CI] | Test CE | Test TVD | Spearman | Pearson |",
        "|---|---:|---|---:|---:|---:|---:|",
    ]
    for m in rows:
        lines.append(
            f"| `{m['method'].removeprefix('single_')}` | {m['test_rps']:.4f} | {fmt_ci(m['vs_const_rps'])} | "
            f"{m['test_ce']:.4f} | {m['test_tvd']:.4f} | {maybe(m.get('spearman_test'))} | {maybe(m.get('pearson_test'))} |"
        )
    return "\n".join(lines)


def loto_table(judges: list[dict]) -> str:
    lines = [
        "| Judge | Status | RPS (↓) | CONST RPS | vs CONST RPS [95% CI] | Beats CONST? | vs CONST CE [95% CI] | vs CONST TVD [95% CI] | Spearman | Pearson |",
        "|---|---|---:|---:|---|:---:|---|---|---:|---:|",
    ]
    for j in judges:
        if j.get("status") == "NOT_COMPUTABLE":
            lines.append(f"| `{j['judge']}` | NOT_COMPUTABLE |  |  |  |  |  |  |  |  |")
            continue
        vr = j["vs_const_rps"]
        lines.append(
            f"| `{j['judge']}` | {j['status']} | {j['rps']:.4f} | {j['const_rps']:.4f} | "
            f"{fmt_ci(vr)} | {beats(j['beats_const_rps'])} | {fmt_ci(j['vs_const_ce'])} | "
            f"{fmt_ci(j['vs_const_tvd'])} | {maybe(j.get('spearman'))} | {maybe(j.get('pearson'))} |"
        )
    return "\n".join(lines)


def sealed_table(arms: dict) -> str:
    lines = [
        "| Judge | Formulation ③ (`rps_3`) | Formulation ④ (`rps_4`) | `rps3 − rps4` [95% CI] | `rps3 − pearson3` [95% CI] | `rps4 − pearson4` [95% CI] |",
        "|---|---|---|---|---|---|",
    ]
    for judge, block in arms.items():
        if block.get("status") == "NOT_COMPUTABLE":
            lines.append(f"| `{judge}` | NOT_COMPUTABLE |  |  |  |  |")
            continue
        a = block["rps3_minus_rps4"]
        b = block["rps3_minus_pearson3"]
        c = block["rps4_minus_pearson4"]
        lines.append(
            f"| `{judge}` | `{a['selected_a']}` ({a['test_rps_a']:.4f}) | `{a['selected_b']}` ({a['test_rps_b']:.4f}) | "
            f"{fmt_ci(a)} | {fmt_ci(b)} | {fmt_ci(c)} |"
        )
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval-71a", required=True)
    ap.add_argument("--eval-71b-loto", default="")
    ap.add_argument("--eval-71b-sealed", default="")
    ap.add_argument("--eval-combined", default="")
    ap.add_argument("--spend", default="")
    ap.add_argument("--commit", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    ev71a = json.loads(Path(args.eval_71a).read_text())
    parts = [
        "# RESULTS: experiment 71, reasoning-first native 6-class scores and proper-score ensembles",
        "",
        "Primary metric is **RPS** (lower better). **CE** and **TVD** are secondary. Spearman and Pearson are diagnostic only. All 95% CIs are task-level bootstraps with B=2,000 and seed 69, matching `eval_69b.py` / `eval_69c.py`. A method beats a baseline only when the mean paired RPS difference is negative and the interval has `hi < 0`.",
        "",
        "PREREG was written before any Experiment 71 evaluation or model call. See `PREREG.md`.",
    ]
    if args.commit:
        parts += ["", f"**cert-judge `origin/main` commit:** `{args.commit}`"]
    parts += [
        "",
        "## Experiment 71A ($0, offline, five measured 69B judges)",
        "",
        f"Complete judges: {', '.join(f'`{j}`' for j in ev71a['complete_judges'])}. "
        f"Train-fit CONST test RPS = **{ev71a['const_test_rps']:.4f}**. "
        f"`api_gpt_4_1` `ce_map` test RPS = **{ev71a['ref_gpt41_cemap_test_rps']:.4f}**.",
        "",
        "### Pre-registered selectors and ensembles",
        "",
        method_table(ev71a["methods"]),
        "",
        "### Single-judge context (not used for test-time selection)",
        "",
        context_table(ev71a["single_judge_context"]),
    ]
    if ev71a.get("incomplete_judges"):
        parts += ["", f"Incomplete judges (excluded): `{ev71a['incomplete_judges']}`"]

    if args.eval_71b_loto and Path(args.eval_71b_loto).is_file():
        ev = json.loads(Path(args.eval_71b_loto).read_text())
        parts += [
            "",
            "## Experiment 71B — 69B harness (all 100 items vs LOTO CONST)",
            "",
            loto_table(ev["judges"]),
        ]
    if args.eval_71b_sealed and Path(args.eval_71b_sealed).is_file():
        ev = json.loads(Path(args.eval_71b_sealed).read_text())
        parts += [
            "",
            "## Experiment 71B — 69C sealed 10/5/10 harness",
            "",
            sealed_table(ev["arms"]),
        ]
    if args.eval_combined and Path(args.eval_combined).is_file():
        ev = json.loads(Path(args.eval_combined).read_text())
        parts += [
            "",
            "## Combined 71A+71B ensembles (all complete measured judges)",
            "",
            f"Complete judges: {', '.join(f'`{j}`' for j in ev['complete_judges'])}. "
            f"CONST test RPS = **{ev['const_test_rps']:.4f}**. "
            f"`api_gpt_4_1` `ce_map` test RPS = **{ev['ref_gpt41_cemap_test_rps']:.4f}**.",
            "",
            method_table(ev["methods"]),
        ]
    if args.spend and Path(args.spend).is_file():
        spend = json.loads(Path(args.spend).read_text())
        parts += [
            "",
            "## 71B token usage and estimated API spend",
            "",
            "```json",
            json.dumps(spend, indent=2),
            "```",
        ]
    parts += ["", "See `results/` for the raw JSON receipts.", ""]
    Path(args.out).write_text("\n".join(parts))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
