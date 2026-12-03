"""12-03-2026 Synthetic-only E88 correctness checks."""
import unittest,json
import numpy as np
from analyze88 import L,folds,ridge,taskavg,risk,corr,nested,ranking_error
from run88 import parse
class Tests(unittest.TestCase):
 def test_parser(self):
  d={'final_score_0_5':5,'score_distribution':{str(k):float(k==5) for k in range(6)}}
  self.assertEqual(parse(json.dumps(d))['probs'],[0,0,0,0,0,1]);d['score_distribution']['0']=float('nan');self.assertIsNone(parse(json.dumps(d)))
  d['score_distribution']['0']=.1;self.assertIsNone(parse(json.dumps(d)))
 def test_loss(self):
  q=np.eye(6)[[0,5]];c=np.eye(6)[[0,0]];l=L.item_losses(q,c)
  np.testing.assert_allclose(l['rps'],[0,1]);np.testing.assert_allclose(l['tvd'],[0,1]);self.assertAlmostEqual(l['ce'][1],-np.log(1e-12))
  rl=[[0,1,5],[4,5]];q=np.array([[.1,.1,.1,.1,.1,.5],[.05,.05,.05,.05,.3,.5]])
  c=np.array([[r.count(k) for k in range(6)] for r in rl]);a=L.item_losses(q,c);b=L.M.per_item_losses(q,rl)
  for k in ['rps','ce','tvd']:np.testing.assert_allclose(a[k],b[k],atol=1e-14)
 def test_clusters(self):
  t=np.repeat(np.arange(25),4);seen=[]
  for f in folds(t,88):
   self.assertEqual(np.sum(np.isin(t,f)),20);seen.extend(f)
  self.assertEqual(sorted(seen),list(range(25)))
 def test_fit_excludes_test_labels(self):
  t=np.repeat(np.arange(5),4);x=np.arange(20)[:,None];y=x[:,0]*.01;tr=np.arange(16);te=np.arange(16,20)
  a=ridge(x,y,tr,te,1,t);y[te]=100;np.testing.assert_array_equal(a,ridge(x,y,tr,te,1,t))
 def test_selection_ratio(self):
  t=np.repeat(np.arange(2),2);loss=np.array([0.,0.,1.,1.]);m=np.array([[1,1,0,0]]);ix=np.array([[0,1],[1,1],[0,0]])
  a,b=risk(loss,m,t,ix);self.assertEqual(a,0);self.assertTrue(np.isnan(b[1]));self.assertEqual(b[2],0)
 def test_nested_cutoff_excludes_outer_labels(self):
  t=np.repeat(np.arange(25),4);rng=np.random.default_rng(13);x=rng.uniform(size=(100,2));y=x[:,0]+rng.normal(0,.1,100);ids=list(map(str,range(100)))
  a,am,_=nested(x,y,t,ids,repeats=1);te=np.isin(t,folds(t,88)[0]);changed=y.copy();changed[te]+=100
  b,bm,_=nested(x,changed,t,ids,repeats=1)
  np.testing.assert_array_equal(a[:,te],b[:,te]);np.testing.assert_array_equal(am[:,:,te],bm[:,:,te])
 def test_pairwise_ranking_target(self):
  tasks=np.array(['a','a','b','b']);q=np.eye(6)[[0,5,0,5]];h=np.array([0.,5.,5.,0.])
  np.testing.assert_array_equal(ranking_error(q,h,tasks),[0,0,1,1])
  np.testing.assert_array_equal(ranking_error(np.ones((4,6))/6,h,tasks),[.5,.5,.5,.5])
  np.testing.assert_array_equal(ranking_error(np.ones((4,6))/6,np.zeros(4),tasks),[0,0,0,0])
 def test_nested_signal(self):
  t=np.repeat(np.arange(25),4);x=np.random.default_rng(1).uniform(size=(100,1));y=x[:,0];ids=list(map(str,range(100)))
  p,m,_=nested(x,y,t,ids,repeats=1);self.assertGreater(float(corr(p[0],y)),.99);self.assertLess((m[4,0]*y).sum()/m[4,0].sum(),y.mean());np.testing.assert_array_equal(m[9],np.ones((1,100)))
if __name__=='__main__':unittest.main()
