"""Unit tests for experiment 72 (re-score of frozen forecasts on the refreshed VeriBench ratings).

Run: python -m pytest experiments/72_rescore_frozen_forecasts_316_vb_ratings_start_01Dec2026/tests/test_exp72.py
Tests that need the generated results/ files skip with a clear message if the script has not been run.
"""
from __future__ import annotations

import csv
import io
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pytest

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "scripts"))
import run_exp72 as R  # noqa: E402

RESULTS = EXP / "results"
TTJ = R.TTJ_DEFAULT


def need(path: Path):
    if not path.exists():
        pytest.skip(f"{path.name} not generated yet; run scripts/run_exp72.py")


# ---------------------------------------------------------------- PREREG decision rules
@pytest.mark.parametrize("ratio,expected", [
    (0.50, "materially tighter"), (0.85, "materially tighter"), (0.8501, "modestly tighter"), (0.9499, "modestly tighter"),
    (0.95, "unchanged (task-limited)"), (1.0, "unchanged (task-limited)"), (1.05, "unchanged (task-limited)"), (1.0501, "wider"),
    (float("nan"), "undefined"),
])
def test_width_class_boundaries(ratio, expected):
    assert R.width_class(ratio) == expected


def test_wins_requires_mean_and_hi_below_zero():
    assert R.wins({"diff": -0.01, "lo": -0.03, "hi": -0.001})
    assert not R.wins({"diff": -0.01, "lo": -0.03, "hi": 0.0})  # hi must be strictly below 0
    assert not R.wins({"diff": 0.01, "lo": -0.03, "hi": -0.001})
    assert R.reversal({"diff": 0.01, "lo": 0.001, "hi": 0.03})
    assert not R.reversal({"diff": 0.01, "lo": -0.001, "hi": 0.03})


def test_split_delta_and_profile_rule():
    assert R.split_delta([0.6, 0.8, 0.8]) == pytest.approx(0.2)
    assert math.isnan(R.split_delta([0.6, float("nan"), 0.8]))
    # improves only if Delta falls AND the test-split CI is <= 0.85x as wide AND rho_test > 0
    assert R.split_profile_improves(0.30, 0.20, 0.40, 0.30, 0.5)
    assert not R.split_profile_improves(0.30, 0.20, 0.40, 0.36, 0.5)  # ratio 0.9
    assert not R.split_profile_improves(0.30, 0.35, 0.40, 0.30, 0.5)  # Delta up
    assert not R.split_profile_improves(0.30, 0.20, 0.40, 0.30, -0.1)  # rho_test <= 0
    assert not R.split_profile_improves(0.30, 0.20, 0.40, 0.30, float("nan"))


# ---------------------------------------------------------------- ratings handling
def test_norm_rows_drops_a1_and_casts_scores():
    rows, dropped = R._norm_rows([
        {"rater_id": "A1", "item_id": "i1", "candidate_file": "x", "final_score_0_5": "5"},
        {"rater": "T05", "item_id": "i1", "candidate_file": "x", "score": "4"},
        {"rater_id": "T08", "item_id": "i2", "candidate_file": "y", "final_score_0_5": "3.0"},
    ])
    assert dropped == 1
    assert [(r["rater_id"], r["final_score_0_5"]) for r in rows] == [("T05", "4"), ("T08", "3")]


def test_hist_roundtrip(tmp_path):
    task = R.C.TRAIN[0]
    rows = [{"item_id": "native-heavy-11-11-2026__item900", "candidate_file": f"{task}/agent_lean/agent_1.lean", "final_score_0_5": s} for s in ("5", "5", "3", "0")]
    items = R.C.items_from_ratings(rows)
    R.write_hist(tmp_path / "h.csv", items)
    back = R.items_from_hist(tmp_path / "h.csv")
    assert back[0]["ratings"] == [0, 3, 5, 5]
    assert back[0]["split"] == "train" and back[0]["task"] == task
    header = (tmp_path / "h.csv").read_text().splitlines()[0]
    assert "rater" not in header.lower()
    assert "validation" in R.SPLIT_NAME.values() and "val" not in R.SPLIT_NAME.values()


def test_t06_item020_path_repair_is_reused():
    good = "task_16_certificate_hostname/agent_lean/agent_2.lean"
    rows = [
        {"item_id": "native-heavy-11-11-2026__item020", "candidate_file": "free text typed by a participant", "final_score_0_5": "4"},
        {"item_id": "native-heavy-11-11-2026__item020", "candidate_file": good, "final_score_0_5": "5"},
        {"item_id": "native-heavy-11-11-2026__item020", "candidate_file": good, "final_score_0_5": "5"},
    ]
    item = R.C.items_from_ratings(rows)[0]
    assert item["candidate_file"] == good and item["task"] == "task_16_certificate_hostname"


def test_sealed_split_is_10_5_10_and_named_train_validation_test():
    assert (len(R.C.TRAIN), len(R.C.VAL), len(R.C.TEST)) == (10, 5, 10)
    assert set(R.C.SPLIT.values()) == {"train", "val", "test"}
    assert set(R.SPLIT_NAME.values()) == {"train", "validation", "test"}


def test_fetch_stamp_is_month_first_pst():
    s = R.fetch_stamp("2026-12-01T19:47:42Z")
    assert s["fetched_pst"] == "12-01-2026 11:47:42 PST"
    assert s["fetched_utc"] == "2026-12-01T19:47:42Z"


def test_fetch_live_with_mock_logs_unverified_sheet(tmp_path):
    manifest = {"files": [
        {"rater_id": "T05", "packet": "native_main", "spreadsheet_id": "sheetT05"},
        {"rater_id": "T08", "packet": "native_main", "spreadsheet_id": "sheetT08"},
        {"rater_id": "T01", "packet": "warmup", "spreadsheet_id": "warm"},
    ]}
    (tmp_path / "ratings").mkdir()
    (tmp_path / "ratings" / "RAW_MANIFEST.json").write_text(json.dumps(manifest))
    (tmp_path / "README.md").write_text("Also rating: `T30` someone ([Sheet](https://docs.google.com/spreadsheets/d/sheetT30/edit))\n")
    pages = {"sheetT05": "item_id,final_score_0_5,candidate_file\ni1,5,f1\ni2,,f2\ni3,4,f3\n", "sheetT08": "item_id,final_score_0_5,candidate_file\ni1,3,f1\n"}

    def fetcher(sid):
        if sid == "sheetT30":
            raise RuntimeError("HTTP Error 401: Unauthorized")
        return pages[sid]

    rows, info = R.fetch_live(tmp_path / "ratings" / "RAW_MANIFEST.json", fetcher=fetcher)
    assert len(rows) == 3 and {r["rater_id"] for r in rows} == {"T05", "T08"}
    assert "warm" not in str(info)  # only native_main sheets
    assert info["sheets"]["T30"]["error"].startswith("HTTP Error 401")  # logged, not dropped
    assert info["sheets"]["T05"]["scored"] == 2 and info["sheets"]["T05"]["rows"] == 3


def test_diff_snapshots_counts_edits_adds_removals():
    a = {("T05", "i1"): 5, ("T05", "i2"): 4}
    b = {("T05", "i1"): 5, ("T05", "i2"): 3, ("T10", "i1"): 5}
    assert R.diff_snapshots(a, b) == {"added": 1, "removed": 0, "score_edits_on_shared_cells": 1, "shared_cells": 2}


# ---------------------------------------------------------------- scoring plumbing
def hist_data(name="N_live"):
    path = RESULTS / f"ratings_item_hist_{name}.csv"
    need(path)
    return R.Data(R.items_from_hist(path), name)


def test_oracle_forecast_has_zero_tvd_and_beats_const():
    data = hist_data()
    probs = np.vstack([np.bincount(r, minlength=6) / len(r) for r in data.rl]).astype(float)
    const = R.M.fit_const([data.rl[i] for i in data.idx("train")])(np.zeros(data.n))
    rep = R.variant_report(probs, probs @ np.arange(6), data, np.arange(data.n), data.all_tasks, const)
    assert rep["tvd"] == pytest.approx(0.0, abs=1e-12)
    assert rep["vs_const"]["rps"]["hi"] < 0 and rep["beats_const_rps"]
    assert rep["n_tasks"] == 25 and rep["vs_const"]["rps"]["draws"] == R.B == 2000


def test_variant_report_is_deterministic():
    data = hist_data()
    probs = np.full((data.n, 6), 1 / 6)
    const = R.M.fit_const(data.rl)(np.zeros(data.n))
    a = R.variant_report(probs, np.full(data.n, 2.5), data, np.arange(data.n), data.all_tasks, const)
    b = R.variant_report(probs, np.full(data.n, 2.5), data, np.arange(data.n), data.all_tasks, const)
    assert json.dumps(R.jsonable(a)) == json.dumps(R.jsonable(b))


def test_corr_block_reports_finite_draws_and_ci_order():
    data = hist_data()
    x = np.arange(data.n, dtype=float)
    blk = R.corr_block(x, data.human05, data.t_arr, "spearman")
    assert blk["draws"] == 2000 and 0 < blk["finite_draws"] <= 2000
    assert blk["lo"] <= blk["point"] + 0.5 and blk["lo"] <= blk["hi"]
    assert blk["n_tasks"] == 25


def test_panel_inputs_are_complete_and_baseline_seed():
    if not TTJ.exists():
        pytest.skip("sibling trustworthy-theorem-judges checkout not present")
    data = hist_data()
    a, cover_a = R.load_panel_a(data)
    assert set(a) == set(R.PANEL_A_JUDGES) and all(c["files_covered"] == 100 and c["files_total"] == 100 for c in cover_a)
    b, cover_b = R.load_panel_b(data, TTJ)
    assert set(b) == set(R.PANEL_B) and all(c["complete"] for c in cover_b)
    rand = np.random.default_rng(69).uniform(0.0, 1.0, size=100)
    np.testing.assert_allclose(b["seeded_random_uniform"]["scalar_fit"], rand)
    for e in list(a.values()) + list(b.values()):
        assert e["probs"].shape == (100, 6) and np.allclose(e["probs"].sum(1), 1.0, atol=1e-3)


def test_unmeasured_and_not_recomputable_are_logged_not_dropped():
    names = {u["judge"]: u["status"] for u in R.UNMEASURED}
    assert names["snap_qwen3_8b_cot"] == "UNMEASURED_OFFLINE_WEIGHTS_MISSING"
    assert sum(1 for s in names.values() if s == "NOT_RECOMPUTABLE_WITHOUT_NEW_CALLS") == 3
    log = RESULTS / "coverage_and_unmeasured_log.json"
    need(log)
    assert len(json.loads(log.read_text())["unmeasured_or_not_recomputable"]) == 4


def test_gate_g0_69b_miss_is_one_spearman_leaf_explained_by_ev_near_tie():
    """G0 does NOT pass at 1e-12 on this machine. For eval_69b the only leaf over 1e-12 is judge api_gpt_5_4 Spearman: three expected-value pairs
    differ by ~1e-16 and metrics._rank_array ties by exact equality, so treating the 2.3208 pair as tied reproduces the committed value."""
    path = RESULTS / "ratings_item_hist_N250.csv"
    need(path)
    items = R.items_from_hist(path)
    got = R.jsonable(R.E69B.evaluate(R.read_jsonl(R.P69B_FORECASTS), items))
    committed = json.loads(R.G0_TARGETS["eval_69b_all_measured"].read_text())
    miss = R.float_leaf_diffs(got, committed)
    assert len(miss) == 1 and miss[0][0].endswith("/spearman") and "judges[2]" in miss[0][0]
    assert abs(miss[0][1] - miss[0][2]) < 1e-3
    mx, bad, n = R.compare_json(got, committed)
    assert not bad and n == 75
    others = [m for m in R.float_leaf_diffs(got, committed)]
    assert all("spearman" in m[0] for m in others)


def test_float_leaf_diffs_lists_only_large_differences():
    out = R.float_leaf_diffs({"a": 1.0, "b": [1.0, 2.0], "c": {"d": 0.5}}, {"a": 1.0 + 1e-14, "b": [1.0, 2.1], "c": {"d": 0.6}})
    assert [o[0] for o in out] == ["/b[1]", "/c/d"]


def test_compare_json_flags_small_and_nonfloat_differences():
    mx, bad, _ = R.compare_json({"a": 1.0, "b": [1.0, 2.0], "c": "x"}, {"a": 1.0 + 3e-9, "b": [1.0, 2.0], "c": "y"})
    assert mx == pytest.approx(3e-9, rel=1e-3) and len(bad) == 1
    mx, bad, _ = R.compare_json({"a": float("nan")}, {"a": float("nan")})
    assert mx == 0.0 and not bad


def test_gate_g0_report_is_internally_consistent():
    rep = RESULTS / "gate_g0_report.json"
    need(rep)
    g0 = json.loads(rep.read_text())
    for name, v in g0["files"].items():
        assert v["pass_1e-12"] == (v["max_abs_float_diff"] <= 1e-12 and v["n_non_float_mismatches"] == 0), name
    assert g0["pass_primary_3_files"] == all(g0["files"][n]["pass_1e-12"] for n in R.G0_PRIMARY)
    assert set(g0["files"]) == set(R.G0_TARGETS)


def test_sha256_pins_all_match():
    rep = RESULTS / "sha256_pin_verification.json"
    need(rep)
    pins = json.loads(rep.read_text())
    assert pins["all_match"], [f["file"] for f in pins["files"] if not f["match"]]
    assert len(pins["files"]) == len(R.PINS)


# ---------------------------------------------------------------- generated aggregates
def test_histograms_match_rater_counts_and_prereg_denominators():
    counts = RESULTS / "rater_id_counts.json"
    need(counts)
    c = json.loads(counts.read_text())
    expected = {"N250": 250, "N251": 251, "N_live": 316}
    for k, total in expected.items():
        rows = list(csv.DictReader((RESULTS / f"ratings_item_hist_{k}.csv").open()))
        assert len(rows) == 100 and len({r["task"] for r in rows}) == 25
        assert sum(int(r["n_ratings"]) for r in rows) == total == c[k]["total_ratings"] == sum(c[k]["per_rater_id_counts"].values())
        assert all(sum(int(r[f"c{j}"]) for j in range(6)) == int(r["n_ratings"]) for r in rows)
        assert {r["split"] for r in rows} == {"train", "validation", "test"}
    assert c["N_live"]["per_rater_id_counts"] == {"T05": 100, "T06": 16, "T08": 100, "T10": 53, "T12": 30, "V02": 1, "V04": 16}
    assert c["changes"]["N251_to_N_live"]["added"] == 65 and c["changes"]["N251_to_N_live"]["score_edits_on_shared_cells"] == 0


def test_fetch_receipt_records_both_time_zones_and_unverified_t30():
    rec = RESULTS / "rating_fetch_receipt.json"
    need(rec)
    r = json.loads(rec.read_text())
    assert re.fullmatch(r"\d\d-\d\d-\d{4} \d\d:\d\d:\d\d PST", r["fetched_pst"])
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", r["fetched_utc"])
    assert "T30" in r["unverified_sheets"]


def test_ci_width_csv_has_denominators_and_rule_classes():
    path = RESULTS / "ci_width_comparison.csv"
    need(path)
    rows = list(csv.DictReader(path.open()))
    assert rows and all(r["class_vs_250"] in {"materially tighter", "modestly tighter", "unchanged (task-limited)", "wider", "undefined"} for r in rows)
    for r in rows:
        w250, wl = float(r["width_N250"]), float(r["width_N_live"])
        if w250 > 0:
            assert float(r["width_ratio_live_over_250"]) == pytest.approx(wl / w250)
            assert R.width_class(float(r["width_ratio_live_over_250"])) == r["class_vs_250"]
    assert {int(r["n_tasks"]) for r in rows} == {10, 25}


def test_results_json_have_full_denominators():
    for k, total in (("N250", 250), ("N251", 251), ("N_live", 316)):
        p = RESULTS / f"eval_exp72_{k}.json"
        need(p)
        d = json.loads(p.read_text())
        assert (d["n_items"], d["n_tasks"], d["n_test_tasks"], d["n_ratings"]) == (100, 25, 10, total)
        j = d["loto"]["api_gpt_4_1"]["ce_map"]
        assert j["n_items"] == 100 and j["n_tasks"] == 25 and j["spearman"]["draws"] == 2000


def test_table_headers_put_rps_ce_tvd_before_spearman_pearson():
    p = RESULTS / "tables.md"
    need(p)
    header_lines = [ln for ln in p.read_text().splitlines() if ln.startswith("| ") and ("RPS" in ln) and ("Spearman" in ln or "Pearson" in ln)]
    assert header_lines
    for ln in header_lines:
        assert ln.index("RPS") < ln.index("CE") < ln.index("TVD") < ln.index("MAE") < ln.index("bias")
        if "Spearman [" in ln:
            assert ln.index("bias") < ln.index("Spearman") < ln.index("Pearson")


def test_results_md_embeds_generated_tables_verbatim():
    md = EXP / "results.md"
    tab = RESULTS / "tables.md"
    need(md)
    need(tab)
    text = md.read_text()
    for ln in tab.read_text().splitlines():
        if ln.startswith("| ") and not ln.startswith("|---"):
            assert ln in text, f"table row missing from results.md: {ln[:80]}"


def test_results_md_structure_and_naming_rules():
    md = EXP / "results.md"
    need(md)
    text = md.read_text()
    assert text.lstrip().lower().startswith("# ")
    first_h2 = text.index("\n## ")
    assert "bottom line" in text[:first_h2 + 40].lower() or "bottom line" in text[first_h2:first_h2 + 60].lower()
    assert text.lower().rfind("caveats") > text.lower().rfind("## table 10")
    assert "claude-sonnet-5-5" in text and "Claude Code subagent for ub9sc" in text
    assert "no model call produced any score" in text
    low = text.lower()
    for bad in ("dev set", "development set", "development panel"):
        assert bad not in low
    assert "llama" not in low.replace("never llama 4", "")


def test_figure_exists_and_every_axis_has_grid():
    fig = RESULTS / "comparison_exp72_N250_N251_N316.png"
    need(fig)
    assert fig.stat().st_size > 20_000
    src = (EXP / "scripts/run_exp72.py").read_text()
    body = src[src.index("def make_figure"):src.index("# ------------------------------------------------------------------ analysis stage")]
    assert body.count("ax.grid(True)") >= 3 and "plt.subplots(2, 2" in body
    assert body.count("axes[") >= 2


# ---------------------------------------------------------------- privacy
def roster_names() -> list[str]:
    d = TTJ / R.RATINGS_DIR_TTJ
    if not d.exists():
        pytest.skip("sibling trustworthy-theorem-judges checkout not present; cannot derive the roster to scan for")
    names = set()
    for p in d.glob("*__*_*.csv"):
        first = p.name.split("__")[0]
        if first:
            names.add(first)
    return sorted(names)


def test_no_rater_names_or_emails_anywhere_in_the_experiment_folder():
    names = roster_names()
    assert len(names) > 20
    pngs = {".png"}
    offenders = []
    for path in EXP.rglob("*"):
        if not path.is_file() or path.suffix in pngs or "__pycache__" in path.parts or path.suffix == ".pyc" or ".pytest_cache" in path.parts:
            continue
        text = path.read_text(errors="ignore")
        low = text.lower()
        for nm in names:
            spaced = nm.replace("_", " ").lower()
            if nm.lower() in low or spaced in low:
                offenders.append((str(path.relative_to(EXP)), "name"))
        if re.search(r"[\w.+-]+@(gmail|stanford|vals|yahoo|outlook|hotmail|icloud)\.[a-z]+", low):
            offenders.append((str(path.relative_to(EXP)), "email"))
    assert not offenders, offenders[:10]


def test_no_per_rater_rows_or_rater_columns_in_results():
    for path in RESULTS.glob("*.csv"):
        header = path.read_text().splitlines()[0].lower()
        assert "rater" not in header, path.name
        assert "final_score" not in header, path.name
    for path in RESULTS.glob("*.json"):
        text = path.read_text()
        assert "rater_name" not in text, path.name
    counts = RESULTS / "rater_id_counts.json"
    need(counts)
    ids = set(json.loads(counts.read_text())["N_live"]["per_rater_id_counts"])
    assert all(re.fullmatch(r"[TVA]\d\d", i) for i in ids)
