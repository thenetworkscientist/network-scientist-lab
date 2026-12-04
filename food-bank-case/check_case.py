"""Three-way check for the Case file numbers (run on the Mac after pull_data.py).

1. Brute force: case_model.py tries all 220 three-seat plans.
2. Formula: the same p-median as an integer program (PuLP/CBC).
3. Independent run: a separate JavaScript implementation on the same Census
   query (Nov 30, 2026); its results are recorded below. Python must match
   them within 0.1 mile (coordinates were rounded slightly differently).
"""
import numpy as np, pulp
from case_model import summary, matrix

EXPECTED = {  # from the independent run, Nov 30, 2026
    "need":   {"best": (["Cooper", "McKinney", "Dallas"], 13.28, 63.9),
               "cap60": (["Bonham", "Waxahachie", "Dallas"], 15.03, 58.0),
               "fairest": (["Cooper", "Waxahachie", "McKinney"], 20.72, 45.8)},
    "people": {"best": (["Rockwall", "McKinney", "Dallas"], 13.13, 82.6)},
}
ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS  " if cond else "FAIL  ") + name)

for weight, exp in EXPECTED.items():
    s = summary(weight=weight)
    got = {"best": s["shortest_average"], "fairest": s["smallest_worst"], "cap60": s["caps"].get(60)}
    for key, (hubs, avg, worst) in exp.items():
        r = got[key]
        check(f"{weight} {key}: hubs {hubs}", set(r["hubs"]) == set(hubs))
        check(f"{weight} {key}: avg {r['avg']:.2f} vs {avg}", abs(r["avg"] - avg) < 0.1)
        check(f"{weight} {key}: farthest {r['worst']:.1f} vs {worst}", abs(r["worst"] - worst) < 0.1)
    tr, seats, W, D = matrix(weight)
    n, m = D.shape; w = W / W.sum()
    prob = pulp.LpProblem("pm", pulp.LpMinimize)
    y = [pulp.LpVariable(f"y{j}", cat="Binary") for j in range(m)]
    x = {(i, j): pulp.LpVariable(f"x{i}_{j}", lowBound=0) for i in range(n) for j in range(m)}
    prob += pulp.lpSum(w[i] * D[i, j] * x[i, j] for (i, j) in x)
    for i in range(n): prob += pulp.lpSum(x[i, j] for j in range(m)) == 1
    for (i, j) in x: prob += x[i, j] <= y[j]
    prob += pulp.lpSum(y) == 3
    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    check(f"{weight} best: integer program {pulp.value(prob.objective):.4f} = brute force {s['shortest_average']['avg']:.4f}",
          abs(pulp.value(prob.objective) - s["shortest_average"]["avg"]) < 1e-6)
print("\nAll checks passed." if ok else "\nSOME CHECKS FAILED.")
