"""Three-way check for the shortest paths layer.

The same frozen road graph, three ways, from every county seat:
1. NetworkX's Dijkstra (what pull_roads.py used to write drive_matrix.csv).
2. SciPy's compiled shortest-path routine on the same graph as a sparse matrix.
3. Our own ripple (a plain heap Dijkstra, 20 lines).
Plus: road miles are never shorter than straight-line miles (a sanity floor).
"""
import csv, gzip, heapq, math, pathlib, shutil, tempfile
import numpy as np
import networkx as nx
import osmnx as ox
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra as sp_dijkstra
from pull_roads import DATA, load_points, simple_digraph
from case_roads import road_matrices

ok = True
def check(name, good):
    global ok
    ok &= bool(good)
    print(f"{'PASS' if good else 'FAIL'}  {name}")


def own_ripple(adj, s):
    dist = {s: 0.0}; done = set(); pq = [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u in done:
            continue
        done.add(u)
        for v, w in adj[u]:
            if d + w < dist.get(v, math.inf):
                dist[v] = d + w; heapq.heappush(pq, (d + w, v))
    return dist


with tempfile.TemporaryDirectory() as tmp:
    g = pathlib.Path(tmp) / "g.graphml"
    with gzip.open(DATA / "roads_12_counties.graphml.gz", "rb") as fi, open(g, "wb") as fo:
        shutil.copyfileobj(fi, fo)
    G = ox.io.load_graphml(g)

tr, seats = load_points()
tnode = ox.distance.nearest_nodes(G, [float(r["lon"]) for r in tr], [float(r["lat"]) for r in tr])
snode = ox.distance.nearest_nodes(G, [float(s["lon"]) for s in seats], [float(s["lat"]) for s in seats])
saved = {}
with open(DATA / "drive_matrix.csv") as f:
    for r in csv.DictReader(f):
        saved[(r["geoid"], r["seat"])] = (float(r["road_miles"]), float(r["minutes"]))

for attr, col, scale in (("travel_time", 1, 60), ("length", 0, 1609.344)):
    H = simple_digraph(G, attr)
    nodes = list(H); ix = {n: i for i, n in enumerate(nodes)}
    A = csr_matrix(([d["w"] for _, _, d in H.edges(data=True)],
                    ([ix[u] for u, _ in H.edges()], [ix[v] for _, v in H.edges()])), shape=(len(nodes), len(nodes)))
    adj = {n: [(v, d["w"]) for v, d in H[n].items()] for n in nodes}
    worst_nx = worst_sp = worst_own = 0.0
    for s, sn in zip(seats, snode):
        d_nx = nx.single_source_dijkstra_path_length(H, sn, weight="w")
        d_sp = sp_dijkstra(A, directed=True, indices=ix[sn])
        d_own = own_ripple(adj, sn)
        for r, tn in zip(tr, tnode):
            ref = saved[(r["geoid"], s["seat"])][col]
            worst_nx = max(worst_nx, abs(d_nx[tn] / scale - ref))
            worst_sp = max(worst_sp, abs(d_sp[ix[tn]] - d_nx[tn]) / scale)
            worst_own = max(worst_own, abs(d_own[tn] - d_nx[tn]) / scale)
    unit = "min" if attr == "travel_time" else "mi"
    check(f"{attr}: drive_matrix.csv = NetworkX (max gap {worst_nx:.4f} {unit}, rounding only)", worst_nx <= 0.001)
    check(f"{attr}: SciPy = NetworkX (max gap {worst_sp:.2e} {unit})", worst_sp <= 1e-6)
    check(f"{attr}: own ripple = NetworkX (max gap {worst_own:.2e} {unit})", worst_own <= 1e-6)

_, _, _, Dc, M, T = road_matrices()
check(f"road miles >= straight-line miles minus snapping slack, every pair (min ratio {np.min(M / np.maximum(Dc, 0.25)):.2f})",
      np.all(M >= Dc - 2.0))
print("\nAll checks passed." if ok else "\nSOME CHECKS FAILED.")
