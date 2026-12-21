"""Three-way check for every number the videos and article use.

1. The ripple: Dijkstra's algorithm (path_model.dijkstra).
2. Two other exact methods: Bellman-Ford (relax every road, again and again)
   and Floyd-Warshall (every corner to every corner).
3. Brute force: search every route that never revisits a corner (with a bound
   that only skips routes already slower than the best found), and count
   routes on small grids by listing them all (matches OEIS A007764).
"""
import math, sys
from path_model import (town, dijkstra, town_summary, lake_graph, lake_summary,
                        count_routes, OEIS_A007764, START, GOAL, PANTRIES, PLACES)

sys.setrecursionlimit(10000)
ok = True
def check(name, a, b, tol=1e-9):
    global ok
    good = abs(a - b) <= tol
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  {name}: {a} vs {b}")


def bellman_ford(G, s):
    d = {v: math.inf for v in G}; d[s] = 0
    for _ in range(len(G) - 1):
        changed = False
        for u in G:
            for v, w in G[u].items():
                if d[u] + w < d[v]:
                    d[v] = d[u] + w; changed = True
        if not changed:
            break
    return d


def floyd_warshall(G):
    V = list(G); idx = {v: i for i, v in enumerate(V)}; n = len(V)
    D = [[0 if i == j else math.inf for j in range(n)] for i in range(n)]
    for u in G:
        for v, w in G[u].items():
            D[idx[u]][idx[v]] = min(D[idx[u]][idx[v]], w)
    for k in range(n):
        Dk = D[k]
        for i in range(n):
            Di, dik = D[i], D[i][k]
            if dik == math.inf:
                continue
            for j in range(n):
                if dik + Dk[j] < Di[j]:
                    Di[j] = dik + Dk[j]
    return lambda a, b: D[idx[a]][idx[b]]


def brute_force(G, s, t):
    best = [math.inf]; seen = {s}
    def walk(u, d):
        if d >= best[0]:
            return
        if u == t:
            best[0] = d; return
        for v, w in sorted(G[u].items(), key=lambda kv: kv[1]):
            if v not in seen:
                seen.add(v); walk(v, d + w); seen.discard(v)
    walk(s, 0)
    return best[0]


# ---- Town ----
G = town(); t = town_summary()
check("town: hand total of the fastest route (2+2 + 6x1 + 5x2 + 2)", t["best_minutes"], 2 + 2 + 6 * 1 + 5 * 2 + 2)
check("town: ripple = Bellman-Ford", t["best_minutes"], bellman_ford(G, START)[GOAL])
check("town: ripple = Floyd-Warshall", t["best_minutes"], floyd_warshall(G)(START, GOAL))
check("town: ripple = brute force over every route", t["best_minutes"], brute_force(G, START, GOAL))
check("town: avenue all the way (hand: 2+2 + 7x1 + 5x4)", t["avenue_all_the_way"], 2 + 2 + 7 + 20)
check("town: back streets only (hand: 14 blocks x 2)", t["back_streets_only"], 28)
check("town: every corner locked exactly once", t["corners_locked"], len({c for c, _ in dijkstra(G, START)[2]}))
bf = bellman_ford(G, START); d, _, _ = dijkstra(G, START)
check("town: ripple = Bellman-Ford at all 64 corners", max(abs(d[v] - bf[v]) for v in G), 0)
check("town: routes toward the goal only = C(14, 7)", t["routes_toward_goal_only"], math.comb(14, 7))

# ---- Route counts ----
for n in range(2, 7):
    check(f"routes on a {n} by {n} grid: listed one by one = OEIS A007764", count_routes(n), OEIS_A007764[n])

# ---- Lake ----
l = lake_summary()
check("lake A: straight line 3 mi", l["A"]["crow_miles"], 3)
check("lake A: road 5 + 3 + 5 = 13 mi", l["A"]["road_miles"], 13)
check("lake A: 13 mi at 30 mph = 26 min", l["A"]["minutes"], 26)
check("lake B: straight line sqrt(1 + 64)", l["B"]["crow_miles"], math.sqrt(65))
check("lake B: road 1 + 8 = 9 mi", l["B"]["road_miles"], 9)
check("lake B: 2 + 8 = 10 min", l["B"]["minutes"], 10)
check("lake C: straight line 8 mi", l["C"]["crow_miles"], 8)
check("lake C: road 5 + 3 = 8 mi", l["C"]["road_miles"], 8)
check("lake C: 8 mi at 30 mph = 16 min", l["C"]["minutes"], 16)
for k in ("miles", "minutes"):
    Gk = lake_graph(k); bfk = bellman_ford(Gk, "home"); fw = floyd_warshall(Gk)
    for p in PANTRIES:
        dj = dijkstra(Gk, "home")[0][p]
        check(f"lake {p} {k}: ripple = Bellman-Ford = Floyd-Warshall = brute force",
              max(abs(dj - bfk[p]), abs(dj - fw("home", p)), abs(dj - brute_force(Gk, "home", p))), 0)
check("closest by straight line is A, by road miles C, by minutes B",
      ["A", "C", "B"] == [l["closest_by"][k] for k in ("crow_miles", "road_miles", "minutes")], True)

print("\nAll checks passed." if ok else "\nSOME CHECKS FAILED.")
