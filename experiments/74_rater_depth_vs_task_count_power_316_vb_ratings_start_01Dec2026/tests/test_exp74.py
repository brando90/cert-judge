"""Tests for experiment 74 (CPU only, no model call).

Run: $HOME/.venvs/cj72/bin/python -m pytest experiments/74_*/tests/test_exp74.py -q
Checks: SHA-256 pins, data counts, reuse of the canonical metrics, weighted rank correlation, resampling,
variance decomposition, reproduction of earlier experiments' numbers, CV fold structure, privacy, and
consistency of the written results with the generated JSON.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / "scripts"))
import exp74_lib as L  # noqa: E402

SNAP = Path(os.environ.get("EXP74_SNAPSHOT", "/var/lib/agent/scratch/AT-3781/ratings_live_12-01.csv"))
RES = Path(os.environ.get("EXP74_RESULTS", EXP / "results"))
M = L.M


@pytest.fixture(scope="module")
def cohorts():
    if not SNAP.exists():
        pytest.skip("uncommitted live snapshot absent; set EXP74_SNAPSHOT")
    n250, n251 = L.rows_n250(), L.rows_n251()
    live = L.rows_snapshot(SNAP)
    rows = L.make_cohort_rows(n250, n251, live)
    return {k: L.Cohort(k, v) for k, v in rows.items()}, (n250, n251, live)


@pytest.fixture(scope="module")
def fc(cohorts):
    return L.load_forecasts(cohorts[0]["N316_live"].item_ids)


# ---------------------------------------------------------------- pins and data

def test_sha256_pins():
    import run_exp74 as R
    assert L.sha256_file(L.E69B / "scripts/common.py") == "92e4e708ffae4c269f94a1d1e0fb1d40e0dbe43f21b1f95d44f135bbbe823c7b"
    assert L.sha256_file(L.E68 / "scripts/metrics.py") == "e3b0e986cf8511e5f87f0d27f4fca7b324be581f20ca359b91a864b3dcbcfbb7"
    pins = R.check_pins(L.TTJ)
    assert len(pins["files"]) == 8, "8 pinned files (2 code, 6 data) are checked"
    assert pins["all_ok"], [f for f in pins["files"] if not f["ok"]]


def test_cohort_counts(cohorts):
    c, (n250, n251, live) = cohorts
    assert (c["N250"].n_ratings, c["N251"].n_ratings, c["N316_live"].n_ratings) == (250, 251, 316)
    assert c["N200_T05_T08"].n_ratings == 200 and c["N100_single_random"].n_ratings == 100
    assert c["N100_single_T05"].n_ratings == 100 and c["N100_single_T08"].n_ratings == 100
    for coh in c.values():
        assert coh.n == 100 and len(coh.tasks) == 25 and set(np.bincount(coh.tpos)) == {4}
        assert coh.item_ids == c["N316_live"].item_ids
    assert c["N316_live"].rater_id_counts == {"T05": 100, "T08": 100, "T06": 16, "T10": 53, "T12": 30, "V02": 1, "V04": 16}
    man = json.loads(SNAP.with_name(SNAP.stem + "_manifest.json").read_text())
    assert man["total_non_a1"] == 316
    assert {k: v["scored"] for k, v in man["sheets"].items() if v["scored"]} == c["N316_live"].rater_id_counts
    assert man["sheets"]["T30"]["error"].startswith("HTTP Error 401")
    assert len(man["sheets"]) == 34
    assert (c["N316_live"].m.mean()) == pytest.approx(3.16)


def test_n200_matches_live_t05_t08(cohorts):
    c, (n250, n251, live) = cohorts
    chk = L.Cohort("chk", [r for r in live if r["rater_id"] in ("T05", "T08")])
    assert [sorted(a) for a in chk.ratings] == [sorted(a) for a in c["N200_T05_T08"].ratings]


def test_splits_named_train_validation_test(cohorts):
    coh = cohorts[0]["N316_live"]
    assert sorted(set(coh.split)) == ["test", "train", "validation"]
    assert (len(coh.idx_split("train")), len(coh.idx_split("validation")), len(coh.idx_split("test"))) == (40, 20, 40)


def test_single_rater_is_one_per_item(cohorts):
    c = cohorts[0]["N100_single_random"]
    assert set(c.m) == {1.0}


# ---------------------------------------------------------------- metrics reuse

def test_tables_match_canonical_metrics(cohorts, fc):
    coh = cohorts[0]["N316_live"]
    Q = fc["api_gpt_4_1"]
    R, E = L.rating_tables(Q)
    for i in range(0, 100, 7):
        assert (coh.phat[i] * R[i]).sum() == pytest.approx(M.rps_item(Q[i], coh.ratings[i]), abs=1e-12)
        assert (coh.phat[i] * E[i]).sum() == pytest.approx(M.ce_item(Q[i], coh.ratings[i]), abs=1e-12)
        assert 0.5 * np.abs(Q[i] - coh.phat[i]).sum() == pytest.approx(M.tvd_item(Q[i], coh.ratings[i]), abs=1e-12)


def test_weighted_rank_matches_multiset_spearman():
    rng = np.random.default_rng(1)
    x = np.round(rng.normal(size=12), 1)
    y = np.round(rng.normal(size=12), 1)
    w = rng.integers(0, 4, size=12)
    w[0] = max(w[0], 1)
    rep = np.repeat(np.arange(12), w)
    want_s = M.spearman_corr(x[rep], y[rep])
    want_p = M.pearson_corr(x[rep], y[rep])
    W = w[None, :].astype(float)
    got_s = L.weighted_pearson(L.weighted_rank_matrix(x, W), L.weighted_rank_matrix(y, W), W)[0]
    got_p = L.weighted_pearson(x, y, W)[0]
    assert got_s == pytest.approx(want_s, abs=1e-12)
    assert got_p == pytest.approx(want_p, abs=1e-12)


# ---------------------------------------------------------------- frames, resampling, decomposition

@pytest.fixture(scope="module")
def native_loto(cohorts, fc):
    """LOTO frame for native forecasts only (CONST fitted on the 24 other tasks), as in experiment 69B."""
    coh = cohorts[0]["N250"]
    Q = {"api_gpt_4_1:native": fc["api_gpt_4_1"]}
    C = np.zeros((coh.n, 6))
    for k in range(25):
        hold = np.where(coh.tpos == k)[0]
        fit = np.where(coh.tpos != k)[0]
        C[hold] = M.fit_const([coh.ratings[i] for i in fit])(np.zeros(coh.n))[hold]
    return L.Frame(coh, "loto", Q, C, np.arange(coh.n))


def test_reproduces_exp69b_loto_native_rps(native_loto):
    ref = json.loads((L.E69B / "results/eval_69b_all_measured.json").read_text())
    j = next(x for x in ref["judges"] if x["judge"] == "api_gpt_4_1")
    res = native_loto.analyze(["api_gpt_4_1:native"], B=2000, two_stage=False, metrics=("rps", "ce", "tvd", "spearman", "pearson"))["api_gpt_4_1:native"]
    assert res["rps"]["point"] == pytest.approx(j["vs_const_rps"]["diff"], abs=1e-12)
    assert res["rps"]["one"]["lo"] == pytest.approx(j["vs_const_rps"]["lo"], abs=1e-12)
    assert res["rps"]["one"]["hi"] == pytest.approx(j["vs_const_rps"]["hi"], abs=1e-12)
    assert res["ce"]["point"] == pytest.approx(j["vs_const_ce"]["diff"], abs=1e-9)
    assert res["tvd"]["point"] == pytest.approx(j["vs_const_tvd"]["diff"], abs=1e-12)
    assert res["spearman"]["point"] == pytest.approx(j["spearman"], abs=1e-12)
    assert res["pearson"]["point"] == pytest.approx(j["pearson"], abs=1e-12)


def test_star_resample_support_and_sums(native_loto):
    st = native_loto.star(200)
    assert np.allclose(st.sum(-1), 1.0)
    assert np.all(st[:, native_loto.phat == 0] == 0)  # ratings never invented outside an item's observed scores
    m1 = np.where(native_loto.m == 1)[0]
    assert len(m1) == 0  # N250: every item has >= 2 ratings


def test_decomposition_bounds_and_identity(native_loto):
    res = native_loto.analyze(["api_gpt_4_1:native"], B=500, two_stage=True)["api_gpt_4_1:native"]
    for metric in L.METRICS:
        d = res[metric]["decomp"]
        assert 0.0 <= d["share_within"] <= 1.0 and 0.0 <= d["share_between"] <= 1.0
        assert d["share_within"] + d["share_between"] == pytest.approx(1.0)
        assert d["v_between"] + d["v_within"] == pytest.approx(d["v_total"])
    # unbiased within variance >= the plug-in (rater-only bootstrap) variance for the linear metrics
    for metric in L.LINEAR:
        assert res[metric]["decomp"]["v_within"] >= 0.8 * res[metric]["rater_only_var"]
    # two-stage CI is at least as wide as one-stage CI (it adds rater noise on top)
    assert res["rps"]["two"]["width"] >= 0.95 * res["rps"]["one"]["width"]


def test_width_projection_monotone():
    dec = {"v_between": 0.8, "v_within": 0.2, "v_total": 1.0, "v_within_m1": 0.2 * 3.0}
    r10, r32 = L.width_ratio_m(dec, 10, 3.0), L.width_ratio_m(dec, 32, 3.0)
    assert 1.0 > r10 > r32 > L.width_floor_ratio(dec) > 0
    assert L.width_ratio_m(dec, 3.0, 3.0) == pytest.approx(1.0)
    assert L.width_floor_ratio(dec) == pytest.approx(np.sqrt(0.8))


def test_power_formulas():
    assert L.power_normal(-1.96, 1.0) == pytest.approx(0.5, abs=1e-3)
    assert L.power_normal(0.0, 1.0) == pytest.approx(0.025, abs=1e-3)
    k = L.k_star_power(width_k25=2 * L.Z975 * 0.01, mu=-0.01)
    assert k == pytest.approx((L.Z975 + L.Z80) ** 2 * 25.0, rel=1e-9)
    assert np.isinf(L.k_star_power(1.0, 0.1))
    proj = L.planning_projection(0.1, -0.05, [25, 100])
    assert proj[0]["width"] == pytest.approx(0.1) and proj[1]["width"] == pytest.approx(0.05)


def test_reproduces_exp71a_ensemble_test_rps(cohorts, fc):
    """Our train-fit ce_map log pool equals experiment 71A's ens_logit_avg_cemap on the N=250 sealed test tasks."""
    coh = cohorts[0]["N250"]
    train = coh.idx_split("train")
    arms, const = L.fit_arms(coh, fc, train)
    test = coh.idx_split("test")
    loss = np.array([M.rps_item(arms[L.ENS][i], coh.ratings[i]) for i in range(coh.n)])
    mine = float(np.mean([loss[coh.tpos == k].mean() for k in sorted(set(coh.tpos[test]))]))
    ref = json.loads((L.E71 / "results/eval_71a.json").read_text())
    want = next(m for m in ref["methods"] if m["method"] == "ens_logit_avg_cemap")["test_rps"]
    # ce_map is an iterative (L-BFGS) fit; single-thread BLAS here vs default threads in 71A gives ~3e-7 differences
    assert mine == pytest.approx(want, abs=2e-6)


# ---------------------------------------------------------------- CV structure

def test_cv_folds_partition():
    for r in range(5):
        folds = L.cv_folds(25, r)
        assert len(folds) == 5
        for train, val, test in folds:
            assert (len(train), len(val), len(test)) == (15, 5, 5)
            assert len(set(train) | set(val) | set(test)) == 25
        tests = np.concatenate([f[2] for f in folds])
        assert sorted(tests.tolist()) == list(range(25))
    assert not np.array_equal(L.cv_folds(25, 0)[0][2], L.cv_folds(25, 1)[0][2])


def test_boot_pair_rule():
    a = np.full(25, -1.0) + np.random.default_rng(0).normal(0, 0.01, 25)
    b = np.zeros(25)
    assert L.boot_pair(a, b)["verdict"] == "first_beats"
    assert L.boot_pair(b, a)["verdict"] == "second_beats"
    assert L.boot_pair(b, b + np.random.default_rng(1).normal(0, 1, 25))["verdict"] == "tie"


# ---------------------------------------------------------------- privacy and repo rules

def _text_files():
    for p in EXP.rglob("*"):
        if p.is_file() and p.suffix in (".md", ".csv", ".json", ".py", ".txt") and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts:
            yield p


def _rater_names() -> set[str]:
    names = set()
    base = next((L.TTJ / "experiments").glob("09_*")) / "ratings"
    for f in base.glob("*.csv"):
        m = re.match(r"(.+?)__", f.name)
        if m:
            names.add(m.group(1).replace("_", " "))
        with open(f) as fh:
            for row in csv.DictReader(fh):
                if row.get("rater_name"):
                    names.add(row["rater_name"].strip())
                break
    names.discard("Brando Miranda")  # the author of the repo may be named in prose; he is excluded from analysis (A1)
    return {n for n in names if len(n) > 4}


def test_privacy_no_rater_names_no_per_rater_rows():
    names = _rater_names()
    assert len(names) >= 20
    for p in _text_files():
        text = p.read_text(errors="replace")
        low = text.lower()
        for n in names:
            assert n.lower() not in low, f"{p.name} contains a rater name"
        # no per-rater item rows: a rater id next to an item id on one line, or a CSV with a rater column
        for line in text.splitlines():
            assert not re.search(r"\b[TV]\d{2}\b.*native-heavy-11-11-2026__item\d+", line), f"{p.name}: per-rater item row"
        if p.suffix == ".csv":
            header = text.splitlines()[0].lower().split(",")
            assert "rater" not in header and "rater_id" not in header and "rater_name" not in header, f"{p.name}: rater column"
    # raw ratings snapshot is not inside the repo folder
    assert not (EXP / "ratings_live_12-01.csv").exists()


def test_histogram_is_deidentified_and_complete():
    p = RES / "item_histograms_N316.csv"
    if not p.exists():
        pytest.skip("results not generated yet")
    rows = list(csv.DictReader(open(p)))
    assert list(rows[0].keys()) == ["item_id", "task", "n0", "n1", "n2", "n3", "n4", "n5"]
    assert len(rows) == 100
    assert sum(int(r[f"n{k}"]) for r in rows for k in range(6)) == 316
    assert all(sum(int(r[f"n{k}"]) for k in range(6)) >= 1 for r in rows)


def test_repo_rules_in_text():
    forbidden = ["llama" + " 4", "llama" + "-4", "san" + "mi", "dev" + " set", "development" + " set", "development" + " panel"]
    for p in _text_files():
        if p.name == "PREREG.md":
            continue
        low = p.read_text(errors="replace").lower()
        for w in forbidden:
            assert w not in low, f"{p.name} contains forbidden term {w!r}"


def test_figure_grid_on_every_axis():
    src = (EXP / "scripts/run_exp74.py").read_text()
    assert "for ax in axes:" in src and "ax.grid(True" in src
    fig = RES / "fig_variance_and_power_316.png"
    if fig.exists():
        assert fig.stat().st_size > 20_000


# ---------------------------------------------------------------- results consistency

def _need(path):
    if not path.exists():
        pytest.skip(f"{path.name} not generated yet")
    return json.loads(path.read_text())


def test_hypotheses_json_matches_analysis():
    an = _need(RES / "analysis_by_cohort.json")
    hyp = _need(RES / "hypotheses.json")
    P = L.PRIMARY_ARMS
    for fr in ("loto", "test"):
        shares = [an["N316_live"][fr][a]["rps"]["decomp"]["share_between"] for a in P]
        assert hyp["SUPPORTS_rule"]["C1_median_between_task_share"][fr] == pytest.approx(float(np.median(shares)))
    ks = _need(RES / "k_scaling.json")
    for a in P:
        curve = {int(k): v for k, v in ks["raw"][a]["rps"].items()}
        assert ks["beta"][a]["rps"] == pytest.approx(L.fit_beta(curve))
    assert hyp["SUPPORTS_rule"]["C3_median_beta_rps"] == pytest.approx(float(np.median([ks["beta"][a]["rps"] for a in P])))


def test_full_denominators_logged():
    log = _need(RES / "pins_and_fetch_log.json")
    assert log["pins"]["all_ok"] is True
    assert log["fetched_utc"] == "2026-12-01T19:47:42Z" and log["fetched_pacific"].startswith("12-01-2026 11:47:42")
    assert log["sheets_failed"] and "T30" in log["sheets_failed"] and "401" in log["sheets_failed"]["T30"]
    assert log["sheets_listed"] == 34 and log["sheets_listed_non_A1"] == 33
    assert log["denominator_cells_non_A1_sheets"] == 3300 and log["total_non_A1_scored"] == 316
    assert log["per_rater_id_scored_counts"] == {"T05": 100, "T06": 16, "T08": 100, "T10": 53, "T12": 30, "V02": 1, "V04": 16}


def test_results_md_is_the_rendering_of_the_json():
    md = EXP / "results.md"
    if not md.exists() or not (RES / "hypotheses.json").exists():
        pytest.skip("results.md not generated yet")
    sys.path.insert(0, str(EXP / "scripts"))
    import render_results as R
    if os.environ.get("EXP74_RESULTS"):
        pytest.skip("results directory overridden; results.md belongs to the default results/")
    assert R.render() == md.read_text()
