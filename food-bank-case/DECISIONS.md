# Decisions log: food bank case

Every assumption, every choice, and why. Newest at the bottom.

## Layer 1, facility location (Nov 30, 2026)
1. **Network:** the North Texas Food Bank's 12-county area (its own pages: 12 counties, about 9,200 square miles, nearly 500 partner agencies). Chosen at the start of the running case; replaces the earlier "one mid-size county" plan.
2. **Need, not heads.** Tract population (Census 2020) times the county food-insecurity rate (Map the Meal Gap, May 2025 release). Why: a hub serves people facing food insecurity, not residents in general. Effect: the best plan's third hub moves from Rockwall to Cooper, and the farthest neighborhood drops from 83 to 64 miles.
3. **Why not ACS poverty by tract:** the Census data API now needs a key. County Map the Meal Gap rates need no account and match the food bank's own 744,370 figure. A key can come later if a layer needs tract-level need.
4. **Candidates: the 12 county seats.** Small, explainable, and every county gets one. Real sites could be anywhere; that's a limit, not a claim.
5. **Three hubs.** Enough to show the trade-off, small enough to brute-force (220 plans).
6. **Straight-line miles.** On purpose: the shortest paths layer replaces them with real drive times, and the gap is that week's finding.
7. **Tract location = the Census internal point**, not the centroid (the internal point is always inside the tract).
8. **Freeze:** data pulled once with `pull_data.py`, saved in `data/` with the date in `PULLED.md`. No re-pulling mid-season.

## Layer 2, shortest paths (Dec 11, 2026)
9. **Real roads replace straight lines.** Drive network for the 12 counties plus about 10 miles around them, from OpenStreetMap with OSMnx, largest strongly connected part (284,747 intersections). Why the buffer: a real trip can leave the area and come back in.
10. **Free-flow speeds.** OSM maxspeed where tagged, otherwise a typical speed for the road type (65 mph motorway down to 25 mph residential; table in `pull_roads.py`). No traffic, no lights, no truck limits. Effect: minutes are a floor, not a forecast.
11. **One ripple per hub.** Dijkstra from each of the 12 county seats, because trucks leave the hub. Roads can be one-way, so direction matters.
12. **Snapping.** Each tract internal point and each seat snaps to its nearest intersection. A few pairs come out about 2% shorter by road than in a straight line because of this; not a real effect.
13. **Same model, new distance.** Need weights, candidates and three hubs are unchanged from layer 1, so any change in the answer comes from the roads alone.
14. **Freeze:** pulled once on Dec 11, 2026 (`data/PULLED_ROADS.md`). The road graph (53 MB) and the download cache stay on the Mac; `drive_matrix.csv` (1,054 tracts x 12 seats) is the frozen input everyone else uses.
