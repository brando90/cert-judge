"""12-02-2026: independent metric and resampling checks."""
import importlib.util, pathlib, sys, unittest
import numpy as np
from scipy.stats import spearmanr, pearsonr
S=pathlib.Path(__file__).resolve().parents[1]/'scripts/run81.py'
spec=importlib.util.spec_from_file_location('run81',S);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class TestMetrics(unittest.TestCase):
    def test_ties_missing_and_constant(self):
        x=np.array([[1,1,2,3,np.nan],[3,2,1,1,0],[1,1,1,1,1]],float); y=np.array([0,2,2,3,4])
        v=m.corr(x,y)
        for i in range(2):
            keep=np.isfinite(x[i]);self.assertAlmostEqual(v[i],spearmanr(x[i,keep],y[keep]).statistic)
        self.assertTrue(np.isnan(v[2]))
    def test_scalar_pearson(self):
        x=np.array([1,3,3,7]);y=np.array([2,4,1,6]);self.assertAlmostEqual(float(m.corr(x,y,False)),pearsonr(x,y).statistic)
    def test_individual_rps(self):
        p=np.array([[.1,.2,.1,.3,.1,.2]]);c=np.array([[1,0,1,0,0,2]])
        vals=[]
        for k in [0,2,5,5]: vals.append(np.mean((np.cumsum(p[0])[:5]-(np.arange(5)>=k))**2))
        self.assertAlmostEqual(m.losses(p,c)[0,0],np.mean(vals))
        np.testing.assert_allclose(m.losses(p,c)[0],[m.M.rps_item(p[0],[0,2,5,5]),m.M.ce_item(p[0],[0,2,5,5]),m.M.tvd_item(p[0],[0,2,5,5])])
    def test_point_masses(self):
        p=np.eye(6)[[0,5]];c=np.eye(6)[[0,0]]
        np.testing.assert_allclose(m.losses(p,c)[:,0],[0,1]);np.testing.assert_allclose(m.losses(p,c)[:,2],[0,1])
    def test_task_weight_and_paired_identity(self):
        v=np.array([[1.,2],[3,4],[9,10]]);tasks=['a','a','b']
        np.testing.assert_allclose(m.task_means(v,tasks),[[2,3],[9,10]])
        self.assertTrue(np.all(m.task_means(v-v,tasks)==0))
    def test_clusters(self):
        ix=m.boot_indices(['a','a','b','b'],seed=8)
        self.assertEqual(len(ix),10000)
        for row in ix[:50]:self.assertEqual(sum(row==0),sum(row==1));self.assertEqual(sum(row==2),sum(row==3))
    def test_padded_bootstrap_parity(self):
        tasks=['a','a','b','c','c'];x=np.array([0,1,2,2,3]);y=np.array([1,0,3,1,2])
        actual=m.boot_corr(x,y,tasks);inds=m.boot_indices(tasks)
        for b in range(20):
            ix=inds[b];np.testing.assert_allclose(actual[b],[spearmanr(x[ix],y[ix]).statistic,pearsonr(x[ix],y[ix]).statistic],equal_nan=True,atol=1e-14)
    def test_canonical_human_targets(self):
        import json
        data=json.loads((S.parents[1]/'data/historical.json').read_text())
        self.assertEqual(len(data['items']),75)
        for row in data['items']:self.assertAlmostEqual(np.mean(row['ratings'])/5,row['target_expert'])
    def test_json_scalars(self):
        self.assertEqual(m.clean(np.asarray(.5)),.5)
        self.assertIsNone(m.clean(np.asarray(float('nan'))))
if __name__=='__main__':unittest.main()
