"""Shortest paths, simulated. The Network Scientist.

Two small models, both standalone, no extra packages needed:
1. A toy town: a grid of 8 by 8 street corners. Most blocks take 2 minutes,
   one fast avenue takes 1 minute a block, and a school zone along the top
   street takes 4. Find the fastest drive from the bottom-left corner to the
   top-right corner. The "ripple" (Dijkstra's algorithm) locks in the nearest
   corner first and grows outward.
2. Three pantries around a lake: which one is "closest" depends on what you
   measure: straight-line miles, road miles, or minutes.

Every number in the videos comes from here.
"""
import heapq, math

# ---------- Model 1: the toy town ----------
N = 8                                  # 8 by 8 street corners
START, GOAL = (0, 0), (N - 1, N - 1)
AVENUE_X = 2                           # the north-south avenue
STREET, AVENUE, SCHOOL = 2, 1, 4       # minutes per block


def block_minutes(a, b):
    (x1, y1), (x2, y2) = a, b
    if x1 == x2 == AVENUE_X:
        return AVENUE
    if y1 == y2 == N - 1 and min(x1, x2) >= AVENUE_X:
        return SCHOOL
    return STREET


def town():
    """Adjacency dict {corner: {neighbor: minutes}}; every street runs both ways."""
    G = {}
    for x in range(N):
        for y in range(N):
            for dx, dy in ((1, 0), (0, 1)):
                a, b = (x, y), (x + dx, y + dy)
                if b[0] < N and b[1] < N:
                    w = block_minutes(a, b)
                    G.setdefault(a, {})[b] = w
                    G.setdefault(b, {})[a] = w
    return G


def dijkstra(G, s, goal=None):
    """The ripple. Returns (distances, previous corner, lock-in order)."""
    dist, prev, order, locked = {s: 0}, {}, [], set()
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u in locked:
            continue
        locked.add(u)
        order.append((u, d))
        if u == goal:
            break
        for v, w in G[u].items():
            if d + w < dist.get(v, math.inf):
                dist[v], prev[v] = d + w, u
                heapq.heappush(pq, (d + w, v))
    return dist, prev, order


def path_to(prev, s, t):
    p = [t]
    while p[-1] != s:
        p.append(prev[p[-1]])
    return p[::-1]


def minutes(G, path):
    return sum(G[a][b] for a, b in zip(path, path[1:]))


def avenue_all_the_way():
    """The obvious plan: get on the avenue, ride it to the top, then turn right."""
    p = [(x, 0) for x in range(AVENUE_X + 1)]
    p += [(AVENUE_X, y) for y in range(1, N)]
    p += [(x, N - 1) for x in range(AVENUE_X + 1, N)]
    return p


def back_streets_only():
    """Any route that skips both the avenue and the school zone: right along the bottom, up the right side."""
    return [(x, 0) for x in range(N)] + [(N - 1, y) for y in range(1, N)]


def count_routes(n):
    """Brute force: routes between opposite corners of an n by n grid that never revisit a corner (OEIS A007764)."""
    seen = [[False] * n for _ in range(n)]
    total = 0
    def walk(x, y):
        nonlocal total
        if (x, y) == (n - 1, n - 1):
            total += 1
            return
        seen[x][y] = True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, y + dy
            if 0 <= a < n and 0 <= b < n and not seen[a][b]:
                walk(a, b)
        seen[x][y] = False
    walk(0, 0)
    return total


OEIS_A007764 = {2: 2, 3: 12, 4: 184, 5: 8512, 6: 1262816, 7: 575780564, 8: 789360053252}


def town_summary():
    G = town()
    dist, prev, order = dijkstra(G, START, GOAL)
    best = path_to(prev, START, GOAL)
    return {
        "best_minutes": dist[GOAL], "best_path": best,
        "avenue_all_the_way": minutes(G, avenue_all_the_way()),
        "back_streets_only": minutes(G, back_streets_only()),
        "corners_locked": len(order), "corners_total": N * N,
        "routes_8x8": OEIS_A007764[8],
        "routes_toward_goal_only": math.comb(2 * (N - 1), N - 1),
    }


# ---------- Model 2: three pantries around a lake ----------
# Coordinates in miles. Home sits on the west shore. A lake fills the gap to the east.
# Back roads: 30 mph (2 min a mile). Highway: 60 mph (1 min a mile).
PLACES = {"home": (0, 0), "A": (3, 0), "B": (-1, 8), "C": (0, -8),
          "south_corner": (0, -5), "lake_se": (3, -5), "on_ramp": (-1, 0)}
ROADS = [  # (from, to, miles, mph)
    ("home", "south_corner", 5, 30), ("south_corner", "lake_se", 3, 30), ("lake_se", "A", 5, 30),
    ("south_corner", "C", 3, 30),
    ("home", "on_ramp", 1, 30), ("on_ramp", "B", 8, 60),
]
PANTRIES = ("A", "B", "C")


def lake_graph(weight):
    G = {}
    for a, b, mi, mph in ROADS:
        w = mi if weight == "miles" else mi / mph * 60
        G.setdefault(a, {})[b] = w
        G.setdefault(b, {})[a] = w
    return G


def lake_summary():
    out = {}
    dm, _, _ = dijkstra(lake_graph("miles"), "home")
    dt, _, _ = dijkstra(lake_graph("minutes"), "home")
    for p in PANTRIES:
        out[p] = {"crow_miles": math.dist(PLACES["home"], PLACES[p]),
                  "road_miles": dm[p], "minutes": dt[p]}
    out["closest_by"] = {k: min(PANTRIES, key=lambda p: out[p][k]) for k in ("crow_miles", "road_miles", "minutes")}
    return out


if __name__ == "__main__":
    t = town_summary()
    print("== Toy town (8 by 8 corners) ==")
    print(f"Routes corner to corner, never revisiting a corner: {t['routes_8x8']:,}")
    print(f"Routes if you only ever move toward the goal: {t['routes_toward_goal_only']:,}")
    print(f"Avenue all the way: {t['avenue_all_the_way']} min")
    print(f"Back streets only: {t['back_streets_only']} min")
    print(f"Fastest (the ripple): {t['best_minutes']} min, {t['corners_locked']} of {t['corners_total']} corners locked")
    print("Fastest route:", " > ".join(f"{x},{y}" for x, y in t["best_path"]))
    l = lake_summary()
    print("\n== Three pantries around a lake ==")
    for p in PANTRIES:
        r = l[p]
        print(f"Pantry {p}: straight line {r['crow_miles']:.2f} mi, road {r['road_miles']:.0f} mi, {r['minutes']:.0f} min")
    print("Closest by:", l["closest_by"])
