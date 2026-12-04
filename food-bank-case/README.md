
# Food bank case

Season 2's running case: one real food bank network, one new layer each week. The question every week: if you ran this network, where would the hubs go, how would the trucks run, and what breaks first?

The network: the North Texas Food Bank's 12-county service area, as described in its own public pages. This is what public data suggests, never a critique of how the food bank actually works. No contact with the organization, no internal data.

![This week: three hubs, need-weighted](fig_case_map.png)

## Layer 1: where should three hubs go? (facility location)
```bash
pip install -r ../facility-location/requirements.txt
python pull_data.py      # once: pulls and freezes the Census data into data/ (already done; see data/PULLED.md)
python case_model.py     # best plans, counting need and counting heads
python check_case.py     # three-way check
python make_case_map.py  # redraws the map
```
- **Need:** each census tract's 2020 population times its county's food-insecurity rate (Feeding America Map the Meal Gap, as published by the food bank).
- **Hub candidates:** the 12 county seats.
- **Distance:** straight-line miles, on purpose for now. The next layer swaps in real drive times.

Every assumption and why: `DECISIONS.md`.

## Limits
- County-level need is spread evenly across that county's tracts.
- County seats only; real hubs could sit anywhere with a warehouse and a road.
- No truck capacity, no pantry schedules, no volunteers.

## Sources
- US Census Bureau, TIGERweb, Census 2020 tracts and incorporated places.
- North Texas Food Bank, "About us", "Service area", and "Food Insecurity in North Texas 2025" (citing Feeding America Map the Meal Gap, May 2025).

MIT licensed (see the LICENSE file at the top of this repository). The Network Scientist.
