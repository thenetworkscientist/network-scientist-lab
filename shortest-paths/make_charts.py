"""Draws the two charts the article uses. Every number comes from path_model.py."""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from path_model import (town, dijkstra, town_summary, avenue_all_the_way, N, START, GOAL,
                        STREET, AVENUE, SCHOOL, PLACES, ROADS, PANTRIES, lake_summary)

INK, MUTED, GRID = "#1F2430", "#6B7280", "#D9DDE3"
BEST, OBVIOUS, FAST, SLOW, WATER = "#E8664A", "#8A93A0", "#2F6FB0", "#C9A227", "#BFD8EA"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
                     "axes.edgecolor": GRID})


def fig1():
    G = town(); t = town_summary()
    dist, _, _ = dijkstra(G, START)
    fig, ax = plt.subplots(figsize=(7.2, 7.6), dpi=150)
    for a, nb in G.items():
        for b, w in nb.items():
            if a < b:
                c, lw = {AVENUE: (FAST, 4), SCHOOL: (SLOW, 4)}.get(w, (GRID, 2.5))
                ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=lw, solid_capstyle="round", zorder=1)
    ob = avenue_all_the_way()
    ax.plot([p[0] - 0.12 for p in ob], [p[1] + 0.12 for p in ob], color=OBVIOUS, lw=2, ls=(0, (4, 3)), zorder=2)
    bp = t["best_path"]
    ax.plot([p[0] for p in bp], [p[1] for p in bp], color=BEST, lw=3.2, zorder=3)
    for (x, y), d in dist.items():
        ax.scatter(x, y, s=230, color="white", edgecolor=INK, lw=0.8, zorder=4)
        ax.text(x, y, f"{d:g}", ha="center", va="center", fontsize=8, zorder=5)
    ax.text(START[0], START[1] - 0.55, "Start", ha="center", fontsize=10, weight="bold")
    ax.text(GOAL[0], GOAL[1] + 0.45, "Goal", ha="center", fontsize=10, weight="bold")
    ax.set_title("The ripple: minutes from the start to every corner", loc="left", fontsize=13, weight="bold")
    ax.text(-0.4, -1.25,
            f"Coral: fastest route, {t['best_minutes']} min.   Grey dashes: avenue all the way, {t['avenue_all_the_way']} min.\n"
            f"Blue: avenue ({AVENUE} min a block). Gold: school zone ({SCHOOL} min). Light: town streets ({STREET} min).\n"
            "SIMULATED toy town. Numbers in circles: fastest minutes from the start.",
            fontsize=8.5, color=MUTED, va="top")
    ax.set_xlim(-0.6, N - 0.4); ax.set_ylim(-1.9, N - 0.3); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout(); fig.savefig("fig1_ripple_town.png", facecolor="white"); plt.close(fig)


def fig2():
    l = lake_summary()
    fig, ax = plt.subplots(figsize=(7.2, 7.6), dpi=150)
    ax.add_patch(plt.Rectangle((0.5, -4.2), 2.0, 12.7, color=WATER, zorder=0))
    ax.text(1.5, 2.2, "Lake", ha="center", color="#4B7FA6", fontsize=11, style="italic")
    for a, b, mi, mph in ROADS:
        (x1, y1), (x2, y2) = PLACES[a], PLACES[b]
        ax.plot([x1, x2], [y1, y2], color=FAST if mph == 60 else MUTED, lw=4 if mph == 60 else 2.5,
                solid_capstyle="round", zorder=1)
    hx, hy = PLACES["home"]
    for p in PANTRIES:
        px, py = PLACES[p]
        ax.plot([hx, px], [hy, py], color=INK, lw=1, ls=(0, (2, 3)), zorder=2)
    ax.scatter(hx, hy, s=160, color=INK, zorder=4); ax.text(hx - 0.25, hy + 0.35, "Home", ha="right", weight="bold")
    label = {"A": "A: 3 mi straight\n13 mi by road, 26 min", "B": "B: about 8 mi straight\n9 mi by road, 10 min",
             "C": "C: 8 mi straight\n8 mi by road, 16 min"}
    off = {"A": (0.35, 0.2), "B": (0.35, 0), "C": (0.35, -0.2)}
    for p in PANTRIES:
        r = l[p]; assert f"{r['road_miles']:.0f} mi by road, {r['minutes']:.0f} min" in label[p]
        px, py = PLACES[p]
        ax.scatter(px, py, s=170, color=BEST, edgecolor="white", lw=1.5, zorder=5)
        ax.text(px + off[p][0], py + off[p][1], label[p], va="center", fontsize=9.5)
    fig.suptitle("Which pantry is closest? It depends what you measure.", x=0.04, ha="left", fontsize=13, weight="bold")
    ax.text(-2.3, -9.3, "Closest in a straight line: A.  Closest by road: C.  Closest in time: B.\n"
            "Dotted: straight lines. Grey: back roads (30 mph). Blue: highway (60 mph). SIMULATED.",
            fontsize=8.5, color=MUTED, va="top")
    ax.set_xlim(-2.5, 7.0); ax.set_ylim(-10.3, 9.2); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout(); fig.savefig("fig2_three_pantries.png", facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    fig1(); fig2(); print("Saved fig1_ripple_town.png and fig2_three_pantries.png")
