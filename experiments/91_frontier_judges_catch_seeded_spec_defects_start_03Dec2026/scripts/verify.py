#!/usr/bin/env python3
"""12-03-2026: input continuity, prompt isolation, parser and score reproduction checks."""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
E=Path(__file__).resolve().parents[1];E90=next(E.parent.glob('90_*'))
sys.path.insert(0,str(E90/'scripts'))
import build_bank as B
import make_items as M
import run_judges as J

def main():
 a=argparse.ArgumentParser();a.add_argument('--reproduce',action='store_true');args=a.parse_args()
 manifest=json.loads((E90/'results/defect_manifest.json').read_text());rows=manifest['items'];admitted=[r for r in rows if r['admitted']]
 assert len(rows)==525 and len(set(r['id'] for r in rows))==525
 expected={(r['id'],r['mode']):r['prompt_sha256'] for r in json.loads((E/'results/requests.json').read_text())}
 for r in admitted:
  s=(E90/r['path']).read_text();source=(E90/'sources'/r['task']/'statements.lean').read_text()
  assert B.sha(s)==r['sha256'];assert not B.L.comment_spans(s)
  assert M.data_defs(s)==M.data_defs(B.normalized(source)),('normalized implementation changed',r['id'])
  props={d.name for d in B.L.decls(source) if B.L.type_text(source,d)=='Prop'}
  for body in M.data_defs(source).values():
   assert not any(re.search(r'(?<![\w\x27])'+re.escape(name)+r'(?![\w\x27])',body) for name in props),'spec helper used by implementation'
  for mode in ['M1','M2']:
   p=J.prompt(r,mode)
   assert B.sha(p)==expected[(r['id'],mode)],'prompt differs from pre-call committed request hash'
   assert r['id'] not in p and 'FSC' not in p and 'score_distribution' not in p
   assert ('Gold specification:' in p)==(mode=='M2')
  if r['family']=='D4':assert not B.L.decls(s) or not any(d.is_theorem or B.L.type_text(s,d)=='Prop' for d in B.L.decls(s))
 for f in (E/'forecasts').glob('*.json'):
  rec=json.loads(f.read_text());row=next(r for r in admitted if r['id']==rec['id']);assert rec['prompt_sha256']==B.sha(J.prompt(row,rec['mode']));assert len(rec['attempts'])<=2
  if rec['status']=='ok':assert J.parse(rec['attempts'][-1]['raw_response'])==rec['parsed']
 if args.reproduce:
  subprocess.run([sys.executable,str(E/'scripts/analyze.py'),'--output','results/reproduction.json'],check=True)
  assert json.loads((E/'results/analysis.json').read_text())==json.loads((E/'results/reproduction.json').read_text())
 print(json.dumps({'date':'12-03-2026','declared_slots':len(rows),'admitted':len(admitted),'input_hashes':'PASS','implementation_continuity':'PASS','prompt_isolation':'PASS','forecast_reparse':'PASS','reproduction':bool(args.reproduce)}))
if __name__=='__main__':main()
