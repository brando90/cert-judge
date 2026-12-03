"""12-03-2026 Bounded included-plan recovery schedule; never scores outcomes."""
import os,time,subprocess,datetime
from pathlib import Path
E=Path(__file__).resolve().parents[1];status=E.parents[3]/'STATUS_E88.txt'
def log(x):
 line=datetime.datetime.now().astimezone().isoformat()+' '+x;print(line,flush=True)
 with status.open('a') as f:f.write(line+'\n')
def alive(pid):
 try:os.kill(pid,0);return True
 except ProcessLookupError:return False
run=E/'scripts/run88.py';deadline=datetime.datetime.fromisoformat('2026-12-03T14:10:42-08:00').timestamp()
# Original driver owns Astra cache. Wait for it to finish before the bounded retry.
for _ in range(340):
 if not alive(4139364) or time.time()>deadline:break
 time.sleep(60)
if time.time()<deadline:
 log('Astra first pass ended; retry missing samples, three workers, existing four-attempt ceiling.')
 with (E/'logs/astra_retry.log').open('w') as f:
  p=subprocess.Popen(['python3','-u',str(run),'--run','--model','gpt-6-astra','--workers','3'],stdout=f,stderr=subprocess.STDOUT)
  try:p.wait(timeout=max(1,deadline-time.time()))
  except subprocess.TimeoutExpired:p.terminate();p.wait()
# Explicit subscription reset recovery, not paid overflow.
reset=datetime.datetime.fromisoformat('2026-12-03T12:42:00-08:00').timestamp()
for _ in range(340):
 if time.time()>=reset or time.time()>deadline:break
 time.sleep(min(60,reset-time.time()))
if time.time()<deadline:
 log('Resuming Opus high through existing Stanford included plan after advertised reset.')
 with (E/'logs/opus_after_reset.log').open('w') as f:
  p=subprocess.Popen(['python3','-u',str(run),'--run','--model','claude-opus-5-5','--lane','claude','--workers','5'],stdout=f,stderr=subprocess.STDOUT)
  try:p.wait(timeout=max(1,deadline-time.time()))
  except subprocess.TimeoutExpired:p.terminate();p.wait()
log('Bounded recovery scheduler ended; all scored inputs still require freeze88.py.')
