"""Case file, facility location layer: where would three hubs go?

Need: each tract's Census 2020 population times its county's food-insecurity
rate (Feeding America Map the Meal Gap, May 2025 release, as printed by the
food bank; data/county_food_insecurity.csv). WEIGHT = "people" runs the same
model counting every resident equally, for comparison.
Candidate hubs: the 12 county seats. Distance: straight-line miles
(the shortest paths layer swaps in real drive times).
"""
import csv, itertools, math, pathlib
import numpy as np

DATA = pathlib.Path(__file__).parent / "data"
P_HUBS = 3
WEIGHT = "need"  # or "people"
CAPS_MILES = [80, 70, 60, 50]


def load():
    with open(DATA / "tracts_2020.csv") as f:
        tr = [r for r in csv.DictReader(f) if int(r["pop2020"]) > 0]
    with open(DATA / "county_seats.csv") as f:
        seats = list(csv.DictReader(f))
    with open(DATA / "county_food_insecurity.csv") as f:
        rate = {r["county"]: float(r["fi_rate"]) for r in csv.DictReader(f)}
    return tr, seats, rate


def haversine_miles(lat1, lon1, lat2, lon2):
    R = 3958.8
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl, dn = p2 - p1, np.radians(lon2 - lon1)
    h = np.sin(dl / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dn / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(h))


def matrix(weight=WEIGHT):
    tr, seats, rate = load()
    lat = np.array([float(r["lat"]) for r in tr])[:, None]
    lon = np.array([float(r["lon"]) for r in tr])[:, None]
    slat = np.array([float(s["lat"]) for s in seats])[None, :]
    slon = np.array([float(s["lon"]) for s in seats])[None, :]
    W = np.array([int(r["pop2020"]) * (rate[r["county"]] if weight == "need" else 1.0) for r in tr])
    return tr, seats, W, haversine_miles(lat, lon, slat, slon)


def plans(p=P_HUBS, weight=WEIGHT):
    tr, seats, W, D = matrix(weight)
    rows = []
    for c in itertools.combinations(range(len(seats)), p):
        d = D[:, c].min(axis=1)
        rows.append(dict(hubs=[seats[j]["seat"] for j in c], avg=float((W * d).sum() / W.sum()),
                         worst=float(d.max()), worst_tract=tr[int(d.argmax())]["geoid"],
                         beyond30=float(W[d > 30].sum() / W.sum())))
    return rows


def summary(p=P_HUBS, weight=WEIGHT):
    rows = plans(p, weight)
    pm = min(rows, key=lambda r: r["avg"])
    out = {"shortest_average": pm, "caps": {}}
    for T in CAPS_MILES:
        ok = [r for r in rows if r["worst"] <= T]
        if ok:
            out["caps"][T] = min(ok, key=lambda r: r["avg"])
    out["smallest_worst"] = min(rows, key=lambda r: (r["worst"], r["avg"]))
    return out


def line(label, r, base):
    return (f"{label}: {' + '.join(r['hubs'])}: avg {r['avg']:.1f} mi ({r['avg']/base-1:+.0%}), "
            f"farthest {r['worst']:.1f} mi, {r['beyond30']:.1%} beyond 30 mi")


if __name__ == "__main__":
    for weight in ("need", "people"):
        print(f"\n== weighted by {weight} ==")
        s = summary(weight=weight)
        base = s["shortest_average"]["avg"]
        print(line("Shortest average", s["shortest_average"], base))
        for T, r in s["caps"].items():
            print(line(f"Farthest capped at {T} mi", r, base))
        print(line("Smallest possible farthest", s["smallest_worst"], base))
