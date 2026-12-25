# Independent upper-bound check, no divisor-closed / minimal-conflict reduction.
# To prove g(N) <= K-1 it suffices to rule out a feasible set A, |A| >= K:
# (1) If some a in A has a > N/2, every b in A divides a (lcm(a,b) is a
#     multiple of a, so = a or >= 2a > N), hence |A| <= tau(a) <= 32 < K
#     for a <= 1104 (verify441.py checks max tau). So A subset [1, N//2].
# (2) Every a in A has >= K-1 compatible partners in A (lcm <= N). Iteratively
#     deleting vertices with < K-1 compatible partners among survivors
#     therefore never deletes a vertex of A.
# Then maximise over survivors with ALL conflict pairs imposed.
import sys, json, time, math
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy import sparse

def solve(N, K, tl=600):
    M = N // 2; t0 = time.time()
    compat = {a: set() for a in range(1, M + 1)}
    for a in range(1, M + 1):
        for b in range(a + 1, M + 1):
            if a * b // math.gcd(a, b) <= N:
                compat[a].add(b); compat[b].add(a)
    alive = set(range(1, M + 1)); changed = True
    while changed:
        changed = False
        for a in list(alive):
            if len(compat[a] & alive) < K - 1:
                alive.discard(a); changed = True
    V = sorted(alive); idx = {a: i for i, a in enumerate(V)}
    rows = []; cols = []; data = []; r = 0
    for a in V:
        for b in V:
            if a < b and a * b // math.gcd(a, b) > N:
                rows += [r, r]; cols += [idx[a], idx[b]]; data += [1., 1.]; r += 1
    print(N, 'K', K, 'survivors', len(V), 'max', (max(V) if V else None), 'all-conflict rows', r, flush=True)
    A = sparse.csr_matrix((data, (rows, cols)), shape=(r, len(V)))
    res = milp(-np.ones(len(V)), integrality=np.ones(len(V)), bounds=Bounds(0, 1),
               constraints=LinearConstraint(A, -np.inf * np.ones(r), np.ones(r)),
               options={'time_limit': tl, 'mip_rel_gap': 0, 'disp': True})
    out = {'N': N, 'K': K, 'status': int(res.status), 'message': res.message,
           'time': round(time.time() - t0, 2), 'survivors': len(V), 'rows': r}
    if res.x is not None:
        S = [V[i] for i, v in enumerate(res.x) if v > 0.5]
        out['obj'] = len(S); out['set'] = S
    print('RESULT2B', json.dumps(out), flush=True)
    json.dump(out, open(f'secondb_result_{N}.json', 'w'), indent=1)
    assert out.get('obj', 10**9) < K, 'upper bound NOT proved'

if __name__ == '__main__':
    # args: N:K pairs, K = claimed optimum + 1
    for arg in sys.argv[1:]:
        n, k = arg.split(':'); solve(int(n), int(k))
