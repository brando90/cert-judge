"""12-03-2026 Freeze inference and feature evidence before outcome scoring."""
from pathlib import Path
import json,hashlib,datetime,subprocess
E=Path(__file__).resolve().parents[1]
p=E/'results/freeze.json'
assert not p.exists(),'Existing freeze is immutable; use separately documented amendment for new evidence.'
files=sorted((E/'results/cache').glob('*.json'))+sorted((E/'logs').glob('*.json'))+[E/'results/requests.jsonl',E/'results/structural_features.csv',E/'results/feature_inventory.json',E/'results/selected_lanes.json',E/'results/input_sources.json']
files += [f for f in (E/'results').glob('*.json') if f not in files and f.name not in {'freeze.json','usage.json'}]
p.write_text(json.dumps({'date':datetime.datetime.now().astimezone().isoformat(),'git_commit_before_scoring':subprocess.check_output(['git','rev-parse','HEAD'],cwd=E,text=True).strip(),'analysis_script_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((E/'scripts').glob('*.py'))},'sha256':{str(f.relative_to(E)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}},indent=2)+'\n')
print('Frozen',len(files),'files',hashlib.sha256(p.read_bytes()).hexdigest())
