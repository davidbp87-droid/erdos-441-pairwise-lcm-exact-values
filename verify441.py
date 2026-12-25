"""Independent checker: every claimed set satisfies lcm(a,b) <= N for all
pairs (full condition, not just minimal conflicts), with negative controls.
Also verifies max tau(a) <= 32 for a <= 1104 (used by second441.py).
Usage: python3 verify441.py [data-dir]"""
import json, math, sys, glob, os

def check(N, S):
    assert S == sorted(set(S)) and all(1 <= a <= N for a in S), (N, S)
    mx, arg = 0, None
    for i, a in enumerate(S):
        for b in S[i:]:
            l = a * b // math.gcd(a, b)
            if l > mx:
                mx, arg = l, (a, b)
            assert l <= N, (N, a, b, l)
    return mx, arg

def main():
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "data")
    for f in sorted(glob.glob(os.path.join(d, "*result_*.json"))):
        r = json.load(open(f))
        print(os.path.basename(f), r["N"], "obj", r["obj"], "len", len(r["set"]),
              "maxlcm", check(r["N"], r["set"]))
        assert r["obj"] == len(r["set"])
    S = json.load(open(os.path.join(d, "result_1011.json")))["set"]
    for bad in [sorted(S + [44]), sorted(S + [25])]:
        try:
            check(1011, bad)
            print("NEGATIVE CONTROL FAILED", bad)
            sys.exit(1)
        except AssertionError as e:
            print("negative control rejected", e)
    S36 = json.load(open(os.path.join(d, "result_1103.json")))["set"]
    print("36-set at N=1092 maxlcm", check(1092, S36))
    try:
        check(1091, S36)
        print("NEGATIVE CONTROL FAILED 36-set@1091")
        sys.exit(1)
    except AssertionError as e:
        print("negative control rejected 36-set@1091", e)
    mx = max(sum(1 for dd in range(1, a + 1) if a % dd == 0) for a in range(1, 1105))
    print("max tau(a) for a<=1104:", mx)
    assert mx <= 32
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
