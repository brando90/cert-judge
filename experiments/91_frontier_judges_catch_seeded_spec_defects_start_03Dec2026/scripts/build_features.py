#!/usr/bin/env python3
"""12-03-2026: reference-free spec features using Lean's actual syntax tree."""
import json,subprocess,sys
from pathlib import Path
E=Path(__file__).resolve().parents[1];E90=next(E.parent.glob('90_*'));sys.path.insert(0,str(E90/'scripts'));import build_bank as B
rows=[r for r in json.loads((E90/'results/defect_manifest.json').read_text())['items'] if r['admitted']]
out=E/'runtime/ast';out.mkdir(parents=True,exist_ok=True);records={};paths=[];lookup={}
for r in rows:
 text=(E90/r['path']).read_text();ds=B.L.decls(text);spec='import Mathlib\n\n'+'\n\n'.join(text[d.kw_start:B.L.trim_end(text,d.end)] for d in ds if d.is_theorem or B.L.type_text(text,d)=='Prop')+'\n'
 # Include contradictory spec axioms, which the conservative legacy declaration helper does not enumerate.
 spec+='\n'.join(line for line in text.splitlines() if line.startswith('axiom '))+'\n'
 f=out/(r['id']+'.lean');f.write_text(spec);paths.append(str(f));lookup[str(f)]=r['id'];records[r['id']]={'candidate_sha256':r['sha256'],'spec_text':spec,'spec_characters':len(spec)}
proc=subprocess.run([str(B.LEAN),'--run',str(E/'scripts/SpecDepth.lean'),*paths],env=B.ENV,capture_output=True,text=True,timeout=600)
(E/'results/ast_parser_12-03-2026.log').write_text(proc.stdout+proc.stderr)
for line in proc.stdout.splitlines():
 try:r=json.loads(line)
 except ValueError:continue
 if r.get('path') in lookup:records[lookup[r['path']]].update({k:v for k,v in r.items() if k!='path'})
for r in records.values():r.setdefault('depth',None)
(E/'results/features.json').write_text(json.dumps({'date':'12-03-2026','tool':'Lean 4.22.0 Parser.testParseFile; Mathlib v4.22.0 syntax environment; no elaboration or gold input','returncode':proc.returncode,'items':records},indent=2)+'\n')
print('AST depths',sum(r['depth'] is not None for r in records.values()),'/',len(records))
