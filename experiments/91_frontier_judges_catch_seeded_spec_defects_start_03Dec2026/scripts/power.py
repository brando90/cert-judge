#!/usr/bin/env python3
"""12-03-2026: preregistered clustered screening power; no model calls."""
import json
from pathlib import Path
import numpy as np

def wilson(p, n):
    z=1.959963984540054; d=1+z*z/n
    c=(p+z*z/(2*n))/d; w=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-w,c+w

def interval(values, draws, rng):
    means=values[rng.integers(0,len(values),(draws,len(values)))].mean(axis=1)
    lo,hi=np.quantile(means,[.025,.975]); wlo,whi=wilson(values.mean(),len(values))
    return float(min(lo,wlo)),float(max(hi,whi))

def main():
    rng=np.random.default_rng(91); rows=[]
    for rho in [0,.2,.5]:
      for kind,ps,m in [('catch',[.5,.7,.85,.95],3),('false_alarm',[.02,.1,.2],4)]:
       for p in ps:
        counts={'CERTIFIED':0,'NOT CERTIFIED':0,'INCONCLUSIVE':0}
        for _ in range(1000):
            latent=np.full(25,p) if rho==0 else rng.beta(p*(1/rho-1),(1-p)*(1/rho-1),25)
            values=(rng.random((25,m))<latent[:,None]).mean(axis=1)
            lo,hi=interval(values,300,rng)
            if kind=='catch': verdict='CERTIFIED' if lo>=.7 else ('NOT CERTIFIED' if hi<.7 else 'INCONCLUSIVE')
            else: verdict='CERTIFIED' if hi<=.15 else ('NOT CERTIFIED' if lo>.15 else 'INCONCLUSIVE')
            counts[verdict]+=1
        rows.append(dict(kind=kind,probability=p,intraclass_correlation=rho,clusters=25,items_per_cluster=m,simulations=1000,counts=counts))
    out=Path(__file__).resolve().parents[1]/'results'/'power_12-03-2026.json'
    out.write_text(json.dumps({'date':'12-03-2026','seed':91,'bootstrap_draws':300,'scope':'marginal rate gates only; not joint certification power','scenarios':rows},indent=2)+'\n')
    print(out)
if __name__=='__main__': main()
