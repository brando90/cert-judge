"""12-02-2026 E84 local inference; no human-outcome scoring."""
import argparse, json, os, time, math, subprocess
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
from prompts84 import build_all, check_p69_pairing, EXP

def parse_json(text):
    text=text.strip()
    if text.startswith('```'):
        text=text.split('\n',1)[1].rsplit('```',1)[0].strip()
    d=json.loads(text)
    p=np.array([d['score_distribution'][str(i)] for i in range(6)],dtype=float)
    if not np.all(np.isfinite(p)) or np.min(p)<0 or abs(p.sum()-1)>.02: raise ValueError('invalid_distribution')
    s=d['final_score_0_5']
    if isinstance(s,bool) or not isinstance(s,(int,float)) or int(s)!=s or not 0<=s<=5: raise ValueError('invalid_score')
    return (p/p.sum()).tolist(),int(s),float(p.sum())

def main():
    a=argparse.ArgumentParser(); a.add_argument('--model',required=True); a.add_argument('--gpu',default='2'); args=a.parse_args()
    assert os.environ.get('CUDA_VISIBLE_DEVICES')==args.gpu
    assert int(args.gpu) in range(2,8)
    mem,util=map(int,subprocess.check_output(['nvidia-smi','-i',args.gpu,'--query-gpu=memory.used,utilization.gpu','--format=csv,noheader,nounits'],text=True).strip().split(','))
    if mem>100 or util>0: raise RuntimeError('GPU occupied; no launch')
    start=time.time(); outdir=EXP/'results'; outdir.mkdir(exist_ok=True)
    slug=args.model.split('/')[-1]; outfile=outdir/f'local_{slug}.jsonl'
    if outfile.exists(): raise RuntimeError('preserve existing outputs; resume requires explicit recovery')
    print(datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),args.model,'GPU',args.gpu,flush=True)
    from vllm import LLM, SamplingParams
    llm=LLM(model=args.model,dtype='bfloat16',max_model_len=40960,gpu_memory_utilization=(.96 if args.model.endswith("32B") else .90),max_num_seqs=8,max_num_batched_tokens=8192,enable_prefix_caching=True,enforce_eager=True,seed=84)
    tok=llm.get_tokenizer(); ids=[tok.encode(str(i),add_special_tokens=False) for i in range(6)]
    assert all(len(i)==1 for i in ids); ids=[i[0] for i in ids]
    prompts=build_all(); assert check_p69_pairing(prompts['P69_F1'])['sha_match_69b']==100
    conditions=['PH4_F1','PH4_F2']+([] if slug=='Qwen3-8B' else ['P69_F1'])
    with outfile.open('a') as f:
      for condition in conditions:
        rows=prompts[condition]; f1=condition.endswith('F1')
        sp=SamplingParams(temperature=0,max_tokens=1 if f1 else 1024,seed=84,**({'logprob_token_ids':ids} if f1 else {}))
        for b in range(0,len(rows),8):
          batch=rows[b:b+8]; valid=[]; tokenized=[]
          for r in batch:
            t=tok.apply_chat_template([{'role':'system','content':r['system']},{'role':'user','content':r['user']}],tokenize=True,add_generation_prompt=True,enable_thinking=False,return_dict=False)
            if len(t)+(1 if f1 else 1024)>40960:
              f.write(json.dumps({k:r[k] for k in ('item_id','task','prompt_sha256')}|{'model':args.model,'condition':condition,'status':'context_exceeded','input_tokens':len(t)})+'\n'); f.flush()
            else: valid.append(r); tokenized.append({'prompt_token_ids':t})
          t0=time.time()
          outputs=llm.generate(tokenized,sp,use_tqdm=False) if valid else []
          for r,o in zip(valid,outputs):
            row={k:r[k] for k in ('item_id','task','prompt_sha256')}; z=o.outputs[0]
            row.update(model=args.model,condition=condition,harness='vLLM',status='ok',input_tokens=len(o.prompt_token_ids),output_tokens=len(z.token_ids),text=z.text,batch_wall_seconds=time.time()-t0,batch_size=len(valid),finish_reason=z.finish_reason,cost_usd=0)
            try:
              if f1:
                lp=[z.logprobs[0][i].logprob for i in ids]; peak=max(lp); pp=np.exp(np.array(lp)-peak); row.update(probs=(pp/pp.sum()).tolist(),digit_logprobs=lp,digit_mass=float(np.exp(lp).sum()),digit_support=6)
              else:
                pp,s,total=parse_json(z.text); row.update(probs=pp,score=s,original_sum=total)
            except Exception as e: row.update(status='parse_failed',error=type(e).__name__+': '+str(e)[:120])
            f.write(json.dumps(row)+'\n'); f.flush()
          print(condition,b+len(batch),'/',len(rows),'batch_seconds',round(time.time()-t0,2),flush=True)
    (outdir/f'local_{slug}_receipt.json').write_text(json.dumps({'date':datetime.now(ZoneInfo('America/Los_Angeles')).isoformat(),'model':args.model,'harness':'vLLM','dtype':'bfloat16','thinking':False,'seed':84,'temperature':0,'gpu':args.gpu,'wall_seconds':time.time()-start,'cost_usd':0,'conditions':conditions},indent=2)+'\n')
    print('DONE',slug,round(time.time()-start,2),flush=True)
if __name__=='__main__': main()
