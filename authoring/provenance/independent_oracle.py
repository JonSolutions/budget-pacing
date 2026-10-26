#!/usr/bin/env python3
"""Independent objective-value oracle for second-price pacing equilibria.

This file intentionally does not import the submitted/reference engine. It builds the
published pacing-equilibrium mixed-integer constraints with a different variable layout
and records only optimal scalar objective values used by sealed verification.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csr_matrix

class OracleMILP:
    def __init__(self, values, budgets):
        self.V=np.asarray(values,dtype=float); self.B=np.asarray(budgets,dtype=float)
        self.n,self.m=self.V.shape
        n,m=self.n,self.m
        # Different layout from reference: p,h,a, q(spend), z(top), e(excluded), r(second), y(tight)
        sizes={'p':m,'h':m,'a':n,'q':n*m,'z':n*m,'e':n*m,'r':n*m,'y':n}
        self.start={}; off=0
        for name in ('p','h','a','q','z','e','r','y'):
            self.start[name]=off; off+=sizes[name]
        self.N=off
        integ=np.zeros(off,dtype=int)
        for name in ('z','e','r','y'):
            integ[self.start[name]:self.start[name]+sizes[name]]=1
        self.integrality=integ
        lo=np.zeros(off); hi=np.full(off,np.inf)
        hi[self.start['a']:self.start['a']+n]=1
        vmax=np.max(self.V,axis=0)
        hi[self.start['p']:self.start['p']+m]=vmax
        hi[self.start['h']:self.start['h']+m]=vmax
        for name in ('z','e','r','y'):
            hi[self.start[name]:self.start[name]+sizes[name]]=1
        for i in range(n):
            for j in range(m): hi[self.q(i,j)]=self.B[i]
        self.bounds=Bounds(lo,hi)
        rows=[]; L=[]; U=[]
        def add(entries,lb=-np.inf,ub=np.inf):
            row=np.zeros(off)
            for idx,val in entries: row[idx]+=val
            rows.append(row);L.append(lb);U.append(ub)
        # buyer budget + no unnecessary pacing
        for i in range(n):
            add([(self.q(i,j),1) for j in range(m)],ub=self.B[i])
            add([(self.q(i,j),1) for j in range(m)]+[(self.y(i),-self.B[i])],lb=0)
            add([(self.a(i),1),(self.y(i),1)],lb=1)
        for j in range(m):
            M=float(vmax[j])
            add([(self.q(i,j),1) for i in range(n)]+[(self.p(j),-1)],0,0)
            add([(self.e(i,j),1) for i in range(n)],1,1)
            add([(self.r(i,j),1) for i in range(n)],1,1)
            for i in range(n):
                v=float(self.V[i,j])
                add([(self.q(i,j),1),(self.z(i,j),-self.B[i])],ub=0)
                add([(self.h(j),1),(self.a(i),-v)],lb=0)
                add([(self.h(j),1),(self.a(i),-v),(self.z(i,j),M)],ub=M)
                add([(self.e(i,j),1),(self.z(i,j),-1)],ub=0)
                add([(self.p(j),1),(self.a(i),-v),(self.e(i,j),v)],lb=0)
                add([(self.p(j),1),(self.a(i),-v),(self.r(i,j),M)],ub=M)
                add([(self.e(i,j),1),(self.r(i,j),1)],ub=1)
        self.con=LinearConstraint(csr_matrix(np.vstack(rows)),np.asarray(L),np.asarray(U))
    def p(self,j):return self.start['p']+j
    def h(self,j):return self.start['h']+j
    def a(self,i):return self.start['a']+i
    def q(self,i,j):return self.start['q']+i*self.m+j
    def z(self,i,j):return self.start['z']+i*self.m+j
    def e(self,i,j):return self.start['e']+i*self.m+j
    def r(self,i,j):return self.start['r']+i*self.m+j
    def y(self,i):return self.start['y']+i
    def optimum(self,wr,ww):
        c=np.zeros(self.N)
        for j in range(self.m):
            c[self.p(j)]=-float(wr); c[self.h(j)]=-float(ww)
        res=milp(c,integrality=self.integrality,bounds=self.bounds,constraints=self.con,
                 options={'time_limit':120.0,'mip_rel_gap':1e-11,'presolve':True})
        if not res.success or res.x is None:
            raise RuntimeError(res.message)
        p=res.x[self.start['p']:self.start['p']+self.m]
        h=res.x[self.start['h']:self.start['h']+self.m]
        return float(wr*np.sum(p)+ww*np.sum(h))

def solve_values(data):
    rows=[]
    for sc in data['scenarios']:
        model=OracleMILP(data['values'],sc['budgets'])
        rows.append({'scenario_id':sc['id'],
                     'optimal_values':[model.optimum(int(w[0]),int(w[1])) for w in data['objective_weights']]})
    return {'results':rows}

def main():
    if len(sys.argv)!=3: raise SystemExit('usage: independent_oracle.py INPUT.json OUTPUT.json')
    data=json.loads(Path(sys.argv[1]).read_text())
    Path(sys.argv[2]).write_text(json.dumps(solve_values(data),sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__':main()
