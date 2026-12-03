"""12-03-2026 scan E87 artifacts without printing secret or roster values."""
import csv,json,re
from pathlib import Path
from evidence87 import E,TTJ,stamp,dump

def main():
 secrets=[]
 for name in ['stanford_stair_bm_gateway_key.txt','gemini_allen_key.txt']:
  p=Path.home()/'keys'/name
  if p.exists():
   v=p.read_text().strip()
   if len(v)>12:secrets.append(v)
 names=set()
 for p in next((TTJ/'experiments').glob('09_*')).joinpath('ratings').glob('*native_main*.csv'):
  for r in csv.DictReader(p.open()):
   n=r.get('rater_name','').strip()
   if len(n)>6:names.update([n,n.replace(' ','_')])
 patterns=[r'AIza[0-9A-Za-z_-]{30,}',r'sk-[A-Za-z0-9_-]{24,}',r'gh[pousr]_[A-Za-z0-9]{30,}',r'-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----',r'Bearer\s+[A-Za-z0-9._-]{20,}']
 failures=[];count=0
 for p in E.rglob('*'):
  if not p.is_file() or p.suffix in ['.pyc','.pdf','.png'] or '__pycache__' in p.parts:continue
  try:s=p.read_text()
  except (UnicodeError,OSError):continue
  count+=1;kinds=[]
  if any(v in s for v in secrets):kinds.append('exact credential')
  if any(re.search(pat,s) for pat in patterns):kinds.append('credential pattern')
  if any(n.casefold() in s.casefold() for n in names):kinds.append('roster full name')
  if kinds:failures.append({'file':str(p.relative_to(E)),'classes':kinds})
 assert not failures,failures
 dump(E/'results/privacy_check.json',{'date':'12-03-2026','as_of':stamp(),'text_files_checked':count,'exact_provider_keys_checked':len(secrets),'credential_pattern_classes':len(patterns),'roster_name_values_kept_private':True,'findings':[]})
 print('Privacy scan passed:',count,'text files; no credential or roster value printed')
if __name__=='__main__':main()
