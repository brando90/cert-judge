"""12-03-2026 Per-launch included-plan admission, no billing mutations."""
import subprocess,json,datetime,re,time
from pathlib import Path
E=Path(__file__).resolve().parents[1]
def preflight(lane,model,env,cwd,tag):
 if lane.startswith('claude'):
  cmd=['claude','-p','--model',model,'--effort','high','--tools','','--dangerously-skip-permissions','--output-format','stream-json','--verbose']
  inp='Reply only OK.'
 elif lane=='agy':cmd=['agy','-p','/usage'];inp=''
 else:return True,'not applicable'
 try:
  p=subprocess.run(cmd,input=inp,capture_output=True,text=True,env=env,cwd=cwd,timeout=90)
  raw,err,rc=p.stdout,p.stderr,p.returncode
 except subprocess.TimeoutExpired:raw,err,rc='','meter timeout',124
 for k,v in env.items():
  if any(s in k.upper() for s in ['KEY','TOKEN','SECRET','PASSWORD']) and len(v)>10:raw=raw.replace(v,'[REDACTED]');err=err.replace(v,'[REDACTED]')
 raw=re.sub(r'(?:sk-[A-Za-z0-9_-]{16,}|Bearer [A-Za-z0-9_.-]{16,})','[REDACTED]',raw)
 err=re.sub(r'(?:sk-[A-Za-z0-9_-]{16,}|Bearer [A-Za-z0-9_.-]{16,})','[REDACTED]',err)
 allowed=False;reason='meter unavailable';weekly=None
 if lane.startswith('claude'):
  events=[];result=None
  for line in raw.splitlines():
   try:o=json.loads(line)
   except ValueError:continue
   if o.get('type')=='rate_limit_event':events.append(o.get('rate_limit_info',{}))
   if o.get('type')=='result':result=o
  allowed=rc==0 and result is not None and str(result.get('result','')).strip().upper().startswith('OK') and bool(events)
  for info in events:
   if info.get('isUsingOverage') is not False or info.get('overageStatus')!='rejected':allowed=False
   if info.get('status') not in ['allowed','allowed_warning']:allowed=False
   windows=dict(info.get('unifiedWindows',{}))
   kind=info.get('rateLimitType',info.get('rate_limit_type'))
   if kind and isinstance(info.get('utilization'),(int,float)):windows[kind]={'utilization':info['utilization']}
   for kind,w in windows.items():
    u=w.get('utilization')
    if 'seven_day' in kind and isinstance(u,(int,float)):
     weekly=max(weekly or 0,u)
     if u>=.8:allowed=False
    if kind=='five_hour' and isinstance(u,(int,float)) and u>=1:allowed=False
  reason='native allowed; weekly unavailable, bounded native route exception' if allowed and weekly is None else 'native meter gate'
 else:
  needed='Claude and GPT models' if model.startswith('claude') else 'Gemini Models'
  values={}
  for line in raw.splitlines():
   parts=line.split('\t')
   if len(parts)>=3 and parts[0]==needed:
    try:values[parts[1]]=float(parts[2].rstrip('%'))
    except ValueError:pass
  remaining=values.get('Weekly Limit Remaining');short=values.get('Five Hour Limit Remaining')
  weekly=None if remaining is None else 1-remaining/100
  allowed=rc==0 and remaining is not None and remaining>20 and short is not None and short>0
  reason='native remaining-percentage gate'
 receipt={'date':datetime.datetime.now().astimezone().isoformat(),'lane':lane,'model':model,'returncode':rc,'stdout':raw,'stderr':err,'admitted':allowed,'weekly_utilization':weekly,'reason':reason}
 path=E/'logs'/f'{tag}_meter.json'
 if path.exists():path=E/'logs'/f'{tag}_{time.time_ns()}_meter.json'
 path.write_text(json.dumps(receipt))
 return allowed,reason
