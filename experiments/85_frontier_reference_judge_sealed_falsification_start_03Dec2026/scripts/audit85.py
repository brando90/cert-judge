"""12-03-2026 local artifact/table/credential audit; never prints credential contents."""
import collections,csv,json,re
from pathlib import Path
from render85 import ci,fmt
E=Path(__file__).resolve().parents[1]
def run():
 secrets=[]
 for name in ['claude_su_oauth_token.txt','stanford_stair_bm_gateway_key.txt']:
  p=Path.home()/'keys'/name
  if p.exists():secrets.append(p.read_bytes().strip())
 exact=[];pattern=[];n=0
 for p in E.rglob('*'):
  if not p.is_file() or '__pycache__' in str(p):continue
  b=p.read_bytes();n+=1
  if any(s and s in b for s in secrets):exact.append(str(p.relative_to(E)))
  if re.search(rb'(?:sk-ant-[A-Za-z0-9_-]{20,}|sk-proj-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9_-]{30,})',b):pattern.append(str(p.relative_to(E)))
 assert not exact and not pattern,{'exact_paths':exact,'pattern_paths':pattern}
 d=json.loads((E/'results/analysis.json').read_text());text=(E/'results.md').read_text();actual=collections.Counter(text.splitlines());expected=collections.Counter()
 for name,f in d['frames'].items():
  for k,r in f['methods'].items():
   expected['| '+k+' | '+' | '.join(ci(r[m]) for m in ['rps','ce','tvd','spearman','pearson'])+' |']+=1
   expected['| '+k+' | '+' | '.join(ci(r['d'+m]) for m in ['rps','ce','tvd'])+' |']+=1
  for k,r in f['frontier_minus_simple'].items():expected['| '+k+' | '+' | '.join(ci(r['d'+m]) for m in ['rps','ce','tvd'])+' |']+=1
 for row,nrow in expected.items():assert actual[row]>=nrow,row
 for k,v in d['frames']['sealed_N_live']['decisions'].items():assert k+' '+v['holm_corrected'] in text
 # Only anonymized histograms are numerical outcome inputs; no roster columns enter them.
 native=next(E.parents[1].glob('experiments/72_*/results/ratings_item_hist_N_live.csv'))
 old=next(E.parents[2].glob('trustworthy-theorem-judges/experiments/28_*/data_11-26-2026/human_ratings_old_11-26-2026.csv'))
 for p in [native,old]:
  columns=next(csv.reader(p.open()));assert 'rater_name' not in columns and 'rater_id' not in columns
 result={'date':'12-03-2026','status':'PASS','files_scanned':n,'credential_matches':0,'score_table_rows_checked':sum(expected.values()),'outcome_input_roster_columns':False,'private_name_scope':'No roster is imported or copied; histogram-only outcome inputs. No claim of exhaustive semantic name detection.'}
 (E/'results/artifact_audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':run()
