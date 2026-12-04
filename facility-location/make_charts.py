"""Charts for the article and README. Numbers come from location_model.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from location_model import HOUSES_KM, ROAD_KM, road_summary, build_county, fairness_curve, CAPS

INK, CORAL, BLUE, YELLOW, GREY = "#1f2430", "#e8664f", "#3b6fb6", "#f2b632", "#9aa0a6"
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})

# fig1: nine houses on one road
r = road_summary()
fig, ax = plt.subplots(figsize=(10, 3.2))
ax.hlines(0, 0, ROAD_KM, color=GREY, lw=6, zorder=1)
ax.scatter(HOUSES_KM, np.zeros_like(HOUSES_KM), s=180, marker="s", color=INK, zorder=3, label="houses")
for x, lab, c, dy in [(r["middle_of_road_km"], f"middle of the road\n{r['total_from_middle']:.0f} miles of driving", GREY, 0.55),
                      (r["mean_km"], f"average spot\n{r["total_from_mean"]:.0f} miles", BLUE, -0.75),
                      (r["median_house_km"], f"middle house\n{r["total_from_median"]:.0f} miles", CORAL, 0.55)]:
    ax.scatter([x], [0], s=420, marker="v" if dy > 0 else "^", color=c, zorder=4)
    ax.annotate(lab, (x, 0), (x, dy), ha="center", va="center", color=c, fontsize=11, fontweight="bold")
ax.set_ylim(-1.2, 1.1); ax.set_yticks([]); ax.set_xlabel("miles along the road")
ax.set_title("Nine houses, one pantry: total driving from three spots", loc="left")
ax.spines["left"].set_visible(False)
fig.tight_layout(); fig.savefig("fig1_nine_houses.png", dpi=200); plt.close(fig)

# fig2: two maps
P, W, C, D = build_county()
f = fairness_curve(D, W)
fig, axes = plt.subplots(1, 2, figsize=(11, 5.6))
for ax, key, title in [(axes[0], "pmedian", "Shortest average trip"), (axes[1], "pcenter", "Shortest worst trip")]:
    s = f[key]; hubs = C[list(s["combo"])]
    d = D[:, list(s["combo"])].min(axis=1)
    ax.scatter(P[:, 0], P[:, 1], s=np.sqrt(W) / 3, c=d, cmap="YlOrRd", vmin=0, vmax=55, edgecolor="none", alpha=.9)
    ax.scatter(hubs[:, 0], hubs[:, 1], s=320, marker="*", color=BLUE, edgecolor="white", zorder=5)
    ax.set_title(f"{title}\naverage {s['avg']:.1f} min, farthest {s['worst']:.0f} min", loc="left", fontsize=12)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
fig.text(0.01, 0.01, "SIMULATED · toy county, 3 hubs, straight lines at 60 mph · dot size = people, color = minutes to nearest hub", fontsize=9, color=GREY)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig("fig2_two_maps.png", dpi=200); plt.close(fig)

# fig3: price of fairness
pm = f["pmedian"]
xs = [pm["worst"]] + [f["caps"][T]["worst"] for T in CAPS[1:]]
ys = [pm["avg"]] + [f["caps"][T]["avg"] for T in CAPS[1:]]
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(xs, ys, "-o", color=CORAL, lw=2.5, ms=8)
for x, y in zip(xs, ys):
    ax.annotate(f"{y:.1f}", (x, y), (6, 6), textcoords="offset points", fontsize=11)
ax.invert_xaxis()
ax.set_xlabel("farthest trip allowed (minutes)  →  fairer"); ax.set_ylabel("average trip (minutes)")
ax.set_title("The price of fairness: the first slice is cheap, the last is not", loc="left")
fig.text(0.01, 0.01, "SIMULATED · toy county, 3 hubs", fontsize=9, color=GREY)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig("fig3_price_of_fairness.png", dpi=200); plt.close(fig)
print("charts saved")
