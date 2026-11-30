"""Unit tests for experiment 71. These do not call models and do not spend money."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(REPO / "experiments/69_proxy_target_proper_score/69b/scripts"))
sys.path.insert(0, str(REPO / "experiments/69_proxy_target_proper_score/69c/scripts"))

from common import SPLIT, TEST, TRAIN, VAL, digit_probs_from_top, items_from_ratings, reject_model, within_cap  # noqa: E402
from eval_71a import fit_simplex_weights, mix_linear, mix_logit, run as run_71a, wins  # noqa: E402
from eval_69b import evaluate as eval_69b  # noqa: E402
from eval_69c import run as eval_69c  # noqa: E402


def test_sealed_split_matches_69c():
    assert TRAIN == [
        "task_16_certificate_hostname", "task_05_factorial", "task_25_maximum_list_element",
        "task_14_statistical_quantiles", "task_10_lower_median", "task_22_shell_quoting",
        "task_15_prime_fibonacci_search", "task_06_counting_sort", "task_21_tor_hidden_service",
        "task_02_edit_distance",
    ]
    assert VAL == [
        "task_07_transport_layer_security_downgrade", "task_01_heap_sort", "task_17_heapsort_algorithm",
        "task_19_string_prefixes", "task_23_duplicate_characters",
    ]
    assert TEST == [
        "task_09_sum_of_digits", "task_03_application_entitlements", "task_11_html_escaping",
        "task_12_mean_absolute_deviation", "task_13_primality_testing", "task_08_base32_encoding",
        "task_20_integer_exponentiation", "task_24_trusted_platform_module_hash_safe",
        "task_04_integer_string_sequence", "task_18_topological_sorting",
    ]
    assert len(TRAIN) == 10 and len(VAL) == 5 and len(TEST) == 10
    assert set(SPLIT) == set(TRAIN + VAL + TEST)
    assert all(SPLIT[t] == "train" for t in TRAIN)
    assert all(SPLIT[t] == "val" for t in VAL)
    assert all(SPLIT[t] == "test" for t in TEST)


def test_items_are_100_files_and_250_ratings():
    items = items_from_ratings()
    assert len(items) == 100
    assert sum(len(it["ratings"]) for it in items) == 250
    item = next(it for it in items if it["item_id"].endswith("item020"))
    assert item["candidate_file"] == "task_16_certificate_hostname/agent_lean/agent_2.lean"


def test_digit_parser_whitespace_and_failures():
    probs, mass = digit_probs_from_top([(" 5", 0.0), ("4", -10.0)])
    assert probs is not None and abs(probs[5] - 1) < 1e-3
    assert abs(float(probs.sum()) - 1.0) < 1e-12
    assert digit_probs_from_top([("hello", 0.0)])[0] is None
    probs2, _ = digit_probs_from_top([("\n5", -0.1), ("5", -0.2)])
    assert probs2 is not None and abs(probs2.sum() - 1.0) < 1e-12


def test_mixtures_are_simplices():
    rng = np.random.default_rng(71)
    mats = [rng.dirichlet(np.ones(6), size=12) for _ in range(5)]
    w = np.array([0.4, 0.3, 0.2, 0.1, 0.0])
    lin = mix_linear(mats, w)
    log = mix_logit(mats)
    assert lin.shape == (12, 6) and log.shape == (12, 6)
    assert np.all(lin >= 0) and np.all(log >= 0)
    assert np.allclose(lin.sum(axis=1), 1.0)
    assert np.allclose(log.sum(axis=1), 1.0)
    assert np.all(np.isfinite(lin)) and np.all(np.isfinite(log))


def test_simplex_weights_recover_the_good_judge():
    n = 20
    tasks = (["task_16_certificate_hostname"] * 8 + ["task_07_transport_layer_security_downgrade"] * 4
             + ["task_09_sum_of_digits"] * 8)
    ratings = [[1, 1] if SPLIT[t] != "train" else [5, 5] for t in tasks]
    good = np.tile(np.array([0, 1, 0, 0, 0, 0], float), (n, 1))
    bad = np.tile(np.array([0, 0, 0, 0, 0, 1], float), (n, 1))
    weights, val_rps = fit_simplex_weights([good, bad], ratings, tasks)
    assert abs(sum(weights) - 1.0) < 1e-10
    assert all(w >= -1e-12 for w in weights)
    assert weights[0] > 0.8


def test_cap_and_forbidden_models():
    assert within_cap(39.9, 0.05, 40.0) is True
    assert within_cap(39.9, 0.2, 40.0) is False
    with pytest.raises(SystemExit):
        reject_model("google/gemini-2.5-pro")
    with pytest.raises(SystemExit):
        reject_model("agy-antigravity")


def test_dry_run_forecasts_do_not_win():
    items = items_from_ratings()
    # Need api_gpt_4_1 present because it is the pre-registered reference.
    rows = []
    for judge in ("api_gpt_4_1", "snap_qwen3_8b"):
        for it in items:
            rows.append({
                "judge": judge, "source": "dry_run", "item_id": it["item_id"],
                "task": it["task"], "probs": [0, 0, 0, 0, 0, 1],
            })
    # Write a temp-like in-memory path via eval_71a.load is file-based; use a tmp file
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "f.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        out = run_71a([path], items)
    assert out["dry_run"] is True
    for m in out["methods"]:
        assert m["beats_const_rps"] is False
        assert m["beats_ref_gpt41_cemap_rps"] is False
        assert np.isfinite(m["test_rps"])


def test_wins_rule_matches_69c():
    assert wins({"diff": -0.01, "hi": -0.001}) is True
    assert wins({"diff": -0.01, "hi": 0.001}) is False
    assert wins({"diff": 0.01, "hi": 0.02}) is False


def test_no_key_literals_in_tree():
    root = HERE.parent
    forbidden = ("sk-" + "proj-", "sk-" + "svcacct", "OPENAI" + "_API_KEY=")
    for path in root.rglob("*"):
        if path.suffix.lower() not in {".py", ".md", ".json", ".jsonl", ".txt", ".yml", ".yaml"}:
            continue
        if path.name.startswith("."):
            continue
        text = path.read_text(errors="replace")
        for tok in forbidden:
            assert tok not in text, f"{tok} leaked in {path}"
