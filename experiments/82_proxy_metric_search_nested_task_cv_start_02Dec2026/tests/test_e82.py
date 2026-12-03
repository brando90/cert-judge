"""12-02-2026: deterministic metric, split, leakage and decision checks."""
import sys
from pathlib import Path
import unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import e82lib as L

class TestE82(unittest.TestCase):
 def test_loss(self):
  rng=np.random.default_rng(82); q=rng.dirichlet(np.ones(6),10); C=rng.integers(0,8,(10,6))
  got=L.losses(q,C)
  for i in range(10):
   ratings=np.repeat(np.arange(6),C[i]).tolist()
   for k,fn in [('rps',L.M.rps_item),('ce',L.M.ce_item),('tvd',L.M.tvd_item)]:
    self.assertAlmostEqual(got[k][i],fn(q[i],ratings),places=12)
  self.assertTrue(np.allclose(L.losses(C/C.sum(1)[:,None],C)['tvd'],0))
 def test_folds(self):
  ts=[f't{i:02}' for i in range(25)]
  for r,folds in enumerate(L.outer_partitions(ts)):
   self.assertEqual(sorted(sum(folds,[])),ts)
   for k,te in enumerate(folds):
    tr=sorted(set(ts)-set(te)); inner=L.inner_partition(tr,r,k)
    self.assertEqual(sorted(sum(inner,[])),tr)
    self.assertFalse(set(sum(inner,[]))&set(te))
 def test_verdict(self):
  self.assertEqual(L.verdict(True,True,True,True,False)[0],'SUPPORTED')
  self.assertEqual(L.verdict(False,True,True,True,False)[0],'NOT SUPPORTED')
  self.assertEqual(L.verdict(False,False,False,False,True)[0],'REFUTED')
 def test_multiplicity(self):
  D=np.random.default_rng(1).normal(0,.1,(10,25)); dr=L.boot_draws(25)
  one=L.max_t_simultaneous(D[:1],dr); many=L.max_t_simultaneous(D,dr)
  self.assertGreaterEqual(many['q'],one['q']); self.assertTrue(np.all(many['p_holm']>=many['p']))
 def test_heldout_labels_do_not_change_fit(self):
  d=L.Data(); tr=d.items_of(d.nontest_tasks); te=d.items_of(d.test_tasks)
  new=d.C.copy(); new[te]=new[te,::-1]; d2=L.Data(new)
  # Cover every map and all multivariate / ensemble fitters using representative inputs.
  selected=[]
  for c in L.load_candidates():
   if c['name'].startswith('H2_opus|') or c['kind'] in ('multi','ens_uniform','ens_simplex'):selected.append(c)
  for c in selected:
   np.testing.assert_allclose(L.Fitter(d).fit(c,tr)(te),L.Fitter(d2).fit(c,tr)(te),rtol=0,atol=1e-12)
if __name__=='__main__':unittest.main()
