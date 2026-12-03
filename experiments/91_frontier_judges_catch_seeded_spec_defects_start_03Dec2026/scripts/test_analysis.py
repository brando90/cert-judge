"""12-03-2026 invariant tests: strong always-defective baseline must fail AUROC/control screen."""
import unittest
import analyze as A
class Tests(unittest.TestCase):
 def setUp(self):
  self.rows=[]
  for t in range(25):
   for family,number,label in [('C0',1,0),('C1',4,0),('D3',3,1)]:
    for k in range(number):self.rows.append({'id':f'{t}_{family}_{k}','task':str(t),'family':family,'level':k+1 if family!='C0' else 0,'label':label})
 def test_always_defective_fails(self):
  ps={r['id']:1 for r in self.rows};x=A.evaluate(self.rows,ps,.375)
  self.assertEqual(x['verdict'],'NOT CERTIFIED');self.assertEqual(x['families']['D3']['auc']['observed']['value'],.5)
 def test_oracle_does_not_certify_missing_families(self):
  ps={r['id']:r['label'] for r in self.rows};x=A.evaluate(self.rows,ps,.375)
  self.assertEqual(x['families']['D3']['verdict'],'CERTIFIED');self.assertEqual(x['verdict'],'INCONCLUSIVE')
 def test_missing_not_silently_removed(self):
  x=A.evaluate(self.rows,{},.375)
  self.assertEqual(x['observed'],0);self.assertEqual(x['verdict'],'INCONCLUSIVE');self.assertEqual(x['families']['D3']['rate']['missing'],75)
 def test_auroc_reverse(self):
  ps={r['id']:1-r['label'] for r in self.rows};self.assertEqual(A.auc(self.rows,ps)['observed']['value'],0)
if __name__=='__main__':unittest.main()
