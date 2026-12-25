# Erdős Problem #441 — exact g(N) beyond N=1000: jumps to 35 at N=1012 and to 36 at N=1092

**Status: PARTIAL finite result. This is not a complete solution of Erdős
Problem #441 and is not prize-eligible** (no prize is attached to #441).
The construction-optimality question is already disproved and the
asymptotic is known (see below); this package only extends the table of
exact finite values beyond the previously tabulated frontier N = 1000.

## Exact statement

Erdős Problem #441 (erdosproblems.com/441): Let N ≥ 1. What is the size
g(N) of the largest A ⊆ {1, …, N} such that lcm(a, b) ≤ N for all
a, b ∈ A? Is it attained by all integers in [1, (N/2)^{1/2}] together with
all even integers in [(N/2)^{1/2}, (2N)^{1/2}]?

Known background: Erdős's construction gives g(N) ≥ (9N/8)^{1/2} + O(1);
Erdős proved g(N) ≤ (4N)^{1/2} + O(1), improved by Choi (1972, 1976);
Chen (1998) proved g(N) ∼ (9N/8)^{1/2}; Dai–Chen (2006) sharpened the
upper bound; Chen–Dai (2007) proved the construction is not optimal
infinitely often (it already fails at N = 12 and N = 336). The exact
value of g(N) is not known in general. OEIS A068509 tabulates g(N) for
N ≤ 1000 (William Rex Marshall's table in Links), with g(N) = 34 for
924 ≤ N ≤ 1000.

## Result (computed 2026-12-25)

Exact values beyond the OEIS frontier, with the two jump points located
exactly:

| N    | g(N) | note |
|------|------|------|
| 1011 | 34   | extends the known 924–1000 plateau |
| 1012 | 35   | **jump to 35 occurs exactly at N = 1012** |
| 1091 | 35   | |
| 1092 | 36   | **jump to 36 occurs exactly at N = 1092** (36-set below has max pairwise lcm 1092; g(1091)=35 and monotonicity give exactness) |
| 1103 | 36   | |
| 1104 | 36   | |

By monotonicity of g: g(N) = 34 for 1001 ≤ N ≤ 1011, g(N) = 35 for
1012 ≤ N ≤ 1091, and g(N) = 36 for 1092 ≤ N ≤ 1104.

Optimal sets (`data/result_<N>.json`):
- N=1011 (34): [1..24, 26,28,30,32,34,36,38,40,42,46], max pairwise lcm 966.
- N=1012 (35): [1..24, 26,28,30,32,34,36,38,40,42,44,46], max pairwise lcm 1012.
- N=1091 (35): [1..22, 24,26,28,30,32,34,36,38,40,42,44,48,56], max pairwise lcm 1064.
- N=1092–1104 (36): [1..22, 24,26,28,30,32,34,36,38,40,42,44,48,52,56],
  max pairwise lcm 1092 (tight pair (21,52)).

## Method (primary formulation, `solve441.py`)

Binary ILP (HiGHS 1.2.0 via `scipy.optimize.milp`, `mip_rel_gap = 0`)
using two reductions, both proved here:

1. **A divisor-closed optimal set exists.** Take an optimal A of minimum
   sum. If a ∈ A and d | a, d < a, d ∉ A, replacing a by d keeps every
   pairwise lcm dividing the old one (hence ≤ N), keeps |A|, and lowers
   the sum — contradiction. So x_a ≤ x_{a/p} for **every** prime p | a is
   valid without loss of optimality. (Using only the smallest prime
   factor is insufficient; an early pilot with that bug produced a bogus
   51-element "optimum" at N=1000 and was discarded.)
2. **Divisor-minimal conflicts suffice.** With divisor-closedness, a
   conflict x_a + x_b ≤ 1 (lcm(a,b) > N) is redundant if some proper
   divisor a₀ | a already conflicts with b, since x_a ≤ x_{a₀}; similarly
   for b. Only conflicts minimal under removing any prime factor from
   either coordinate are imposed (16,661 of 499,661 conflicts at N=1011).

Solver logs (`logs/`) show primal bound = dual bound, gap 0%, 1 node at
each N (N=1011: 87.8 s; N=1012: 53.7 s; N=1091: 179.8 s; N=1103: 77.6 s;
N=1104: 106.2 s). The same formulation independently reproduced the OEIS
frontier g(1000) = 34 and g(336) = 21 in pilots.

## Adversarial verification

- **Second independent upper-bound proof** (`second441b.py`): no
  divisor-closed assumption and no minimal-conflict reduction. To rule
  out a feasible A with |A| ≥ K (K = claimed optimum + 1): if some
  a ∈ A has a > N/2, every b ∈ A divides a (lcm(a,b) is a multiple of a,
  so equals a or is ≥ 2a > N), giving |A| ≤ τ(a) ≤ 32 < K for a ≤ 1104
  (`verify441.py` checks max τ(a) = 32). Hence A ⊆ [1, N/2], and every
  a ∈ A has ≥ K−1 compatible partners in A, so iteratively deleting
  vertices with < K−1 compatible partners among survivors never deletes
  a vertex of A. Maximising over the 61–67 survivors with **all**
  conflict pairs imposed gave optima 34 (N=1011, K=35), 34 (N=1012,
  K=36), 35 (N=1091, K=36), 36 (N=1104, K=37) — all < K, proving the
  claimed upper bounds independently (`data/secondb_result_<N>.json`,
  `logs/second441b.log`).
- **Unpruned all-conflict formulation** (`second441.py`, variables
  a ≤ N/2, all conflict pairs): validated at N=336, reproducing
  g(336) = 21 with the OEIS set (`data/second_result_336.json`). At
  N=1011 (119,787 rows) HiGHS presolve did not finish within the time
  budget on this shared machine, so that run was stopped and replaced by
  the pruned version above; no claim rests on it.
- **Set verifier** (`verify441.py`): checks every claimed set against the
  full pairwise-lcm condition (not only minimal conflicts), verifies the
  36-set at N=1092, and includes negative controls: adding 44 or 25 to
  the N=1011 set is rejected (lcm(23,44)=1012 > 1011), and the 36-set at
  N=1091 is rejected (lcm(21,52)=1092 > 1091).
- **Clean-copy run:** package copied to a fresh directory;
  `verify441.py` and a fresh `second441b.py 1012:36` run executed there.

Caveat: exactness of the upper bounds rests on HiGHS's branch-and-bound
dual bound in two independently coded formulations; no independently
checkable proof certificate (e.g. DRAT) is included.

## Novelty check (2026-12-25)

- erdosproblems.com/441 and erdosproblemaday.com/problem/441: statement
  as above, no prize; second question disproved, asymptotic known; exact
  g(N) not determined in general. No exact values beyond N=1000 listed.
- OEIS A068509 (internal page retrieved 2026-12-25, last modified
  2026-05-30): data through n=85; Links give Marshall's table n=1..1000.
  The b-file https://oeis.org/A068509/b068509.txt was retrieved in full
  on 2026-12-25: g=34 for 924–1000 and it stops at "1000 34".
- Zenodo site searches on 2026-12-25 for "Erdős Problem #441" / lcm
  exact values returned only unrelated records; no #441 exact-value
  deposit found.
- erdosproblemaday site searches on 2026-12-25 found the #441 problem
  page only; no exact-value submission. December 2026 activity found is
  Lean formalisation of the known bounds/disproof, not new exact values.
- Exact-value web searches ("A068509" 1011/1012/1091/1092) on 2026-12-25
  returned only the OEIS entry (table to 1000).

Conclusion: g(1011)=34, g(1012)=35, g(1091)=35, g(1092)=36,
g(1103)=g(1104)=36 and the two exact jump points appear to be new. If any
value turns out to have been recorded elsewhere, it should be relabelled
as an independent confirmation.

## Files and run instructions

- `solve441.py` — primary ILP: `python3 solve441.py 1011 1012`
  (writes `result_<N>.json`; needs numpy/scipy).
- `second441b.py` — independent pruned upper-bound check:
  `python3 second441b.py 1011:35 1012:36 1091:36 1104:37`.
- `second441.py` — unpruned all-conflict formulation (validation at 336).
- `verify441.py` — set verifier + negative controls: `python3 verify441.py`.
- `data/` — result JSONs. `logs/` — HiGHS logs. `SHA256SUMS` — hashes.

## Disclosure

Produced with AI assistance (Muse (Meta) Spark 1.3) under the direction of
David Balsa, who authorized the work and did not personally check the
computation. Not peer reviewed. See `SUBMISSION.md`.
