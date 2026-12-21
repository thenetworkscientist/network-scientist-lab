# Food bank case

A running case: one real food bank network, one new layer per topic. The question each time: if you ran this network, where would the hubs go, how would the trucks run, and what breaks first?

The network: the North Texas Food Bank's 12-county service area, as described in its own public pages. This is what public data suggests, never a critique of how the food bank actually works. No contact with the organization, no internal data.

![Real roads: three hubs, need-weighted, by drive minutes](fig_road_map.png)

## Layer 1: where should three hubs go? (facility location)
```bash
pip install -r requirements.txt   # numpy, matplotlib, pulp (pinned)
python pull_data.py      # once: pulls and freezes the Census data into data/ (already done; see data/PULLED.md)
python case_model.py     # best plans, counting need and counting heads
python check_case.py     # three-way check
python make_case_map.py  # redraws the map
```
- **Need:** each census tract's 2020 population times its county's food-insecurity rate (Feeding America Map the Meal Gap, as published by the food bank).
- **Hub candidates:** the 12 county seats.
- **Distance:** straight-line miles, on purpose for this layer.

![Layer 1: straight lines](fig_case_map.png)

## Layer 2: how wrong was the crow? (shortest paths)
```bash
pip install -r requirements_roads.txt
python pull_roads.py      # once: pulls OpenStreetMap roads, computes drive times, freezes data/drive_matrix.csv (already done; see data/PULLED_ROADS.md)
python case_roads.py      # detour index, and the best plans in drive minutes
python check_roads.py     # three-way check (needs the road graph, which stays off GitHub because of its size)
python make_road_map.py   # redraws the map
```
- **Same need, same 12 candidates, same three hubs.** Only the distance changes: real road miles and free-flow drive minutes, one Dijkstra run from each county seat.
- **Finding:** the typical road trip is about 11% longer than the straight line. Real roads swap one hub (Greenville for Cooper), but the two plans finish within a tenth of a minute on average.

Every assumption and why: `DECISIONS.md`.

## Limits
- County-level need is spread evenly across that county's tracts.
- County seats only; real hubs could sit anywhere with a warehouse and a road.
- No truck capacity, no pantry schedules, no volunteers.
- Drive times are free-flow: no traffic, no lights. Points snap to the nearest intersection.

## Sources
- US Census Bureau, TIGERweb, Census 2020 tracts and incorporated places.
- Road data (c) OpenStreetMap contributors, ODbL, pulled with OSMnx (Boeing, 2017).
- North Texas Food Bank, "About us", "Service area", and "Food Insecurity in North Texas 2025" (citing Feeding America Map the Meal Gap, May 2025).

MIT licensed (see the LICENSE file at the top of this repository). The Network Scientist.
