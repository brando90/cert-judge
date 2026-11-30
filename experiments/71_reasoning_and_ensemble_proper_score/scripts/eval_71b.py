#!/usr/bin/env python3
"""Experiment 71B evaluation: 69B LOTO harness, 69C sealed harness, and 71A+71B ensembles."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "experiments/69_proxy_target_proper_score/69b/scripts"))
sys.path.insert(0, str(REPO / "experiments/69_proxy_target_proper_score/69c/scripts"))
from common import items_from_ratings  # noqa: E402
from eval_69b import evaluate as eval_69b  # noqa: E402
from eval_69c import run as eval_69c  # noqa: E402
from eval_71a import run as eval_71a  # noqa: E402


def load_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--forecasts", nargs="+", required=True, help="71B forecast jsonl files")
    ap.add_argument("--baseline-forecasts", nargs="+", default=[], help="69B measured forecasts to include in the combined ensemble")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    items = items_from_ratings()
    rows = []
    for path in args.forecasts:
        rows.extend(load_rows(Path(path)))
    ev69b = eval_69b(rows, items)
    ev69c = eval_69c(rows, items)
    (out_dir / "eval_71b_loto.json").write_text(json.dumps(ev69b, indent=2) + "\n")
    (out_dir / "eval_71b_sealed.json").write_text(json.dumps(ev69c, indent=2) + "\n")
    combined_paths = [Path(p) for p in list(args.baseline_forecasts) + list(args.forecasts)]
    combined = eval_71a(combined_paths, items)
    (out_dir / "eval_71a_plus_71b_ensemble.json").write_text(json.dumps(combined, indent=2) + "\n")
    print(json.dumps({
        "loto_judges": [j["judge"] for j in ev69b["judges"]],
        "sealed_judges": list(ev69c["arms"]),
        "combined_judges": combined["complete_judges"],
        "combined_const_test_rps": combined["const_test_rps"],
    }))


if __name__ == "__main__":
    main()
