"""12-03-2026 E87 publication check against verified numerical outputs."""
import hashlib,json,re,subprocess,sys
from pathlib import Path
from evidence87 import E,stamp,dump

def main():
 a=json.loads((E/'results/analysis.json').read_text());p=json.loads((E/'results/pool_audit.json').read_text());allowed=set()
 def visit(x):
  if isinstance(x,dict):
   for v in x.values():visit(v)
  elif isinstance(x,list):
   if len(x)==3 and all(isinstance(v,(int,float)) for v in x):allowed.add(tuple(format(v,'.5f') for v in x))
   for v in x:visit(v)
 visit(a);visit(p)
 before=(E/'results.md').read_text();matches=re.findall(r'(-?\d+\.\d{5}) \[(-?\d+\.\d{5}), (-?\d+\.\d{5})\]',before)
 assert len(matches)>=3*sum(len(t) for t in a['tables'].values()),len(matches)
 assert all(t in allowed for t in matches),'A displayed score/interval is absent from verified outputs'
 assert '**H1: '+a['H1']+'. H2: '+a['H2']+'.**' in before
 for key in ['selection','power']:assert json.dumps(a[key],indent=2) in before
 for block in re.findall(r'```json\n(.*?)\n```',before,re.S):json.loads(block)
 for target in re.findall(r'\]\(([^)]+)\)',before):
  if '://' not in target:assert (E/target.split('#')[0]).exists(),target
 subprocess.run([sys.executable,str(E/'scripts/report87.py')],check=True)
 after=(E/'results.md').read_text();normalize=lambda x:re.sub(r'As of [^\n]+','As of <timestamp>',x)
 assert normalize(before)==normalize(after),'Report re-render changed content beyond timestamp'
 dump(E/'results/report_verification.json',{'date':'12-03-2026','as_of':stamp(),'displayed_score_interval_triples_checked':len(matches),'all_intervals_match_verified_outputs':True,'literal_verdicts_match':True,'embedded_JSON_valid':True,'local_links_exist':True,'report_rerender_stable_except_timestamp':True,'results_md_sha256':hashlib.sha256(after.encode()).hexdigest()})
 print('Report verified:',len(matches),'displayed score/interval triples; stable re-render; links and verdicts valid')
if __name__=='__main__':main()
