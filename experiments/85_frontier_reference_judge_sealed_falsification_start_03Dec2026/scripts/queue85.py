"""12-03-2026 bounded queue: finish Astra in-flight, gateway Opus, then resume Astra."""
import os,subprocess,time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
E=Path(__file__).resolve().parents[1];deadline=datetime(2026,12,3,14,40,tzinfo=ZoneInfo('America/Los_Angeles')).timestamp()
def log(s):print(datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),s,flush=True)
def active_astra():
 for p in Path('/proc').iterdir():
  if not p.name.isdigit():continue
  try:
   cmd=(p/'cmdline').read_bytes().split(b'\0')
   if len(cmd)>2 and b'python3' in cmd[0] and any(b'infer85.py' in x for x in cmd) and b'R1' in cmd:return True
  except (FileNotFoundError,PermissionError,ProcessLookupError):pass
 return False
log('waiting for graceful Astra pause')
while active_astra() and time.time()<deadline:time.sleep(5)
for script,args,name in [('gateway85.py',['--ref','R2'],'inference_opus_gateway_12-03-2026.log'),('infer85.py',['--run','--requests','all_requests.jsonl','--refs','R1'],'inference_astra_final_12-03-2026.log')]:
 if time.time()>=deadline:break
 if script=='infer85.py':(E/'STOP_R1').unlink(missing_ok=True)
 log('START '+script)
 with (E/'logs'/name).open('w') as f:
  try:r=subprocess.run(['python3',str(E/'scripts'/script),*args],stdout=f,stderr=subprocess.STDOUT,timeout=max(1,deadline-time.time()));log('END '+script+' exit='+str(r.returncode))
  except subprocess.TimeoutExpired:log('HARD DEADLINE');break
log('DONE queue')
