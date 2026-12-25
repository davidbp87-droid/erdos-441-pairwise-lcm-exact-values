# Independent formulation: NO divisor-closed assumption, NO minimal-conflict
# reduction. Variables only a<=N//2, justified: if some a>N/2 is in a feasible
# set A, every b in A has lcm(a,b) a multiple of a, hence =a (else >=2a>N),
# so b|a and |A|<=tau(a)<=32 for a<=1104 (verified in verify441.py), below
# the claimed optima 34..36. All conflict pairs among a<=N//2 are imposed.
import sys,json,time,math
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy import sparse
def solve(N,tl=900):
    M=N//2; rows=[];cols=[];data=[];r=0; t0=time.time()
    for a in range(1,M+1):
        for b in range(a+1,M+1):
            if a*b//math.gcd(a,b)>N:
                rows+=[r,r];cols+=[a-1,b-1];data+=[1.,1.];r+=1
    print(N,'vars',M,'all-conflict rows',r,'gen',round(time.time()-t0,2),flush=True)
    A=sparse.csr_matrix((data,(rows,cols)),shape=(r,M))
    res=milp(-np.ones(M),integrality=np.ones(M),bounds=Bounds(0,1),
             constraints=LinearConstraint(A,-np.inf*np.ones(r),np.ones(r)),
             options={'time_limit':tl,'mip_rel_gap':0,'disp':True})
    out={'N':N,'status':int(res.status),'message':res.message,'time':round(time.time()-t0,2),'rows':r,'vars':M}
    if res.x is not None:
        S=[i+1 for i,v in enumerate(res.x) if v>0.5];out['obj']=len(S);out['set']=S
    print('RESULT2',json.dumps(out),flush=True)
    json.dump(out,open(f'second_result_{N}.json','w'),indent=1)
for N in map(int,sys.argv[1:]): solve(N)
