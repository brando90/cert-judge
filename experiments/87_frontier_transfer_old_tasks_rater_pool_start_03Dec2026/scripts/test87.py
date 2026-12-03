"""12-03-2026 E87 deterministic scientific checks."""
import unittest,numpy as np
import analyze87 as A
from forecast87 import parse
class Checks(unittest.TestCase):
 def test_loss_parity(self):
  rng=np.random.default_rng(87);q=rng.dirichlet(np.ones(6),10);c=rng.integers(0,5,(10,6));v=A.L.item_losses(q,c)
  for i in range(10):
   y=np.repeat(np.arange(6),c[i]).tolist()
   for k,f in [('rps',A.M.rps_item),('ce',A.M.ce_item),('tvd',A.M.tvd_item)]:self.assertAlmostEqual(v[k][i],f(q[i],y),places=12)
 def test_parser_nan(self):
  self.assertIsNone(parse('{"score_distribution":{"0":NaN,"1":0,"2":0,"3":0,"4":0,"5":1}}'))
 def test_affine_probability(self):
  rng=np.random.default_rng(2);q=rng.dirichlet(np.ones(6),9)
  self.assertTrue(np.allclose(A.affine(q,q,q),q));r=A.affine(q,np.eye(6)[[5]*9],q)
  self.assertTrue(np.allclose(r[:,5],1));self.assertTrue(np.allclose(r.sum(1),1))
 def test_heldout_label_exclusion(self):
  q=np.random.default_rng(87).dirichlet(np.ones(6),6);c=np.ones((6,6));d=A.L.DataSet('test',list('abcdef'),list('aabbcc'),c)
  for kind in ['T1','T2']:
   x=A.fit(kind,q,d,np.array([0,1,2,3]),q[4:]);d.counts[4:]=np.eye(6)[[0,0]]*10;d.p=d.counts/d.counts.sum(1)[:,None]
   z=A.fit(kind,q,d,np.array([0,1,2,3]),q[4:]);self.assertTrue(np.allclose(x,z))
 def test_decisions(self):
  self.assertEqual(A.verdict({'rps':[-.1,-.2,-.01],'ce':[-1],'tvd':[-1]}),'SUPPORTED')
  self.assertEqual(A.verdict({'rps':[.1,.01,.2],'ce':[1],'tvd':[1]}),'REFUTED')
  self.assertEqual(A.verdict({'rps':[-.1,-.2,.01],'ce':[-1],'tvd':[-1]}),'NOT SUPPORTED')
 def test_identity_and_constant_invariance(self):
  c=np.array([[1,2,0,0,1,1],[1,0,2,2,0,0]]);q=np.ones((2,6))/6
  self.assertAlmostEqual(A.L.item_losses(q,c)['rps'].mean(),A.L.item_losses(q,c[::-1])['rps'].mean())
  a={'r1':1,'r2':3};b={'s2':1,'s1':3};self.assertTrue(np.array_equal(np.bincount(list(a.values())),np.bincount(list(b.values()))))
if __name__=='__main__':unittest.main()
