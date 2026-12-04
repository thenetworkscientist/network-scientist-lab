# Decisions log: food bank case

Every assumption, every choice, and why. Newest at the bottom.

## Layer 1, facility location (Nov 30, 2026)
1. **Network:** the North Texas Food Bank's 12-county area (its own pages: 12 counties, about 9,200 square miles, nearly 500 partner agencies). Chosen in the topic 07 brief; replaces the earlier "one mid-size county" plan.
2. **Need, not heads.** Tract population (Census 2020) times the county food-insecurity rate (Map the Meal Gap, May 2025 release). Why: a hub serves people facing food insecurity, not residents in general. Effect: the best plan's third hub moves from Rockwall to Cooper, and the farthest neighborhood drops from 83 to 64 miles.
3. **Why not ACS poverty by tract:** the Census data API now needs a key. County Map the Meal Gap rates need no account and match the food bank's own 744,370 figure. A key can come later if a layer needs tract-level need.
4. **Candidates: the 12 county seats.** Small, explainable, and every county gets one. Real sites could be anywhere; that's a limit, not a claim.
5. **Three hubs.** Enough to show the trade-off, small enough to brute-force (220 plans).
6. **Straight-line miles.** On purpose: the shortest paths layer replaces them with real drive times, and the gap is that week's finding.
7. **Tract location = the Census internal point**, not the centroid (the internal point is always inside the tract).
8. **Freeze:** data pulled once with `pull_data.py`, saved in `data/` with the date in `PULLED.md`. No re-pulling mid-season.
