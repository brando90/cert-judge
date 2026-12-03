"""12-03-2026 bounded scheduling after existing queue: HTTP429 recovery then Carbon16."""
import subprocess,time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1];deadline=datetime(2026,12,3,13,35,tzinfo=ZoneInfo('America/Los_Angeles')).timestamp()
def log(s):print(datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),s,flush=True)
def active(script,ref=None):
 for p in Path('/proc').iterdir():
  if not p.name.isdigit():continue
  try:
   cmd=(p/'cmdline').read_bytes().split(b'\0')
   if len(cmd)>2 and b'python3' in cmd[0] and any(x.endswith(('/'+script).encode()) or x==script.encode() for x in cmd) and (ref is None or ref.encode() in cmd):return True
  except (FileNotFoundError,PermissionError,ProcessLookupError):pass
 return False
def run(script,args,name):
 with (E/'logs'/name).open('w') as f:
  try:r=subprocess.run(['python3',str(E/'scripts'/script),*args],stdout=f,stderr=subprocess.STDOUT,timeout=max(1,deadline-time.time()));log(script+' exit='+str(r.returncode))
  except subprocess.TimeoutExpired:log(script+' deadline')
log('WAIT existing queue')
while active('queue85.py') and time.time()<deadline:time.sleep(5)
if time.time()<deadline:run('recover85.py',[],'inference_astra_recovery_12-03-2026.log')
(E/'STOP_R3').write_text('12-03-2026 graceful pause before sixteen-worker restart\n');log('WAIT Carbon in-flight')
while active('infer85.py','R3') and time.time()<deadline:time.sleep(5)
if time.time()<deadline:
 (E/'STOP_R3').unlink(missing_ok=True);run('infer85.py',['--run','--requests','all_requests.jsonl','--refs','R3','--workers','16'],'inference_carbon_final_12-03-2026.log')
log('DONE')
