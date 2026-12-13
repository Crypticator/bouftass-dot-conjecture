"""Verify 19,551 certificates of seven disjoint quadruples.
Python 3.11+. Usage: python3 checks/check_disjoint.py DATA.gz robustness.csv.
Standard library only; the quadruples are checked directly.
"""
import csv
import gzip
import json
import sys
from functools import lru_cache
from math import isqrt
from pathlib import Path

@lru_cache(maxsize=None)
def is_prime(n):
    if n<2:
        return False
    return all(n%d for d in range(2,isqrt(n)+1))

def neighboring_primes(x, nb):
    left=[]
    p=x
    while len(left)<nb:
        if is_prime(p):
            left.append(p)
        p-=2
    right=[]
    p=x+2
    while len(right)<nb:
        if is_prime(p):
            right.append(p)
        p+=2
    return sorted(left),right

def verify(certificate_path,targets_path):
    with Path(targets_path).open(newline='') as f:
        targets={(int(row['cut']),int(row['cost'])) for row in csv.DictReader(f)}
    if len(targets)!=19551:
        raise ValueError("expected 19,551 targets")
    n=0
    with gzip.open(certificate_path,'rt',newline='') as f:
        for row in csv.reader(f):
            x,d,*points=map(int,row)
            if len(points)!=28 or len(set(points))!=28 or (x,d) not in targets:
                raise ValueError(("invalid row, duplicate, or unknown target",x,d))
            targets.remove((x,d))
            if not is_prime(x) or not all(is_prime(p) and p%2==1 for p in points):
                raise ValueError(("invalid prime",x,d))
            for j in range(0,28,4):
                a,b,c,e=points[j:j+4]
                if not(a<b<=x<c<e and c+e-a-b==d):
                    raise ValueError(("invalid quadruple",x,d,j))
            n+=1
    if targets:
        raise ValueError("missing targets")
    x,d=4297,280
    left,right=neighboring_primes(x,16)
    minimum_total_cost=sum(right)-sum(left)
    if not minimum_total_cost>8*d:
        raise ValueError("the proposed upper bound is inconclusive")
    return {"targets":n,"verified_quadruples":7*n,"minimum_maximum_disjoint":7,
            "upper_bound_example":{"cut":x,"cost":d,"right_sum_16":sum(right),
                                 "left_sum_16":sum(left),"minimum_16_exchange_cost":minimum_total_cost,
                                 "eight_times_cost":8*d}}

if __name__=='__main__':
    print(json.dumps(verify(sys.argv[1],sys.argv[2]),ensure_ascii=False,indent=2))
