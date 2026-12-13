#!/usr/bin/env python3
"""Reproduce the finite threshold certificate for eight exclusions (Python 3.11+)."""
from pathlib import Path
import csv,json,math,sys
from verify import sieve
P=sieve(2**24+10000)
from bisect import bisect_left as bl,bisect_right as br
def walls(x,d):
 return (P[bl(P,x-d):br(P,x)],P[br(P,x):br(P,x+d)])
def witnesses(x,d,lr):
 L,R=lr;right={}
 for j,b in enumerate(R):
  for c in R[j+1:]:
   right.setdefault(b+c,[]).append((b,c))
 return [(a,b,c,e) for i,a in enumerate(L)
                    for b in L[i+1:] for c,e in right.get(a+b+d,())]
def solve(W,budget):
 ms={}
 for i,w in enumerate(W):
  bit=1<<i
  for p in w: ms[p]=ms.get(p,0)|bit
 cache=set();nodes=0
 def rec(rem,t):
  nonlocal nodes
  if not rem:return ()
  if not t or (rem,t) in cache:return None
  nodes+=1
  size=rem.bit_count()
  n={p:(v&rem).bit_count() for p,v in ms.items()}
  if sum(sorted(n.values(),reverse=True)[:t])<size:
   cache.add((rem,t));return None
  # Choice of witness only affects speed; all four branches are considered.
  a=rem
  best=None;s_best=4*size+1
  while a:
   z=a&-a;a-=z
   row=W[z.bit_length()-1];score=sum(n[p] for p in row)
   if score<s_best:best=row;s_best=score
  for p in sorted(best,key=n.get,reverse=True):
   suf=rec(rem&~ms[p],t-1)
   if suf is not None:return (p,*suf)
  cache.add((rem,t));return None
 return rec((1<<len(W))-1,budget),nodes
def brute(x,d):
 def trial(n):return n>2 and n%2 and all(n%p for p in range(3,math.isqrt(n)+1,2))
 L=[n for n in range(x-d,x+1,2) if trial(n)]
 R=[n for n in range(x+2,x+d+1,2) if trial(n)]
 Rset=set(R)
 return [(a,b,c,a+b+d-c) for i,a in enumerate(L) for b in L[i+1:]
                         for c in R if a+b+d-c in Rset and a+b+d-c>c]
def main(data):
 x,d=9551,336
 mask={9463,9511,9547,9551,9587,9623,9629,9677,9689}
 ws=brute(x,d)
 assert len(ws)==349 and all(mask.intersection(w) for w in ws)
 survivors=[w for w in ws if not (mask-{x}).intersection(w)]
 assert survivors==[(9433,9551,9601,9719)]
 assert mask.issubset({p for w in ws for p in w})
 with (data/'robustness.csv').open(newline='') as f:
  a=list(csv.DictReader(f))
 assert any(row['cut']=='9551' and row['cost']=='336' for row in a)
 ns=0;kept=0;pruned=0;total=0;arr=[];case_x_min=None
 for row in a:
  x,d,n=map(int,[row['cut'],row['cost'],row['witnesses']]);total+=1
  ws=witnesses(x,d,walls(x,d));assert len(ws)==n
  deg={}
  for w in ws:
   for p in w:deg[p]=deg.get(p,0)+1
  without_x=n-deg.get(x,0)
  if case_x_min is None or without_x<case_x_min[0]:case_x_min=(without_x,x,d)
  deg=sorted(deg.values(),reverse=True)
  if sum(deg[:8])<n:
   pruned+=1;continue
  kept+=1;ans,nodes=solve(ws,8);ns+=nodes
  assert ans is None,(x,d,ans)
  arr.append((x,d,n,nodes))
 assert (kept,pruned,total)==(2673,16878,19551)
 with (data/'exclusion_candidates.csv').open('w',newline='') as f:
  wr=csv.writer(f);wr.writerow(['cut','cost','witnesses','nodes']);wr.writerows(arr)
 result=dict(tested=total,pruned=pruned,explicit=kept,nodes=ns,
             max_universal_withdrawal=8,min_survivors_after_eight=1,
             extremum_cut=9551,extremum_cost=336,extremum_total=len(brute(9551,336)),
             nine_primes=sorted(mask),last_witness=survivors[0],
             minimum_without_cut_prime=case_x_min)
 encoded=json.dumps(result,indent=2,sort_keys=True)+'\n'
 (data/'exclusion_results.json').write_text(encoded,encoding='utf-8')
 print(encoded,end='')
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else Path('data'))
