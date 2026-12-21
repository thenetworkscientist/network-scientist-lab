"""Map for the Case file, shortest paths layer: tracts shaded by drive minutes to the nearest hub."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from case_roads import summary, road_matrices

s = summary()
best, crow = s["minutes_plan"], s["crow_plan"]
tr, seats, W, Dc, M, T = road_matrices()
d = T[:, list(best["idx"])].min(axis=1)
lat = np.array([float(r["lat"]) for r in tr]); lon = np.array([float(r["lon"]) for r in tr])
fig, ax = plt.subplots(figsize=(8, 8))
sc = ax.scatter(lon, lat, s=np.sqrt(W) / 4, c=d, cmap="YlOrRd", vmin=0, vmax=75, edgecolor="none", alpha=.9)
for j, x in enumerate(seats):
    hub, was = j in best["idx"], j in crow["idx"]
    ax.scatter(float(x["lon"]), float(x["lat"]), s=320 if hub else (140 if was else 30),
               marker="*" if hub else "o",
               facecolor="#3b6fb6" if hub else ("none" if was else "#1f2430"),
               edgecolor="#3b6fb6" if was and not hub else "white", linewidth=2 if was and not hub else 1, zorder=5)
    ax.annotate(x["seat"], (float(x["lon"]), float(x["lat"])), (5, 5), textcoords="offset points", fontsize=9)
ax.set_aspect(1 / np.cos(np.radians(33)))
ax.set_xticks([]); ax.set_yticks([])
ax.set_title(f"Real roads: {', '.join(best['hubs'])}\n"
             f"average {best['avg']:.1f} min, farthest {best['worst']:.0f} min (free-flow drive time). "
             f"Open circle: the straight-line pick", loc="left", fontsize=10)
plt.colorbar(sc, ax=ax, shrink=.6, label="drive minutes to nearest hub")
fig.text(0.01, 0.01, "Census 2020 tracts; need weights from Map the Meal Gap (May 2025); roads (c) OpenStreetMap contributors, ODbL",
         fontsize=8, color="#9aa0a6")
fig.tight_layout(); fig.savefig("fig_road_map.png", dpi=200)
print("saved fig_road_map.png")
