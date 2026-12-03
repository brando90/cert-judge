"""Experiment 80 tests (12-02-2026): cheap, outcome-free checks of the vectorised losses and the controls."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_exp80 as R  # noqa: E402


def test_losses_match_metrics():
    assert max(R.self_test().values()) < 1e-12


class _FakeData:
    def __init__(self):
        rng = np.random.default_rng(1)
        self.tasks = [f"t{t}" for t in range(5) for _ in range(4)]
        self.ids = [f"i{k:02d}" for k in range(20)]
        self.rl = [sorted(rng.integers(0, 6, size=rng.integers(2, 5)).tolist()) for _ in range(20)]


def test_c1_permutes_within_task_only():
    S = R.Scored(_FakeData(), np.arange(20))
    perms = R.c1_perms(S, 200, 3)
    for p in perms:
        assert np.all(S.tix[p] == S.tix)
        assert sorted(p.tolist()) == list(range(20))


def test_c3_keeps_counts_and_pooled_ratings():
    S = R.Scored(_FakeData(), np.arange(20))
    P3 = R.c3_dists(S, 50, 4)
    cnt = P3 * S.ncount[None, :, None]
    assert np.allclose(cnt, np.round(cnt))
    for t in range(S.T):
        f = S.tix == t
        assert np.allclose(cnt[:, f].sum(1), S.counts[f].sum(0)[None, :])


def test_identity_permutation_reproduces_observed():
    S = R.Scored(_FakeData(), np.arange(20))
    F = np.random.default_rng(2).dirichlet(np.ones(6), size=20)
    obs = R.per_task(F, S)["rps"].mean()
    again = R.per_task(F, S, S.P[np.arange(20)])["rps"].mean()
    assert abs(obs - again) < 1e-15


def test_perm_p():
    null = np.arange(100, dtype=float)
    assert R.perm_p(null, -1.0) == 1 / 101
    assert R.perm_p(null, 99.0) == 1.0


def test_verdict_branches():
    def rep(m, lo, hi, p1, p2, p3, ce=-1.0, tvd=-1.0):
        c = {k: {"rps": {"p_one_sided": p, "p_upper": 1-p, "obs_below_p05": p < 0.05}} for k, p in
             (("C1_within_task_label_shuffle", p1), ("C2_cross_task_label_shuffle", p2), ("C3_permuted_rater", p3))}
        return {"drps": {"mean": m, "lo": lo, "hi": hi}, "dce": {"mean": ce, "lo": ce, "hi": ce}, "dtvd": {"mean": tvd, "lo": tvd, "hi": tvd}, "controls": c}
    assert R.verdict(rep(-1, -2, -0.5, 0.01, 0.01, 0.01))["verdict"] == "SUPPORTED"
    assert R.verdict(rep(-1, -2, -0.5, 0.2, 0.01, 0.01))["verdict"] == "NOT SUPPORTED"
    assert R.verdict(rep(-1, -2, -0.5, 0.01, 0.01, 0.01, ce=1.0))["verdict"] == "NOT SUPPORTED"
    assert R.verdict(rep(-1, -2, 0.5, 0.01, 0.01, 0.01))["verdict"] == "INCONCLUSIVE"
    assert R.verdict(rep(1, 0.5, 2, 0.01, 0.01, 0.01))["verdict"] == "REFUTED"
    assert R.verdict(rep(-1, -2, 0.5, 0.6, 0.7, 0.8))["verdict"] == "INCONCLUSIVE"
    assert R.verdict(rep(-1, -2, 0.5, 0.99, 0.7, 0.8))["verdict"] == "REFUTED"


def test_individual_rps_enumeration():
    S = R.Scored(_FakeData(), np.arange(20))
    F = np.random.default_rng(7).dirichlet(np.ones(6), size=20)
    got = R.item_losses(F, S.P)["rps"]
    for i in range(20):
        expected = np.mean([np.mean([(sum(F[i, :k+1]) - int(y <= k))**2 for k in range(5)]) for y in S.ratings[i]])
        assert abs(got[i] - expected) < 1e-14


def test_const_task_mean_invariant_c1():
    S = R.Scored(_FakeData(), np.arange(20))
    F = np.tile(np.arange(1,7)/21, (20,1))
    perm = R.c1_perms(S, 20, 801)
    for p in perm:
        for k in ("rps", "ce", "tvd"):
            assert np.allclose(R.per_task(F,S)[k], R.per_task(F,S,S.P[p])[k])
