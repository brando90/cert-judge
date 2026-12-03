"""12-02-2026 bounded sequential local queue. Preserves existing jobs and outputs."""
import os,subprocess,time,json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from prompts84 import EXP
WORK=EXP.parents[2];PYTHON=WORK/'venv_vllm_new/bin/python'
DEADLINE=datetime(2026,12,3,5,30,tzinfo=ZoneInfo('America/Los_Angeles')).timestamp()
# Wait for the explicitly owned 8B run; bounded by deadline. No other process is killed.
while time.time()<DEADLINE:
 try:
  cmd=Path('/proc/2363018/cmdline').read_bytes()
  live=b'run_local84.py' in cmd
 except FileNotFoundError:live=False
 if not live:break
 time.sleep(15)
for model in ['Qwen/Qwen3-14B','Qwen/Qwen3-32B','Qwen/Qwen3-Coder-30B-A3B-Instruct']:
 if time.time()>=DEADLINE:break
 slug=model.split('/')[-1]
 if (EXP/f'results/local_{slug}_receipt.json').exists():continue
 if (EXP/f'results/local_{slug}.jsonl').exists():
  print('Existing incomplete output requires recovery',model,flush=True);continue
 # Wait for a free allowed device; do not use occupied devices.
 gpu=None
 for _ in range(20):
  q=subprocess.check_output(['nvidia-smi','--query-gpu=index,memory.used,utilization.gpu','--format=csv,noheader,nounits'],text=True)
  for line in q.splitlines():
   idx,mem,util=map(int,line.split(','))
   if idx in range(2,8) and mem<100 and util==0:gpu=str(idx);break
  if gpu is not None:break
  time.sleep(15)
 if gpu is None:print('No idle GPU',model,flush=True);continue
 env=os.environ.copy();env.update(CUDA_VISIBLE_DEVICES=gpu,VLLM_USE_FLASHINFER_SAMPLER='0',CUDA_HOME='/usr/local/cuda-12.8',HF_HOME='/lfs/skampere1/0/brando9/.cache/huggingface',XDG_CACHE_HOME=str(WORK/'cache'),TMPDIR=str(WORK/'tmp'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='4')
 print(datetime.now().isoformat(),'START',model,gpu,flush=True)
 with (EXP/f'logs/local_{slug}.log').open('w') as log:
  rc=subprocess.call(['timeout',str(min(7200,int(DEADLINE-time.time()))),str(PYTHON),'-u',str(EXP/'scripts/run_local84.py'),'--model',model,'--gpu',gpu],env=env,stdout=log,stderr=subprocess.STDOUT)
 print(datetime.now().isoformat(),'END',model,rc,flush=True)
print('QUEUE DONE',flush=True)
