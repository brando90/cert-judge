"""12-03-2026 Synthetic quota admission checks; no model or label calls."""
import meter88 as m,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
class Meter(unittest.TestCase):
 def run_guard(self,raw,lane='claude'):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'logs').mkdir()
   with patch.object(m,'E',root),patch.object(m.subprocess,'run',return_value=SimpleNamespace(stdout=raw,stderr='',returncode=0)):
    return m.preflight(lane,'claude-opus-5-5',{},d,'synthetic')[0]
 def native(self,weekly=None,overage=False):
  info={'status':'allowed','isUsingOverage':overage,'overageStatus':'rejected','rateLimitType':'five_hour','unifiedWindows':{'five_hour':{'utilization':.1}}}
  if weekly is not None:info.update(rateLimitType='seven_day',utilization=weekly)
  return '\n'.join(map(json.dumps,[{'type':'rate_limit_event','rate_limit_info':info},{'type':'result','result':'OK'}]))
 def test_unknown_weekly_native_exception(self):self.assertTrue(self.run_guard(self.native()))
 def test_weekly_below(self):self.assertTrue(self.run_guard(self.native(.79)))
 def test_weekly_ceiling(self):self.assertFalse(self.run_guard(self.native(.8)))
 def test_overage(self):self.assertFalse(self.run_guard(self.native(.1,True)))
 def test_missing(self):self.assertFalse(self.run_guard(''))
 def test_agy(self):
  for remaining,expected in [(21,True),(20,False),(0,False)]:
   raw=f'Claude and GPT models\tWeekly Limit Remaining\t{remaining}%\t\nClaude and GPT models\tFive Hour Limit Remaining\t50%\t'
   self.assertEqual(self.run_guard(raw,'agy'),expected)
if __name__=='__main__':unittest.main()
