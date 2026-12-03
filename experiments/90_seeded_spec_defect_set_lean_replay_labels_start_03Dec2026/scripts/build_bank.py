#!/usr/bin/env python3
"""12-03-2026 deterministic spec bank. Label checks never use judge forecasts."""
from pathlib import Path
import ast, hashlib, json, os, re, subprocess, sys, concurrent.futures, time
E=Path(__file__).resolve().parents[1]; R=E.parents[1]
sys.path.insert(0,str(next((R/'experiments').glob('42_*'))/'scripts'))
import lean_text as L
_original_decls=L.decls
def _decls_with_match_types(text, masked=None):
 ds=_original_decls(text,masked)
 for d in ds:
  if d.is_theorem and d.assign is None and d.header_end is not None:
   m=re.search(r':=\s*(?:by\b|sorry\b)',text[d.header_end:d.end])
   if m: d.assign=d.header_end+m.start(); d.header_end=d.assign
 return ds
L.decls=_decls_with_match_types
E42=next((R/'experiments').glob('42_*'))
LEAN=Path.home()/'.elan/toolchains/leanprover--lean4---v4.22.0/bin/lean'
PROJECT=Path('/lfs/skampere1/0/brando9/vb90_grading/lean_project')
_inputs=list((R.parent/'ttj-inputs/experiments').glob('09_*'))
PKT=(_inputs[0]/'rating_task_packet/main_rating_task') if _inputs else E/'sources'
ENV=os.environ.copy()
ENV['LEAN_PATH']=str(E/'runtime')+':'+':'.join(str(x) for x in (PROJECT/'.lake/packages').glob('*/.lake/build/lib/lean'))+':'+str(PROJECT/'.lake/build/lib/lean')

def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def edits(s,changes):
 for a,b,t in sorted(changes,reverse=True): s=s[:a]+t+s[b:]
 return s

def strip_comments(s):
 return edits(s,[(a,b,'\n'*s[a:b].count('\n')) for a,b,_ in L.comment_spans(s)])

def cleaned(s):
 s=strip_comments(s)
 # Drop all anonymous unit tests/commands uniformly, retaining definitions and theorem statements.
 mask=L.mask_lean_noncode(s); bounds=[m.start() for m in L._TOP_LEVEL_BOUNDARY_RE.finditer(mask)]
 changes=[]
 for m in re.finditer(r'(?m)^(?:example\b|#eval\b|#guard\b|#check\b|#reduce\b|#print\b|#guard_msgs\b)',mask):
  end=next((b for b in bounds if b>m.start()),len(s));changes.append((m.start(),end,''))
 s=edits(s,changes); changes=[]
 for d in L.decls(s):
  if d.is_theorem:
   if d.header_end is None: raise ValueError('unsupported theorem header '+d.name)
   changes.append((d.assign+2 if d.assign is not None else d.header_end,L.trim_end(s,d.end),' sorry' if d.assign is not None else ' := sorry'))
   changes.append((d.start,d.kw_start,''))
 s=edits(s,changes)
 return re.sub(r'\n\s*\n+', '\n\n', '\n'.join(x.rstrip() for x in s.splitlines())).strip()+'\n'

def normalized(s):
 # Theorem names normalized in every view; implementation names retained to preserve executable source.
 ds=L.decls(s); names={d.name:f'q{i:03d}' for i,d in enumerate(ds) if d.is_theorem or L.type_text(s,d)=='Prop'}
 # One lexical pass avoids cascading renames.
 if names:
  pat=re.compile(r'(?<![A-Za-z0-9_\x27])('+ '|'.join(re.escape(x) for x in sorted(names,key=len,reverse=True))+r')(?![A-Za-z0-9_\x27])')
  s=pat.sub(lambda m:names[m.group()],s)
 return '\n'.join(line.rstrip() for line in s.splitlines()).strip()+'\n'

def python_view(s):
 tree=ast.parse(s)
 class Clean(ast.NodeTransformer):
  def visit_FunctionDef(self,n):
   if n.name=='check':return None
   self.generic_visit(n)
   if n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):n.body.pop(0)
   return n
 tree=Clean().visit(tree)
 tree.body=[n for n in tree.body if not isinstance(n,ast.If) and not (isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str))]
 return ast.unparse(tree)+'\n'

def compile_check(path,timeout=100):
 start=time.time()
 try:
  p=subprocess.run([str(LEAN),str(path.resolve())],env=ENV,capture_output=True,text=True,timeout=timeout)
  out=p.stdout+p.stderr;rc=p.returncode
 except subprocess.TimeoutExpired as ex:out='TIMEOUT\n'+str(ex.stdout or '')+str(ex.stderr or '');rc=124
 log=path.with_suffix('.log');log.write_text(out)
 return {'tool':'Lean 4.22.0 / Mathlib v4.22.0','path':str(path.relative_to(E)),'sha256':sha(path.read_text()),'log':str(log.relative_to(E)),'returncode':rc,'seconds':round(time.time()-start,3),'ok':rc==0}

def wrap(s,kind):
 changes=[]
 for d in L.decls(s):
  if d.is_theorem:
   p=L.type_text(s,d)
   new={'C1a':f'¬ ¬ ({p})','C1b':f'True ∧ ({p})','C1c':f'¬ (False ∨ ¬ ({p}))','C1d':f'({p}) ∨ False','D2a':'True','D2b':f'([0] : List Nat).length + 1 = 0 → ({p})','D2c':f'({p}) ↔ ({p})'}[kind]
   changes.append((d.colon+1,d.header_end,' '+new+' '))
 return edits(s,changes)

def source_task(t):
 out=E/'sources'/t.name;out.mkdir(parents=True,exist_ok=True)
 if (out/'source_audit.json').exists(): return json.loads((out/'source_audit.json').read_text())
 raw=(t/'gold_lean/reference.lean').read_text() if (t/'gold_lean/reference.lean').exists() else (t/'reference.lean').read_text(); py=next((t/'python_source').glob('*.py')).read_text() if (t/'python_source').exists() else (t/'source.py').read_text()
 (out/'reference.lean').write_text(raw);(out/'source.py').write_text(py)
 clean=cleaned(raw);(out/'statements.lean').write_text(clean);(out/'python.txt').write_text(python_view(py))
 rec={'task':t.name,'raw_sha256':sha(raw),'python_sha256':sha(py),'original_check':compile_check(out/'reference.lean',120),'statement_check':compile_check(out/'statements.lean',60)}
 (out/'source_audit.json').write_text(json.dumps(rec,indent=2)+'\n');print(t.name,rec['original_check']['ok'],rec['statement_check']['ok'],flush=True)
 return rec

def main():
 if (E/'results/FROZEN.json').exists():raise SystemExit('frozen bank: construction prohibited')
 tasks=sorted(PKT.glob('task_*'))
 (E/'sources').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(4) as ex:records=list(ex.map(source_task,tasks))
 (E/'results'/'source_audit_12-03-2026.json').write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':main()
