import numpy as np, cj_lib as L
def test_vectorized_matches_metrics():
    for ds in (L.load_native(), L.load_old()):
        rng = np.random.default_rng(0); Q = rng.dirichlet(np.ones(6), ds.n); Q[0] = [1, 0, 0, 0, 0, 0]
        V = L.item_losses(Q, ds.counts); ref = L.M.per_item_losses(Q, ds.rating_lists())
        for k in ("rps", "ce", "tvd"):
            assert np.allclose(V[k], ref[k], atol=1e-10), k
def test_counts():
    n = L.load_native(); o = L.load_old()
    assert set(n.tasks).isdisjoint(set(o.tasks))
    assert (n.split == "test").sum() == 40
