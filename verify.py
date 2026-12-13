#!/usr/bin/env python3
"""Reproduce the Bouftass–Dot memoir. Python 3.11+; standard library only."""
from argparse import ArgumentParser
from bisect import bisect_left,bisect_right
from collections import Counter
from decimal import Decimal as D, localcontext, ROUND_FLOOR, ROUND_CEILING
from itertools import combinations
from math import isqrt
from pathlib import Path
import csv,json

COEFF = ("1.25", "1.5", "2")
def sieve(n):
    flags=bytearray(b'\x01')*(n+1)
    flags[0:2]=b'\x00'*2
    flags[4::2]=b'\x00'*((n-4)//2+1)
    for d in range(3,isqrt(n)+1,2):
        if flags[d]:
            flags[d*d::2*d]=b'\x00'*((n-d*d)//(2*d)+1)
    return [i for i in range(3,n+1,2) if flags[i]]

def bands(x, cs):
    # Decimal.ln rounds correctly to nearest. The adjacent decimals bracket
    # the logarithm; subsequent operations are rounded outward.
    with localcontext() as ctx:
        ctx.prec=40
        u=D(x).ln()
        lo,hi=u.next_minus(),u.next_plus()
        ctx.rounding=ROUND_FLOOR
        w0=lo*lo
        lows=[(w0*D(c)/2,w0*D(c)) for c in cs]
        ctx.rounding=ROUND_CEILING
        w1=hi*hi
        highs=[(w1*D(c)/2,w1*D(c)) for c in cs]
        out=[]
        for (a,u0),(b,u1) in zip(lows,highs):
            if a.to_integral_value(rounding=ROUND_CEILING)!=b.to_integral_value(rounding=ROUND_CEILING):
                raise ArithmeticError("lower endpoint could not be resolved")
            if u0.to_integral_value(rounding=ROUND_FLOOR)!=u1.to_integral_value(rounding=ROUND_FLOOR):
                raise ArithmeticError("upper endpoint could not be resolved")
            out.append((int(a.to_integral_value(rounding=ROUND_CEILING)),int(u1.to_integral_value(rounding=ROUND_FLOOR))))
    return out

def pair_sums(v, cap):
    vs=0
    for t in v: vs|=1<<t
    out=0
    for t in v:
        vs ^= 1<<t
        out |= vs<<t
    return out & ((1<<(cap+1))-1)

def masks(P,i,B):
    x=P[i]
    assert x+2*B<=P[-1]
    L=[(x-p)//2 for p in reversed(P[bisect_left(P,x-2*B):i+1])]
    R=[(q-x)//2 for q in P[i+1:bisect_right(P,x+2*B)]]
    A=pair_sums(L,B); Dm=pair_sums(R,B); out=0
    while A:
        first=A&-A; A-=first
        out |= Dm<<(first.bit_length()-1)
    return out & ((1<<(B+1))-1)

def edges(P,i,B):
    x=P[i]; arr=[[] for _ in range(B+1)]
    for j in range(i,bisect_left(P,x-2*B)-1,-1):
        for l in range(i+1,bisect_right(P,P[j]+2*B)):
            arr[(P[l]-P[j])//2].append((j,l))
    return arr

def direct(E,k):
    return any(a!=c and b!=d for h in range(1,k//2+1)
               for a,b in E[h] for c,d in E[k-h])

def moments(E):
    S=[0]; T=[0]
    for e in E:
        r=len(e); S.append(S[-1]+r);T.append(T[-1]+r*r)
    return S,T

def pass_var(k,S,T,mode):
    a,b=((k+3)//4,3*k//4) if mode==1 else ((3*k+7)//8,5*k//8)
    n=b-a+1
    u,v=S[b+1]-S[a],T[b+1]-T[a]
    return n>0 and u>n and n*v<2*u*u-2*u*n+n*n

def costs(a,b):
    return ((1<<(b+1))-1) ^ ((1<<a)-1)

def bits(m):
    while m:
        v=m&-m;yield v.bit_length()-1;m-=v

def run(end, output):
    P=sieve((1<<24)+10000)
    assert 1000<=end<=100000
    output.mkdir(parents=True,exist_ok=True)
    stress_tot=Counter(); rows=[]; ncheck=0
    for e in range(12,24):
        ia,ib=[bisect_left(P,2**t) for t in (e,e+1)]
        rank=sorted(range(ia,ib),key=lambda i:(P[i]-P[i+1],P[i]))[:5]
        for i in rank:
            x=P[i]; a,b=bands(x,("4",))[0]
            E=edges(P,i,b); S,T=moments(E); M=masks(P,i,b)
            z=Counter()
            for k in range(a,b+1):
                wide=pass_var(k,S,T,1); narrow=pass_var(k,S,T,2)
                v=direct(E,k); assert bool(M&(1<<k))==v
                assert not(wide or narrow) or v
                z.update(dict(targets=1,wide=wide,narrow=narrow,any=wide or narrow,
                              rescue=v and not(wide or narrow),missing=not v))
            stress_tot.update(z);rows.append([e,i+1,x,P[i+1]-x,*[z[key] for key in ('targets','wide','narrow','any','rescue','missing')]])
    with (output/'large_gaps.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['e','odd_prime_rank','cut','gap','targets','wide','narrow','either','direct_search','missing']);w.writerows(rows)
    assert [stress_tot[key] for key in ('targets','wide','narrow','any','rescue','missing')]==[19551,17677,18890,18892,659,0]
    req=[bands(P[i],COEFF) for i in range(98,end+1)]
    cap=max(t[-1][1] for t in req)
    lastmask=[masks(P,i,cap) for i in range(98,100)]
    contiguous=[Counter() for c in COEFF]; blocks={}; holes=[]
    for i in range(99,end):
        x=P[i]
        lastmask.append(masks(P,i+1,cap))
        m0,mid,m2=lastmask
        lastmask=lastmask[1:]
        mmin=(P[i+2]+P[i+1]-x-P[i-1])//2
        lo_bits=bits(mid)
        assert next(lo_bits)==mmin
        mnext=mmin+min(P[i-1]-P[i-2],P[i+3]-P[i+2])//2
        assert next(lo_bits)==mnext
        if i<1000:
            B=req[i-98][-1][1]
            E=edges(P,i,B)
            for k in range(1,B+1):
                assert bool(mid&(1<<k))==direct(E,k)
                ncheck+=1
        block=(i+1)//10000
        byblock=blocks.setdefault(block,[Counter() for c in COEFF])
        for j,(a,b) in enumerate(req[i-98]):
            band=costs(a,b); miss=band&~mid; anywhere=band&~(m0|mid|m2); nmiss=miss.bit_count()
            forced=(miss&((1<<mmin)-1)).bit_count()
            shelf=(miss&costs(mmin+1,mnext-1)).bit_count()
            z=dict(cuts=1,targets=b-a+1,missing=nmiss,below_min=forced,first_gap=shelf,
                   above_min=nmiss-forced,cuts_missing=bool(miss),missing_three=anywhere.bit_count())
            contiguous[j].update(z);byblock[j].update(z)
            if miss:
                holes.extend((COEFF[j],i+1,x,2*k,2*mmin,2*mnext,int(bool(anywhere&(1<<k)))) for k in bits(miss))
    with (output/'missing_costs.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['C','odd_prime_rank','cut','cost','minimum_cost','second_cost','missing_at_all_three']);w.writerows(holes)
    result=dict(first_rank=100,last_rank=end,last_prime=P[end-1],
                sieve_last_prime=P[-1],calibration_comparisons=ncheck,
                large_gap_cuts=len(rows),largest_gap=max(r[3] for r in rows),
                large_gap_results=stress_tot,consecutive_cut_results=dict(zip(COEFF,contiguous)),
                by_rank_block={k:dict(zip(COEFF,v)) for k,v in blocks.items()})
    s=json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n'
    (output/'results.json').write_text(s,encoding='utf8')
    print(s)

if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--end-rank',type=int,default=100000)
    ap.add_argument('--output',type=Path,default=Path('data'))
    o=ap.parse_args()
    run(o.end_rank,o.output)
