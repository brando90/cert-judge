#!/usr/bin/env python3
"""Unit tests for Experiment 83 (12-02-2026): synthetic checks only, zero human-rating outcomes read."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import exp83_lib as L  # noqa: E402


class TestExp83Synthetic(unittest.TestCase):
    def test_subsample_keeps_min_r_m_without_replacement(self) -> None:
        rl = [[5, 5], [1, 3, 5], [0, 2, 4, 5], [1, 2, 3, 4, 5]]
        rng = np.random.default_rng(123)
        for r in (1, 2, 3, 4, 6):
            sub = L.subsample(rl, r, rng)
            self.assertEqual([len(x) for x in sub], [min(r, len(orig)) for orig in rl])
            for s_item, orig in zip(sub, rl):
                # Every sampled score count is <= count in original multiset
                for val in set(s_item):
                    self.assertLessEqual(s_item.count(val), orig.count(val))

    def test_fit_b_recovers_minus_half_on_exact_law(self) -> None:
        Ks = [5, 10, 15, 20, 25]
        a_true = 0.08
        b_true = -0.5
        widths = [a_true * (K ** b_true) for K in Ks]
        b_hat, a_hat = L.fit_b(Ks, widths)
        self.assertAlmostEqual(b_hat, b_true, places=12)
        self.assertAlmostEqual(a_hat, a_true, places=12)

    def test_var_components_unbiased_on_synthetic_three_level_data(self) -> None:
        """Simulate three-level normal/discrete ratings with known sigma2_T, sigma2_F, sigma2_R and uneven m_i."""
        rng = np.random.default_rng(20261202)
        # Map 6 categories y=0..5 linearly to centered values so D[i, y] = base_i + c * (y - 2.5)
        # Better yet: simulate many independent 25-task x 4-file studies directly via multinomial over 6 categories!
        # Construct item-specific D[i, y] so within-file variance of D[i, Y] under uniform Y in {0..5} is exact,
        # plus task and file shifts u_t + e_{tj} added identically across y=0..5!
        # Note: if D[i, y] = mu + u_t + e_{tj} + g(y) and Y_{ijl} ~ Uniform({0..5}) independently,
        # then Var(g(Y)) = sigma2_R, Var(e_{tj}) = sigma2_F, Var(u_t) = sigma2_T!
        g = np.array([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]) * 0.2  # population variance = (17.5 / 6) * 0.04 = 0.1166666667
        sigma2_R_true = float(np.var(g, ddof=0))
        sigma2_F_true = 0.03
        sigma2_T_true = 0.09
        K, f = 25, 4
        n_items = K * f
        tk = np.repeat(np.arange(K), f)
        m_vec = np.tile([2, 3, 4, 5], K)  # uneven m_i in {2,3,4,5}, all >= 2

        est_R, est_F_raw, est_T_raw = [], [], []
        for _ in range(1500):
            u_t = rng.normal(0.0, np.sqrt(sigma2_T_true), size=K)
            e_ij = rng.normal(0.0, np.sqrt(sigma2_F_true), size=n_items)
            shift = u_t[tk] + e_ij
            D = shift[:, None] + g[None, :]
            counts = np.vstack([rng.multinomial(int(m_vec[i]), np.full(6, 1.0 / 6.0)) for i in range(n_items)]).astype(float)
            vc = L.var_components(D, counts, tk)
            est_R.append(vc["sigma2_R"])
            est_F_raw.append(vc["sigma2_F_raw"])
            est_T_raw.append(vc["sigma2_T_raw"])

        self.assertAlmostEqual(float(np.mean(est_R)), sigma2_R_true, delta=0.002)
        self.assertAlmostEqual(float(np.mean(est_F_raw)), sigma2_F_true, delta=0.003)
        self.assertAlmostEqual(float(np.mean(est_T_raw)), sigma2_T_true, delta=0.005)

    def test_item_losses_parity_with_canonical_metrics(self) -> None:
        rng = np.random.default_rng(83)
        Q = rng.dirichlet(np.ones(6), size=12)
        rl = [rng.integers(0, 6, size=int(m)).tolist() for m in [2, 3, 4, 5] * 3]
        pl = L.M.per_item_losses(Q, rl)
        il = L.item_losses(Q, L.counts_of(rl))
        for k in ("rps", "ce", "tvd"):
            np.testing.assert_allclose(il[k], pl[k], rtol=0, atol=1e-12)

    def test_zero_secrets_and_zero_rater_names_in_exp83_folder(self) -> None:
        import csv
        import glob
        import re

        exp_dir = HERE.parent
        # Collect rater names in memory only from TTJ Exp 09 CSVs (never printed or logged)
        names = set()
        ttj_ratings = L.X72.TTJ_DEFAULT / L.X72.RATINGS_DIR_TTJ
        for p in glob.glob(str(ttj_ratings / "*.csv")):
            with open(p, encoding="utf-8", errors="ignore") as fh:
                for row in csv.DictReader(fh):
                    nm = (row.get("rater_name") or "").strip()
                    if len(nm) >= 4:
                        names.add(nm.lower())

        secret_re = re.compile(r"(sk-[A-Za-z0-9_\-]{16,}|AIza[0-9A-Za-z_\-]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xai-[A-Za-z0-9_\-]{16,})")
        for fpath in exp_dir.rglob("*"):
            if not fpath.is_file() or fpath.suffix in {".png", ".pyc"} or "__pycache__" in fpath.parts:
                continue
            txt = fpath.read_text(encoding="utf-8", errors="ignore")
            self.assertIsNone(secret_re.search(txt), f"Potential secret token pattern in {fpath.name}")
            low = txt.lower()
            for nm in names:
                self.assertNotIn(nm, low, f"Private rater name leaked in {fpath.name}")


if __name__ == "__main__":
    unittest.main()
