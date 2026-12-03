#!/usr/bin/env python3
"""12-03-2026 pre-publication uniform trailing-space cleanup; revalidate changed candidates."""
import concurrent.futures,json
import build_bank as B
E=B.E
assert not (E/'results/FROZEN.json').exists()
bank=json.loads((E/'results/defect_manifest.json').read_text())
def fix(r):
 if not r['admitted']:return r
 p=E/r['path'];s=p.read_text();n='\n'.join(x.rstrip() for x in s.splitlines()).strip()+'\n'
 if n!=s:
  p.write_text(n);c=B.compile_check(p,60);assert c['ok'],r['id'];r['checks'].append(c);r['sha256']=B.sha(n)
 return r
with concurrent.futures.ThreadPoolExecutor(4) as ex:bank['items']=list(ex.map(fix,bank['items']))
for t in sorted(set(r['task'] for r in bank['items'])):
 (E/'items'/t/'ledger.json').write_text(json.dumps([r for r in bank['items'] if r['task']==t],indent=2)+'\n')
(E/'results/defect_manifest.json').write_text(json.dumps(bank,indent=2)+'\n')
print('uniform whitespace validated',bank['admitted'],flush=True)
