"""Three-way check for every number the video and article use.

1. Formula: the median rule for the road; an integer program (PuLP/CBC) for the county.
2. Simulation: a swap heuristic (Teitz and Bart, 1968) from 200 random starts.
3. Brute force: every spot on a fine grid for the road; every 3-hub plan for the county.
"""
import numpy as np
import pulp
from location_model import (HOUSES_KM, ROAD_KM, total_trip, road_summary,
                            build_county, fairness_curve, score, P_HUBS, CAPS)

ok = True
def check(name, a, b, tol=1e-6):
    global ok
    good = abs(a - b) <= tol
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  {name}: {a:.4f} vs {b:.4f}")

# ---- Road ----
r = road_summary()
check("road: median rule = brute-force best spot", r["median_house_km"], r["brute_force_best_km"], 1e-3)
check("road: total from middle of road (hand: 9+8+7+6+5+4+4+7+10)", r["total_from_middle"], 60)
check("road: total from middle house (hand: 4+3+2+1+0+1+9+12+15)", r["total_from_median"], 47)
check("road: total from average spot (hand: 7+6+5+4+3+2+6+9+12)", r["total_from_mean"], 54)

# ---- County ----
P, W, C, D = build_county()
w = W / W.sum()
f = fairness_curve(D, W)

def ilp(cap=None):
    n, m = D.shape
    prob = pulp.LpProblem("pmedian", pulp.LpMinimize)
    y = [pulp.LpVariable(f"y{j}", cat="Binary") for j in range(m)]
    allowed = [[j for j in range(m) if cap is None or D[i, j] <= cap + 1e-9] for i in range(n)]
    x = {(i, j): pulp.LpVariable(f"x{i}_{j}", lowBound=0) for i in range(n) for j in allowed[i]}
    prob += pulp.lpSum(w[i] * D[i, j] * x[i, j] for (i, j) in x)
    for i in range(n):
        prob += pulp.lpSum(x[i, j] for j in allowed[i]) == 1
    for (i, j) in x:
        prob += x[i, j] <= y[j]
    prob += pulp.lpSum(y) == P_HUBS
    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    return pulp.value(prob.objective)

def swap_heuristic(cap=None, starts=200, seed=1):
    rng = np.random.default_rng(seed)
    m = D.shape[1]; best = np.inf
    def obj(c):
        a, wst, _ = score(D, W, c)
        return a if (cap is None or wst <= cap + 1e-9) else a + 1e3 * (wst - cap)
    for _ in range(starts):
        cur = list(rng.choice(m, P_HUBS, replace=False)); val = obj(cur); improved = True
        while improved:
            improved = False
            for k in range(P_HUBS):
                for j in range(m):
                    if j in cur: continue
                    cand = cur.copy(); cand[k] = j; v = obj(cand)
                    if v < val - 1e-12:
                        cur, val, improved = cand, v, True
        best = min(best, val)
    return best

check("county: shortest average, brute force vs integer program", f["pmedian"]["avg"], ilp(), 1e-6)
check("county: shortest average, brute force vs swap heuristic", f["pmedian"]["avg"], swap_heuristic(), 1e-6)
for T in CAPS:
    if T in f["caps"]:
        b = f["caps"][T]["avg"]
        check(f"county: cap {T} min, brute force vs integer program", b, ilp(T), 1e-6)
        check(f"county: cap {T} min, brute force vs swap heuristic", b, swap_heuristic(T), 1e-6)

# Smallest possible worst trip (the p-center): lowest cap with a feasible plan.
def pcenter_ilp():
    """Smallest worst trip by the covering formula: the smallest distance r such
    that some 3 sites put every place within r (a set-cover integer program,
    checked at every distinct distance by bisection)."""
    radii = np.unique(D)
    def feasible(r):
        n, m = D.shape
        prob = pulp.LpProblem("cover", pulp.LpMinimize)
        y = [pulp.LpVariable(f"y{j}", cat="Binary") for j in range(m)]
        prob += pulp.lpSum(y)
        for i in range(n):
            prob += pulp.lpSum(y[j] for j in range(m) if D[i, j] <= r) >= 1
        prob.solve(pulp.PULP_CBC_CMD(msg=0))
        return pulp.LpStatus[prob.status] == "Optimal" and pulp.value(prob.objective) <= P_HUBS + 1e-9
    lo, hi = 0, len(radii) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(radii[mid]): hi = mid
        else: lo = mid + 1
    return float(radii[lo])

def pcenter_swap(starts=200, seed=2):
    rng = np.random.default_rng(seed); m = D.shape[1]; best = np.inf
    for _ in range(starts):
        cur = list(rng.choice(m, P_HUBS, replace=False)); val = score(D, W, cur)[1]; improved = True
        while improved:
            improved = False
            for k in range(P_HUBS):
                for j in range(m):
                    if j in cur: continue
                    cand = cur.copy(); cand[k] = j; v = score(D, W, cand)[1]
                    if v < val - 1e-12: cur, val, improved = cand, v, True
        best = min(best, val)
    return best

check("county: smallest worst trip, brute force vs integer program", f["pcenter"]["worst"], pcenter_ilp(), 1e-4)
check("county: smallest worst trip, brute force vs swap heuristic", f["pcenter"]["worst"], pcenter_swap(), 1e-6)

print("\nAll checks passed." if ok else "\nSOME CHECKS FAILED.")
