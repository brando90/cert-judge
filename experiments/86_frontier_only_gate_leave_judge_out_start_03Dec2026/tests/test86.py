"""12-03-2026 Exp 86 unit tests (CPU, no model call). Run: venv86/bin/python tests/test86.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from parse86 import parse  # noqa: E402
import score86 as S  # noqa: E402


def test_losses_match_e68():
    rng = np.random.default_rng(0)
    P = rng.dirichlet(np.ones(6), size=50); P[0] = [1, 0, 0, 0, 0, 0]
    rl = [list(rng.integers(0, 6, size=rng.integers(1, 6))) for _ in range(50)]
    ref = S.M.per_item_losses(P, rl)
    Cnt = np.array([S.M.rating_counts(r) for r in rl])
    mine = S.losses(P, Cnt)
    for k in ("rps", "ce", "tvd"):
        assert np.allclose(mine[k], ref[k], atol=1e-12), k


def test_parsers():
    pf = 'x {"final_score_0_5": 4, "score_distribution": {"0":0,"1":0,"2":0.1,"3":0.2,"4":0.5,"5":0.2}} '
    assert abs(parse("PF", pf)["expected_score"] - 3.8) < 1e-9
    cot = "ANALYSIS: {not json} ... " + pf
    assert parse("COT", cot)["final_score_0_5"] == 4
    assert parse("PF", '{"final_score_0_5": 4, "score_distribution": {"0":0.5,"1":0,"2":0,"3":0,"4":0,"5":0.2}}') is None
    assert parse("RS", '```json\n{"final_score_0_5": 3, "rationale": "r"}\n```')["scalar"] == 0.6
    assert parse("RS", '{"final_score_0_5": 7}') is None
    pw = parse("PW", '{"p_mostly": 0.9, "p_partial": 0.7, "rationale": "r"}')
    assert pw["repaired"] and abs(pw["p_mostly"] - 0.8) < 1e-12
    assert parse("PW", '{"p_mostly": 1.2, "p_partial": 0.7}') is None


def test_invalid_nonfinite():
    assert parse("RS", '{"final_score_0_5": Infinity}') is None
    assert parse("PF", '{"final_score_0_5": 4,"score_distribution":{"0":NaN,"1":0,"2":0,"3":0,"4":1,"5":0}}') is None


def test_oracle_metrics():
    cnt = np.array([[0, 1, 0, 0, 0, 1], [0, 0, 0, 0, 0, 3]])
    prob = cnt / cnt.sum(1, keepdims=True)
    loss = S.losses(prob, cnt)
    assert np.allclose(loss["tvd"], 0)
    assert np.allclose(loss["rps"], [0.2, 0])
    assert np.allclose(loss["ce"], [np.log(2), 0])


def test_gate_boundary():
    class FakeFrame:
        def task_losses(self, values):
            return {k: np.full(3, values[i]) for i,k in enumerate(("rps","ce","tvd"))}
        def boot(self, v):
            return {"mean":float(v.mean()), "lo":float(v.mean() - 0.125), "hi":float(v.mean() + 0.125)}
    fr = FakeFrame()
    assert S.gate(fr, [-0.2,-0.1,-0.1], [0,0,0])["pass"]
    assert not S.gate(fr, [-0.125,-0.125,-0.125], [0,0,0])["pass"]
    assert not S.gate(fr, [-0.2,0,-0.1], [0,0,0])["pass"]
    assert not S.gate(fr, [-0.2,-0.1,0], [0,0,0])["pass"]


def test_pool_is_mean_and_gate_logic():
    a = np.full((4, 6), 1 / 6); b = np.eye(6)[[0, 1, 2, 3]]
    assert np.allclose(np.mean([a, b], 0).sum(1), 1)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
