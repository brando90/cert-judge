"""12-03-2026 Bounded included-plan recovery schedule; never scores outcomes."""
import os,time,subprocess,datetime,signal,json
from run88 import call
from pathlib import Path
E=Path(__file__).resolve().parents[1];status=E.parents[3]/'STATUS_E88.txt'
def log(x):
 line=datetime.datetime.now().astimezone().isoformat()+' '+x;print(line,flush=True)
 with status.open('a') as f:f.write(line+'\n')
def alive(pid):
 try:
  os.kill(pid,0);return Path(f'/proc/{pid}/stat').read_text().split()[2]!='Z'
 except (ProcessLookupError,FileNotFoundError):return False
run=E/'scripts/run88.py';deadline=datetime.datetime.fromisoformat('2026-12-03T14:10:42-08:00').timestamp()
# Original driver owns Astra cache. Wait for it to finish before the bounded retry.
for _ in range(340):
 if not alive(4139364) or time.time()>deadline:break
 time.sleep(60)
if time.time()<deadline and sum(json.loads(f.read_text()).get('model')=='gpt-6-astra' and json.loads(f.read_text()).get('status')=='ok' for f in (E/'results/cache').glob('*.json'))<875:
 log('Astra first pass ended; retry missing samples, three workers, existing four-attempt ceiling.')
 with (E/'logs/astra_retry.log').open('w') as f:
  p=subprocess.Popen(['python3','-u',str(run),'--run','--model','gpt-6-astra','--workers','3'],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
  try:p.wait(timeout=max(1,deadline-time.time()))
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGTERM);p.wait()
# Probe availability before consuming remaining sample retry attempts.
for hhmm in ['12:55','13:05','13:30','14:00']:
 target=datetime.datetime.fromisoformat('2026-12-03T'+hhmm+':00-08:00').timestamp()
 for _ in range(340):
  if time.time()>=target or time.time()>deadline:break
  time.sleep(min(60,target-time.time()))
 if time.time()>deadline:break
 chosen=None
 for lane in ['agy']: # Stanford is exhausted until 17:40, beyond this experiment.
  r=call(lane,'claude-opus-5-5','Reply with only OK. Do not use tools.','reset_probe_'+hhmm.replace(':','')+'_'+lane,120)
  log('Opus availability probe '+hhmm+' '+lane+' '+r['status'])
  if r['status']=='ok' and r['text'].strip().upper().startswith('OK'):chosen=lane;break
 if chosen is None:continue
 log('Resuming Opus high through '+chosen+' included plan after verified reset.')
 with (E/'logs/opus_after_reset.log').open('a') as f:
  p=subprocess.Popen(['python3','-u',str(run),'--run','--model','claude-opus-5-5','--lane',chosen,'--workers','8'],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
  try:p.wait(timeout=max(1,deadline-time.time()))
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGTERM);p.wait()
 # Continue the bounded schedule if a recovered lane runs out before completion.
 complete=sum(json.loads(f.read_text()).get('model')=='claude-opus-5-5' and json.loads(f.read_text()).get('status')=='ok' for f in (E/'results/cache').glob('*.json'))
 log('Opus successful samples after resume: '+str(complete)+'/875')
 if complete==875:break
log('Bounded recovery scheduler ended; all scored inputs still require freeze88.py.')
