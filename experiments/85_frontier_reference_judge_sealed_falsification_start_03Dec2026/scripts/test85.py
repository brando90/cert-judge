"""12-03-2026 synthetic-only scorer/parser/decision checks; no human outcomes."""
import unittest,json
from types import SimpleNamespace
import numpy as np
import analyze85 as X
from infer85 import parse
class Checks(unittest.TestCase):
 def test_loss_parity(self):self.assertLess(max(X.A.self_test().values()),1e-12)
 def test_parser(self):
  d={'final_score_0_5':3,'score_distribution':{str(k):1/6 for k in range(6)}}
  self.assertAlmostEqual(sum(parse(json.dumps(d))['probs']),1)
  for bad in [float('nan'),float('inf'),-.1]:
   z=json.loads(json.dumps(d));z['score_distribution']['0']=bad
   with self.assertRaises(ValueError):parse(json.dumps(z))
  d['final_score_0_5']=3.8
  with self.assertRaises(ValueError):parse(json.dumps(d))
 def test_controls(self):
  d=SimpleNamespace(ids=['a','b','c','d'],tasks=['t1','t1','t2','t2'],rl=[[0,1],[5,5,5],[2],[3,4,5]])
  S=X.A.Scored(d,np.arange(4));p=X.A.c1_perms(S,100,851)
  self.assertTrue(np.all(S.tix[p]==S.tix))
  P=X.A.c3_dists(S,100,853)
  for t in range(2):
   ii=S.tix==t;rebuild=(P[:,ii]*S.ncount[ii][None,:,None]).sum(1)
   np.testing.assert_allclose(rebuild,np.broadcast_to(S.counts[ii].sum(0),rebuild.shape))
  f=np.tile(np.ones(6)/6,(4,1));z=X.A.item_losses(f[None],S.P[p])['rps'].mean(1)
  np.testing.assert_allclose(z,np.full(100,X.A.item_losses(f,S.P)['rps'].mean()))
 def test_holm(self):self.assertEqual(X.A.holm({'a':.01,'b':.03,'c':.9}),{'a':.03,'b':.06,'c':.9})
 def test_decisions(self):
  r={'drps':{'mean':-.1,'lo':-.2,'hi':-.01,'bootstrap_tail_p':.01},'dce':{'mean':-.1,'bootstrap_tail_p':.01},'dtvd':{'mean':-.1,'bootstrap_tail_p':.01},'controls':{k:{'rps':{'p_one_sided':.01,'obs_below_p05':True}} for k in ['C1_within_task_label_shuffle','C3_permuted_rater']}}
  self.assertEqual(X.decide(r),'SUPPORTED');self.assertEqual(X.decide(r,{'rps':.06,'C1':.01,'C3':.01}),'INCONCLUSIVE')
  r['dce']['mean']=.1;self.assertEqual(X.decide(r),'NOT SUPPORTED')
  r['drps']['hi']=.1;self.assertEqual(X.decide(r),'INCONCLUSIVE')
  r['drps']['lo']=.01;self.assertEqual(X.decide(r),'REFUTED');self.assertEqual(X.decide(None),'INCONCLUSIVE')
 def test_training_exclusion(self):
  from unittest.mock import patch
  data=SimpleNamespace(ids=['a','b','c','d'],tasks=['t1','t1','t2','t2'],rl=[[0],[1],[4],[5]],n=4)
  seen=[]
  def fit(scores,labels):
   seen.append(list(labels));return lambda x:np.tile(np.ones(6)/6,(len(x),1))
  q=np.array([[1,0,0,0,0,0],[0,1,0,0,0,0],[0,0,0,0,1,0],[0,0,0,0,0,1]],dtype=float)
  with patch.object(X,'load_q',return_value=({'R1:raw':q},{})),patch.object(X,'historical',return_value={}),patch.object(X,'simple',return_value=np.arange(4)/4),patch.object(X.M,'fit_ce_ordinal',side_effect=fit):
   P,_,fits=X.predict(data,loto=True)
  self.assertEqual(seen,[[[4],[5]],[[4],[5]],[[0],[1]],[[0],[1]]])
  self.assertTrue(all(f['fold'] not in f['train_tasks'] for f in fits))
 def test_control_decision_integration(self):
  # Synthetic tasks with perfect between-task prediction but no file discrimination.
  data=SimpleNamespace(ids=[str(i) for i in range(12)],tasks=[f't{i//3}' for i in range(12)],rl=[[i//3] for i in range(12)])
  S=X.A.Scored(data,np.arange(12));F=S.P*.99+.01/6;Fc=np.tile(np.ones(6)/6,(12,1));N=X.A.Nulls(S)
  r,_=X.report(F,Fc,S,N)
  self.assertLess(r['drps']['hi'],0)
  self.assertEqual(r['controls']['C1_within_task_label_shuffle']['rps']['p_one_sided'],1)
  self.assertEqual(X.decide(r),'NOT SUPPORTED')
  self.assertEqual(X.decide(r,{'rps':.001,'C1':1.,'C3':1.}),'NOT SUPPORTED')
 def test_oracle(self):
  p=np.asarray([[.2,.3,.1,.2,.1,.1]]);q=X.A.item_losses(p,p)
  self.assertEqual(q['tvd'][0],0);self.assertAlmostEqual(q['ce'][0],float(-(p*np.log(p)).sum()))
  for one in np.eye(6):
   a=X.A.item_losses(one[None],one[None]);self.assertAlmostEqual(a['rps'][0],0);self.assertAlmostEqual(a['ce'][0],0)
if __name__=='__main__':unittest.main()
