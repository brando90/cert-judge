"""12-03-2026 Audit report values against frozen-analysis and accounting artifacts."""
import json,re,hashlib,collections,datetime
from pathlib import Path
from report88 import f
E=Path(__file__).resolve().parents[1]
s=json.loads((E/'results/scored/summary.json').read_text());report=(E/'results.md').read_text();refs=set()
def walk(x):
 if isinstance(x,dict):
  if all(k in x for k in ['mean','lo','hi']):refs.add(f(x))
  for v in x.values():walk(v)
 elif isinstance(x,list):
  for v in x:walk(v)
walk(s)
cells=re.findall(r'-?\d+\.\d{5} \[-?\d+\.\d{5}, -?\d+\.\d{5}\]',report)
assert cells and all(v in refs for v in cells)
u=json.loads((E/'results/usage.json').read_text());cost=collections.defaultdict(float)
for name in ['gateway_probes.json','sol_ledger.json']:
 for r in json.loads((E/'results'/name).read_text()):cost[r['model']]+=r['budget_charge_usd']
for model,r in u.items():
 assert abs(r['paid_usd']-cost[model])<1e-9
 values=[model,r['attempts'],r['usage_receipts']]+[r[k] if r['usage_receipts'] else 'unavailable' for k in ['input_tokens','output_tokens','cached_input_tokens','cache_write_input_tokens']]+[f"{r['paid_usd']:.6f}"]
 assert '| '+' | '.join(map(str,values))+' |' in report
assert len(s['planned_hypotheses'])==42
for h in s['planned_hypotheses']:
 assert '| '+' | '.join(map(str,[h['pool'],h['model'],h['predictor'],h['evaluated'],f"{h['p_holm']:.6g}",h['verdict']]))+' |' in report
fr=json.loads((E/'results/freeze.json').read_text())
for rel,sha in fr['sha256'].items():assert hashlib.sha256((E/rel).read_bytes()).hexdigest()==sha,rel
assert hashlib.sha256((E/'scripts/analyze88.py').read_bytes()).hexdigest()==fr['analysis_script_sha256']['analyze88.py']
out={'date':datetime.datetime.now().astimezone().isoformat(),'status':'PASS','formatted_interval_occurrences_matched_to_summary':len(cells),'planned_verdict_rows_checked':42,'model_accounting_rows_checked':len(u),'frozen_input_hashes_checked':len(fr['sha256']),'analysis_code_matches_pre_scoring_hash':True,'scope':'Artifact value audit, not independent statistical or model-reviewer QA.'}
(E/'results/report_value_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
