"""Map for the Case file: tracts shaded by straight-line miles to the nearest hub."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from case_model import summary, matrix

s = summary(weight="need")
best = s["shortest_average"]
tr, seats, W, D = matrix("need")
idx = [i for i, x in enumerate(seats) if x["seat"] in best["hubs"]]
d = D[:, idx].min(axis=1)
lat = np.array([float(r["lat"]) for r in tr]); lon = np.array([float(r["lon"]) for r in tr])
fig, ax = plt.subplots(figsize=(8, 8))
sc = ax.scatter(lon, lat, s=np.sqrt(W) / 4, c=d, cmap="YlOrRd", vmin=0, vmax=65, edgecolor="none", alpha=.9)
for x in seats:
    hub = x["seat"] in best["hubs"]
    ax.scatter(float(x["lon"]), float(x["lat"]), s=320 if hub else 30, marker="*" if hub else "o",
               color="#3b6fb6" if hub else "#1f2430", edgecolor="white", zorder=5)
    ax.annotate(x["seat"], (float(x["lon"]), float(x["lat"])), (5, 5), textcoords="offset points", fontsize=9)
ax.set_aspect(1 / np.cos(np.radians(33)))
ax.set_xticks([]); ax.set_yticks([])
ax.set_title(f"Three hubs, weighted by need: {', '.join(best['hubs'])}\n"
             f"average {best['avg']:.1f} miles, farthest {best['worst']:.0f} miles (straight lines)", loc="left")
plt.colorbar(sc, ax=ax, shrink=.6, label="straight-line miles to nearest hub")
fig.text(0.01, 0.01, "Census 2020 tracts; need = population x county food-insecurity rate (Map the Meal Gap, May 2025)", fontsize=8, color="#9aa0a6")
fig.tight_layout(); fig.savefig("fig_case_map.png", dpi=200)
print("saved fig_case_map.png")
