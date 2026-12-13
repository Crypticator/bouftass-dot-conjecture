#!/usr/bin/env python3
"""Occupancy and witness redundancy in the wide-gap sample."""
from bisect import bisect_left,bisect_right
from pathlib import Path
import csv,json
from verify import bands,sieve,edges,pass_var,moments

def pairs(V,B):
    C=[0]*(B+1); pp=[]
    for i,a in enumerate(V[:-1]):
        for j in range(i+1,len(V)):
            t=a+V[j]
            if t>B: break
            pp.append((t,i,j));C[t]+=1
    pp.sort()
    return pp,C

def inc(P,C,k,n):
    v=[0]*n
    for t,i,j in P:
        if t>k: break
        w=C[k-t];v[i]+=w;v[j]+=w
    return v

def run(out):
    P=sieve((1<<24)+10000)
    W=[]; min_occ=(1,1); worst=None; misses=0
    for e in range(12,24):
        a,b=bisect_left(P,2**e),bisect_left(P,2**(e+1))
        for i in sorted(range(a,b),key=lambda j:(P[j]-P[j+1],P[j]))[:5]:
            x=P[i];a,b=bands(x,("4",))[0];E=edges(P,i,b)
            llen=[(x-p)//2 for p in reversed(P[bisect_left(P,x-2*b):i+1])]
            rlen=[(p-x)//2 for p in P[i+1:bisect_right(P,x+2*b)]]
            LP,L=pairs(llen,b);RP,R=pairs(rlen,b);S,T=moments(E)
            for k in range(a,b+1):
                l,r=(k+3)//4,3*k//4
                m=r-l+1;hit=sum(len(E[h])>=2 for h in range(l,r+1))
                assert 2*hit>m
                if hit*min_occ[1]<m*min_occ[0]:min_occ=(hit,m);worst=[x,2*k]
                vl=inc(LP,R,k,len(llen));vr=inc(RP,L,k,len(rlen))
                w=sum(L[t]*R[k-t] for t in range(k+1))
                assert sum(vl)==sum(vr)==2*w
                pulse=sorted(vl+vr,reverse=True)[:5]
                lower=[w-sum(pulse[:t]) for t in range(6)]
                assert lower[4]>=20
                misses+=not(pass_var(k,S,T,1) or pass_var(k,S,T,2))
                W.append([x,2*k,w,hit,m,*pulse,*lower[1:]])
    assert len(W)==19551 and misses==659
    assert min_occ==(108,200) and worst==[1357201,798]
    mins=[min(w[2] for w in W)]+[min(w[9+t] for w in W) for t in range(1,5)]
    assert mins==[157,117,84,53,20],mins
    assert any(w[:3]==[35617,440,226] and w[5:9]==[60,56,49,41] for w in W)
    out.mkdir(exist_ok=True)
    with (out/'robustness.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['cut','cost','witnesses','occupation','window_size',
              *[f'incidence{t}' for t in range(1,6)],*[f'lower_bound_after_{t}_exclusions' for t in range(1,6)]])
        wr.writerows(W)
    print(json.dumps(dict(targets=len(W),minimum_occupancy=min_occ,minimum_occupancy_case=worst,
          minima=mins,variance_misses=misses),ensure_ascii=False))
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path('data'))
