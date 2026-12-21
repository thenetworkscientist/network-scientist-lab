"""Case file, shortest paths layer: how wrong was the crow?

Same need, same 12 county-seat candidates, same three hubs as the facility
location layer (case_model.py). The only change: distance. Straight-line miles
are swapped for real road miles and free-flow drive minutes from
data/drive_matrix.csv (pull_roads.py).
"""
import csv, itertools, pathlib
import numpy as np
from case_model import matrix, P_HUBS

DATA = pathlib.Path(__file__).parent / "data"
CAPS_MIN = [90, 80, 70, 60]


def road_matrices(weight="need"):
    tr, seats, W, D_crow = matrix(weight)
    gi = {r["geoid"]: i for i, r in enumerate(tr)}
    sj = {s["seat"]: j for j, s in enumerate(seats)}
    M = np.full(D_crow.shape, np.nan); T = np.full(D_crow.shape, np.nan)
    with open(DATA / "drive_matrix.csv") as f:
        for r in csv.DictReader(f):
            if r["geoid"] in gi:
                M[gi[r["geoid"]], sj[r["seat"]]] = float(r["road_miles"])
                T[gi[r["geoid"]], sj[r["seat"]]] = float(r["minutes"])
    assert not np.isnan(M).any() and not np.isnan(T).any(), "drive_matrix.csv is missing a tract or seat"
    return tr, seats, W, D_crow, M, T


def plans(D, W, seats, p=P_HUBS):
    rows = []
    for c in itertools.combinations(range(len(seats)), p):
        d = D[:, c].min(axis=1)
        rows.append(dict(idx=c, hubs=[seats[j]["seat"] for j in c],
                         avg=float((W * d).sum() / W.sum()), worst=float(d.max())))
    return rows


def best(rows, cap=None):
    ok = [r for r in rows if cap is None or r["worst"] <= cap]
    return min(ok, key=lambda r: r["avg"]) if ok else None


def summary(weight="need"):
    tr, seats, W, Dc, M, T = road_matrices(weight)
    detour = (M / np.maximum(Dc, 0.25)).ravel()           # road miles per crow mile, every tract x seat
    near_c, near_t = Dc.argmin(axis=1), T.argmin(axis=1)  # nearest seat by crow vs by minutes
    crow_rows, min_rows = plans(Dc, W, seats), plans(T, W, seats)
    crow_pick = best(crow_rows)
    same_plan_in_minutes = next(r for r in min_rows if r["idx"] == crow_pick["idx"])
    out = {
        "detour_median": float(np.median(detour)), "detour_p90": float(np.percentile(detour, 90)),
        "nearest_seat_changes_share_need": float(W[near_c != near_t].sum() / W.sum()),
        "nearest_seat_changes_tracts": int((near_c != near_t).sum()),
        "crow_plan": crow_pick, "crow_plan_in_minutes": same_plan_in_minutes,
        "minutes_plan": best(min_rows),
        "caps": {T_: best(min_rows, T_) for T_ in CAPS_MIN},
        "fairest_minutes": min(min_rows, key=lambda r: (r["worst"], r["avg"])),
    }
    return out


if __name__ == "__main__":
    s = summary()
    print(f"Detour index (road miles / straight miles), all tract-seat pairs: median {s['detour_median']:.2f}, 90th percentile {s['detour_p90']:.2f}")
    print(f"Nearest county seat changes for {s['nearest_seat_changes_tracts']} tracts ({s['nearest_seat_changes_share_need']:.1%} of need)")
    cp, cm, mp = s["crow_plan"], s["crow_plan_in_minutes"], s["minutes_plan"]
    print(f"Crow's best plan: {' + '.join(cp['hubs'])}: avg {cp['avg']:.1f} mi, farthest {cp['worst']:.1f} mi")
    print(f"  same plan on real roads: avg {cm['avg']:.1f} min, farthest {cm['worst']:.1f} min")
    print(f"Best plan in drive minutes: {' + '.join(mp['hubs'])}: avg {mp['avg']:.1f} min, farthest {mp['worst']:.1f} min"
          f" ({'same' if mp['idx'] == cp['idx'] else 'DIFFERENT'} sites)")
    for T_, r in s["caps"].items():
        if r is None:
            print(f"Farthest capped at {T_} min: no three-seat plan reaches every tract within {T_} min")
        else:
            print(f"Farthest capped at {T_} min: {' + '.join(r['hubs'])}: avg {r['avg']:.1f} min ({r['avg']/mp['avg']-1:+.0%}), farthest {r['worst']:.1f}")
    f = s["fairest_minutes"]
    print(f"Fairest in minutes: {' + '.join(f['hubs'])}: avg {f['avg']:.1f} min ({f['avg']/mp['avg']-1:+.0%}), farthest {f['worst']:.1f}")
