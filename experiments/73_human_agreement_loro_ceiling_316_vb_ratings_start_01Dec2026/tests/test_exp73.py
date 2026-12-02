"""Unit + privacy tests for experiment 73. Run: python -m pytest experiments/73_*/tests -q  (CPU only, no network, no model call)."""
from __future__ import annotations

import csv
import io
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "scripts"))
import run_exp73 as R  # noqa: E402

RESULTS = EXP / "results"
M, C = R.M, R.C


@pytest.fixture(scope="module")
def n250():
    return R.load_committed("N250", R.RATINGS_N250)


@pytest.fixture(scope="module")
def n251():
    return R.load_committed("N251", R.TTJ_RATINGS_N251)


# ------------------------------------------------------------------ pins and data
def test_sha256_pins():
    for k, (p, sha) in R.PINS.items():
        assert R.sha256_file(p) == sha, k


def test_committed_snapshot_shapes(n250, n251):
    assert (n250.n, n250.n_ratings(), len(set(n250.tasks))) == (100, 250, 25)
    assert (n251.n, n251.n_ratings(), len(set(n251.tasks))) == (100, 251, 25)
    assert n250.item_ids == n251.item_ids and n250.tasks == n251.tasks
    assert [sum(s == x for s in n250.splits) // 4 for x in R.SPLITS] == [10, 5, 10]  # 4 items per task
    assert sum(1 for r in n250.rlists if len(r) == 2) == 52 and sum(1 for r in n250.rlists if len(r) >= 3) == 48
    assert set(R.SPLITS) == set(n250.splits)  # only train / validation / test names


def test_gate_g0_reproduces_exp70(n250):
    g0 = R.gate_g0(n250)
    assert g0["status"] == "PASS"
    c = g0["checks"]
    assert round(c["LORO_empirical_RPS"]["measured"], 4) == 0.0580
    assert round(c["LOTO_CONST_RPS"]["measured"], 4) == 0.0698
    assert round(c["T05_T08_QWK"]["measured"], 4) == 0.7571
    assert all(v["abs_diff_vs_json"] <= 1e-6 for v in c.values())


def test_per_item_arrays_match_metrics_aggregate(n250):
    pi = R.per_item(n250)
    agg = M.leave_one_rater_out_ceiling(n250.rlists, n250.tasks, draws=50, seed=R.SEED)
    assert abs(np.nanmean(pi["loro_s"][:, 0]) - agg["smoothed"]["rps"]) < 1e-12
    assert abs(np.nanmean(pi["loro_e"][:, 0]) - agg["empirical"]["rps"]) < 1e-12
    assert abs(np.mean(pi["disag"]) - np.mean([M.rps_decomp(M.empirical_dist(r), r)[2] for r in n250.rlists])) < 1e-12


# ------------------------------------------------------------------ pairwise statistics
def test_pair_stats_identical_and_known_values():
    a = np.array([5, 5, 4, 3, 5, 2, 5, 4])
    st = R.pair_stats(a, a.copy(), ["t"] * 8)
    assert st["RPS"] == 0 and st["TVD"] == 0 and st["MAE_05"] == 0 and st["bias_05"] == 0 and st["within1"] == 1
    assert st["QWK"] == pytest.approx(1.0) and st["Spearman"] == pytest.approx(1.0)
    b = np.array([4, 5, 4, 3, 5, 2, 5, 5])  # two disagreements of one point each
    st = R.pair_stats(a, b, ["t"] * 8)
    assert st["RPS"] == pytest.approx(np.mean(np.abs(a - b)) / 5.0)  # point-mass RPS = MAE / 5
    assert st["TVD"] == pytest.approx(2 / 8)
    assert st["bias_05"] == pytest.approx(np.mean(a - b)) and st["within1"] == 1.0
    assert st["RPS"] == pytest.approx(M.rps_item(np.eye(6)[5], [4]) / 8 + M.rps_item(np.eye(6)[4], [5]) / 8)
    assert math.isfinite(st["CE"]) and st["CE"] > 0  # Laplace CE is finite


def test_constant_scores_are_marked_not_dropped():
    a = np.array([5] * 8)
    b = np.array([5, 5, 4, 5, 5, 5, 5, 5])
    st = R.pair_stats(a, b, ["t"] * 8)
    assert st["Spearman"] == "UNDEFINED_CONST" and st["Pearson"] == "UNDEFINED_CONST"
    assert R.pair_stats(a[:2], b[:2], ["t"] * 2)["Spearman"] == "UNDEFINED_N<3"


def test_pairwise_keeps_every_pair(n250):
    main, small = R.pairwise(n250)
    raters = sorted({r for rs in n250.raters for r in rs})
    n_pairs = len(raters) * (len(raters) - 1) // 2
    assert len(main) + len(small) == n_pairs  # nothing silently dropped
    assert all(p["n_items"] >= R.MIN_SHARED for p in main)
    t = next(p for p in main if (p["rater_a"], p["rater_b"]) == ("T05", "T08"))
    assert t["n_items"] == 100 and round(t["QWK"], 4) == 0.7571


# ------------------------------------------------------------------ decision rules
@pytest.mark.parametrize("ratio,label", [(0.85, "materially tighter"), (0.8501, "modestly tighter"), (0.9499, "modestly tighter"),
                                         (0.95, "unchanged"), (1.05, "unchanged"), (1.0501, "wider"), (0.5, "materially tighter")])
def test_width_class_boundaries(ratio, label):
    assert R.width_class(ratio) == label


def test_shift_class_rule():
    assert R.shift_class(-0.01, -0.02, -0.001) == "decrease"
    assert R.shift_class(-0.01, -0.02, 0.001) == "no significant shift"
    assert R.shift_class(0.01, 0.001, 0.02) == "increase"
    assert R.shift_class(0.01, -0.001, 0.02) == "no significant shift"


def test_paired_diff_zero_for_identical(n250):
    r = R.paired_diff(n250, n250, R.acc("const", "rps"), R.acc("const", "rps"), draws=50)
    assert r["diff"] == 0 and r["verdict"] == "no significant shift" and r["n_tasks"] == 25


# ------------------------------------------------------------------ live snapshot loader
def _fake_snapshot(n251, tmp_path, with_attestation=False):
    rows = []
    for i, iid in enumerate(n251.item_ids):
        for rid, s in zip(n251.raters[i], n251.rlists[i]):
            rows.append({"rater": rid, "item_id": iid, "task_folder": n251.tasks[i], "candidate_file": "", "score": s})
    return rows


def test_live_loader_reconstructs_attestation(n251, tmp_path):
    # need real candidate paths for the join: take them from the committed N251 rows
    old = C.RATINGS
    C.RATINGS = R.TTJ_RATINGS_N251
    try:
        committed = C.load_rating_rows()
    finally:
        C.RATINGS = old
    out = [{"rater": r["rater_id"], "item_id": r["item_id"], "task_folder": r["task_folder"], "candidate_file": r["candidate_file"],
            "score": int(r["final_score_0_5"])} for r in committed]
    extra = next(r for r in committed if r["rater_id"] == "T05")
    seen = {(r["rater"], r["item_id"]) for r in out}
    new_items = [r for r in committed if r["rater_id"] == "T08" and ("T10", r["item_id"]) not in seen][:3]
    for r in new_items:
        out.append({"rater": "T10", "item_id": r["item_id"], "task_folder": r["task_folder"], "candidate_file": r["candidate_file"], "score": 5})
    p = tmp_path / "snap.csv"
    with open(p, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    ds, meta = R.load_live_snapshot(p, n251)
    assert ds.n_ratings() == 251 + 3 and meta["reconstructed_from_PREREG_rater_rule"] == 3 and meta["score_mismatch_vs_N251"] == 0
    blank = sum(a == "" for at in ds.atts for a in at)
    blank251 = sum(a == "" for at in n251.atts for a in at)
    assert blank == blank251 + 3  # new T10 rows are blank
    assert ds.drop_blank().n_ratings() == ds.n_ratings() - blank
    assert extra  # silence linters


def test_histogram_roundtrip(n251, tmp_path):
    rows = R.histogram_rows(n251)
    p = tmp_path / "h.csv"
    R.write_csv(p, rows)
    back = R.dataset_from_histogram("x", p)
    assert back.item_ids == n251.item_ids and back.tasks == n251.tasks
    assert [sorted(r) for r in back.rlists] == [sorted(r) for r in n251.rlists]
    assert all(k in rows[0] for k in ("item_id", "n0", "n5")) and "rater_id" not in rows[0]


def test_fetch_live_refuses_repo_path():
    with pytest.raises(SystemExit):
        R.fetch_live(EXP / "results" / "should_not_exist.csv")


# ------------------------------------------------------------------ reproducibility from committed histograms
@pytest.mark.skipif(not (RESULTS / "summary.json").exists(), reason="results not generated yet")
def test_histogram_mode_reproduces_reported_live_numbers():
    s = json.loads((RESULTS / "summary.json").read_text())["snapshots"]["N_live"]["overall"]
    live = R.dataset_from_histogram("N_live", RESULTS / "item_score_histograms_N_live.csv")
    got = R.summarize(live, None, draws=R.DRAWS)
    assert got["loro_empirical"]["rps"]["value"] == pytest.approx(s["loro_empirical"]["rps"]["value"], abs=1e-12)
    assert got["loro_smoothed"]["rps"]["value"] == pytest.approx(s["loro_smoothed"]["rps"]["value"], abs=1e-12)
    assert got["loro_empirical"]["rps"]["ci_lo"] == pytest.approx(s["loro_empirical"]["rps"]["ci_lo"], abs=1e-12)
    assert got["const_loto"]["rps"]["value"] == pytest.approx(s["const_loto"]["rps"]["value"], abs=1e-12)
    assert got["const_loto"]["ce"]["value"] == pytest.approx(s["const_loto"]["ce"]["value"], abs=1e-12)


# ------------------------------------------------------------------ privacy
def _rater_names() -> set[str]:
    names = set()
    for d in (R.RATINGS_N250, R.TTJ_RATINGS_N251):
        for p in d.glob("*.csv"):
            with open(p, encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    n = (r.get("rater_name") or "").strip()
                    if len(n) > 3 and r.get("rater_id") != "A1":  # A1 is the project owner, excluded from the ratings
                        names.add(n)
                    break
    return names


def _text_files():
    out = []
    for p in EXP.rglob("*"):
        if p.is_file() and p.suffix in {".csv", ".json", ".md", ".py", ".txt"} and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts:
            out.append(p)
    return out


def test_no_rater_names_anywhere_in_experiment_folder():
    names = _rater_names()
    assert len(names) >= 6
    for p in _text_files():
        text = p.read_text(encoding="utf-8", errors="replace")
        for n in names:
            assert n not in text, f"{p.name} contains a rater name"
            for part in n.split():
                if len(part) > 4 and p.name != "test_exp73.py":
                    assert not re.search(rf"\b{re.escape(part)}\b", text), f"{p.name} contains a name fragment"


def test_no_per_rater_item_level_rows_written():
    for p in RESULTS.glob("*.csv"):
        header = p.read_text(encoding="utf-8").splitlines()[0].split(",")
        has_rater = any(h in {"rater", "rater_id", "rater_name"} for h in header)
        has_item = "item_id" in header
        assert not (has_rater and has_item), f"{p.name} would hold per-rater item rows"
        if p.name.startswith("item_score_histograms"):
            assert not has_rater and "score" not in header
            assert {"item_id", "n0", "n1", "n2", "n3", "n4", "n5"} <= set(header)
    for p in RESULTS.glob("*.json"):
        text = p.read_text(encoding="utf-8")
        assert "native-heavy-11-11-2026__item" not in text, f"{p.name} contains item ids next to JSON aggregates"
        assert "docs.google.com" not in text and "spreadsheet" not in text.lower()


def test_pairwise_files_have_aggregates_only():
    for p in RESULTS.glob("pairwise_*.csv"):
        header = p.read_text(encoding="utf-8").splitlines()[0].split(",")
        assert "item_id" not in header and "score" not in header


def test_snapshot_not_in_repo_and_gitignore_untouched():
    for p in EXP.rglob("*.csv"):
        assert p.name != "ratings_live_12-01.csv"
    repo = EXP.parents[1]
    diff = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "--", ".gitignore"], capture_output=True, text=True).stdout
    assert diff.strip() == ""
