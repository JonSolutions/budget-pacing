#!/usr/bin/env python3
from __future__ import annotations
import json, copy
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

BASE_V=[
 [8,10,4,13,16,5,3,3,1,13],
 [18,10,2,8,17,18,12,9,6,4],
 [9,7,1,9,9,7,6,10,10,12],
 [3,20,11,13,17,8,6,8,16,9],
]
WEIGHTS=[[1,0],[-1,0],[0,1],[1,1],[2,1],[1,2]]
SCENARIOS=[
 {'id':'base','budgets':[12,40,39,36]},
 {'id':'budget-shift-a','budgets':[12,41,39,36]},
 {'id':'budget-shift-b','budgets':[12,40,39,37]},
]

def case_values(k):
    v=copy.deepcopy(BASE_V)
    mods=[None,(0,0,1),(1,5,1),(2,8,-1),(3,1,-1)]
    mod=mods[k]
    if mod:
        i,j,d=mod; v[i][j]+=d
    return v

def make_hidden(k):
    return {
      'buyers':[f'b{i}' for i in range(4)],
      'goods':[f'g{j}' for j in range(10)],
      'values':case_values(k),
      'scenarios':SCENARIOS,
      'objective_weights':WEIGHTS,
    }

def make_public():
    return {
      'buyers':['a','b','c'],
      'goods':[f'g{j}' for j in range(6)],
      'values':[row[:6] for row in BASE_V[:3]],
      'scenarios':[
        {'id':'public-base','budgets':[10,25,20]},
        {'id':'public-shift','budgets':[12,23,21]},
      ],
      'objective_weights':[[1,0],[-1,0],[0,1],[1,1]],
    }

def main():
    cases=ROOT/'tests'/'cases'; cases.mkdir(parents=True,exist_ok=True)
    for k in range(5):
        (cases/f'case_{k}.json').write_text(json.dumps(make_hidden(k),sort_keys=True,separators=(',',':'))+'\n')
    data=ROOT/'environment'/'app'/'data'; data.mkdir(parents=True,exist_ok=True)
    (data/'example.json').write_text(json.dumps(make_public(),sort_keys=True,separators=(',',':'))+'\n')

if __name__=='__main__':main()
