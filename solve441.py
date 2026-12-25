import sys, time, math, json
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy import sparse
def solve(N, tlim=600):
    t0=time.time()
    spf=list(range(N+1))
    for p in range(2,int(N**0.5)+1):
        if spf[p]==p:
            for m in range(p*p,N+1,p):
                if spf[m]==m: spf[m]=p
    pf=[set() for _ in range(N+1)]
    for a in range(2,N+1):
        x=a
        while x>1:
            pf[a].add(spf[x]); x//=spf[x]
    rows=[]; total=0
    for a in range(1,N+1):
        for b in range(a+1,N+1):
            if a*b//math.gcd(a,b)<=N: continue
            total+=1
            if any((a//p)*b//math.gcd(a//p,b)>N for p in pf[a]): continue
            if any(a*(b//p)//math.gcd(a,b//p)>N for p in pf[b]): continue
            rows.append((a-1,b-1))
    div=[(a-1,a//p-1) for a in range(2,N+1) for p in pf[a]]
    print(N,"conflicts",total,"minimal",len(rows),"div",len(div),"gen",round(time.time()-t0,2),flush=True)
    R=len(rows)+len(div)
    data=[];ri=[];ci=[];ub=np.empty(R)
    for r,(a,b) in enumerate(rows):
        ri+=[r,r]; ci+=[a,b]; data+=[1.,1.]; ub[r]=1
    for i,(a,d) in enumerate(div):
        r=len(rows)+i; ri+=[r,r]; ci+=[a,d]; data+=[1.,-1.]; ub[r]=0
    A=sparse.csr_matrix((data,(ri,ci)),shape=(R,N))
    res=milp(-np.ones(N),integrality=np.ones(N),bounds=Bounds(0,1),
        constraints=LinearConstraint(A,-np.inf,ub),
        options={"time_limit":tlim,"disp":True,"mip_rel_gap":0})
    out={"N":N,"status":int(res.status),"message":res.message,
         "obj":None if res.x is None else int(round(-res.fun)),
         "set":None if res.x is None else [i+1 for i,v in enumerate(res.x) if v>0.5],
         "time":round(time.time()-t0,2),"minimal_conflicts":len(rows),"total_conflicts":total}
    print("RESULT",json.dumps(out),flush=True)
    with open(f"result_{N}.json","w") as f: json.dump(out,f,indent=1)
for N in [int(x) for x in sys.argv[1:]]: solve(N)
