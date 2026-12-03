"""12-03-2026 verify every report table against the frozen JSON renderer, without writing it."""
import collections,hashlib,json
from pathlib import Path
from unittest.mock import patch
import render85 as R
E=Path(__file__).resolve().parents[1]
def run():
 d=json.loads((E/'results/analysis.json').read_text());manifest=d['freeze']['files'];p=E/'scripts/render85.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest['scripts/render85.py']
 captured=[]
 def capture(path,text,*args,**kwargs):
  assert path==E/'results.md';captured.append(text);return len(text)
 with patch.object(Path,'write_text',new=capture):R.render()
 assert len(captured)==1
 rows=lambda text:collections.Counter(l for l in text.splitlines() if l.startswith('|'))
 expected=rows(captured[0]);actual=rows((E/'results.md').read_text());assert expected==actual,{'missing':list((expected-actual))[:3],'extra':list((actual-expected))[:3]}
 assert (d['frames']['native_loto']['n_files'],d['frames']['native_loto']['n_tasks'],d['frames']['native_loto']['n_ratings'])==(100,25,316)
 assert (d['frames']['old_loto']['n_files'],d['frames']['old_loto']['n_tasks'],d['frames']['old_loto']['n_ratings'])==(75,25,195)
 assert len(d['freeze']['canceled_requests']['active_children'])==15
 assert d['freeze']['gateway_ledger']['spent_or_reserved_unknown_usd']<=25
 out={'date':'12-03-2026','status':'PASS','all_table_lines_checked':sum(expected.values()),'source':'committed frozen renderer plus results/analysis.json','scope':'All score, difference, correlation, control, multiplicity, agreement, usage and probe tables; independent of manual report edits, not an independent statistical implementation.'}
 (E/'results/full_report_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':run()
