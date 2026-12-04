"""Facility location, simulated. The Network Scientist.

Two small models, both standalone:
1. Nine houses on one road: the best single spot for total travel is the
   middle house (the median), not the middle of the road, and not the
   average spot (the "center of gravity").
2. A toy county: one city, two towns, 30 villages. Place 3 hubs.
   Plan A minimizes the average trip (the p-median problem).
   Plan B caps the longest trip at T minutes, then minimizes the average
   (a coverage constraint). The "price of fairness" curve shows the average
   trip for each cap.

Distances are straight lines in miles. At 60 mph, 1 mile is 1 minute, so the
numbers are read as minutes. The toy county is 100 by 100 miles,
about the size of a 12-county food bank service area (9,200 square miles). Every number in the video comes from here.
"""
import itertools
import numpy as np

# ---------- Model 1: nine houses on one road ----------
ROAD_KM = 20  # miles (name kept for the code)
HOUSES_KM = np.array([1, 2, 3, 4, 5, 6, 14, 17, 20], dtype=float)  # six bunched west, three spread east


def total_trip(spot, houses=HOUSES_KM):
    return float(np.abs(houses - spot).sum())


def road_summary():
    middle = ROAD_KM / 2
    median = float(np.median(HOUSES_KM))
    mean = float(HOUSES_KM.mean())
    grid = np.linspace(0, ROAD_KM, 20001)
    best_on_grid = float(grid[np.argmin([total_trip(s) for s in grid])])
    return {
        "middle_of_road_km": middle, "total_from_middle": total_trip(middle),
        "median_house_km": median, "total_from_median": total_trip(median),
        "mean_km": mean, "total_from_mean": total_trip(mean),
        "brute_force_best_km": best_on_grid,
    }


# ---------- Model 2: toy county ----------
SEED = 7
P_HUBS = 3
CITY = dict(cx=35, cy=40, n=60, sd=5, pop=600_000)
TOWN_A = dict(cx=70, cy=70, n=20, sd=3, pop=120_000)
TOWN_B = dict(cx=75, cy=20, n=20, sd=3, pop=100_000)
VILLAGES = dict(n=30, pop_each=2_000)
GRID_STEP = 10  # candidate hub sites every 10 miles


def build_county(seed=SEED):
    rng = np.random.default_rng(seed)
    pts, pop = [], []
    for c in (CITY, TOWN_A, TOWN_B):
        xy = rng.normal([c["cx"], c["cy"]], c["sd"], (c["n"], 2))
        pts.extend(xy)
        pop.extend([c["pop"] / c["n"]] * c["n"])
    v = rng.uniform(0, 100, (VILLAGES["n"], 2))
    pts.extend(v)
    pop.extend([VILLAGES["pop_each"]] * VILLAGES["n"])
    P = np.clip(np.array(pts), 0, 100)
    W = np.array(pop, dtype=float)
    g = np.arange(GRID_STEP / 2, 100, GRID_STEP)
    C = np.array([(x, y) for x in g for y in g], dtype=float)
    D = np.linalg.norm(P[:, None, :] - C[None, :, :], axis=2)
    return P, W, C, D


def score(D, W, combo):
    d = D[:, list(combo)].min(axis=1)
    return float((W * d).sum() / W.sum()), float(d.max()), d


def all_plans(D, W, p=P_HUBS):
    """Brute force: every p-hub plan. Returns arrays (avg, worst) and combos."""
    combos = list(itertools.combinations(range(D.shape[1]), p))
    avg = np.empty(len(combos)); worst = np.empty(len(combos))
    for i, c in enumerate(combos):
        avg[i], worst[i], _ = score(D, W, c)
    return avg, worst, combos


CAPS = [55, 50, 45, 40, 35]


def fairness_curve(D, W, p=P_HUBS):
    avg, worst, combos = all_plans(D, W, p)
    i0 = int(np.argmin(avg))
    out = {"pmedian": {"avg": avg[i0], "worst": worst[i0], "combo": combos[i0]}, "caps": {}}
    for T in CAPS:
        ok = worst <= T + 1e-9
        if ok.any():
            j = int(np.flatnonzero(ok)[np.argmin(avg[ok])])
            out["caps"][T] = {"avg": avg[j], "worst": worst[j], "combo": combos[j]}
    jc = int(np.lexsort((avg, worst))[0])  # smallest worst trip, ties by average
    out["pcenter"] = {"avg": avg[jc], "worst": worst[jc], "combo": combos[jc]}
    return out


if __name__ == "__main__":
    r = road_summary()
    print("Nine houses:")
    for k, v in r.items():
        print(f"  {k}: {v:.2f}")
    P, W, C, D = build_county()
    print(f"\nToy county: {len(P)} places, {W.sum():,.0f} people, city share {CITY['pop']/W.sum():.0%}")
    f = fairness_curve(D, W)
    pm = f["pmedian"]
    print(f"  Shortest average trip: avg {pm['avg']:.1f} min, worst {pm['worst']:.1f} min, hubs {C[list(pm['combo'])].tolist()}")
    for T, s in f["caps"].items():
        print(f"  Cap worst at {T}: avg {s['avg']:.1f} min ({s['avg']/pm['avg']-1:+.0%}), worst {s['worst']:.1f}")
    pc = f["pcenter"]
    print(f"  Smallest possible worst trip: {pc['worst']:.1f} min, avg {pc['avg']:.1f}")
