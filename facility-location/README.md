# Facility location, simulated

Why the best single site is the middle of the people (the median), not the middle of the map, and what it costs to make sure nobody is too far away. Companion code for The Network Scientist's videos and Substack article.

![Nine houses, one pantry](fig1_nine_houses.png)

![Two maps of the toy county](fig2_two_maps.png)

![The price of fairness](fig3_price_of_fairness.png)

## Run it
```bash
pip install -r requirements.txt
python location_model.py   # prints every number in the videos and article
python check_math.py       # checks them three ways (about 20 seconds)
python make_charts.py      # redraws the three charts
```

## The model, in plain words
- **Nine houses:** a 20-mile road, houses at miles 1 to 6 and 14, 17, 20, one trip each. We total the driving from the middle of the road, the average spot (center of gravity) and the middle house (median).
- **Toy county:** 100 by 100 miles, 880,000 people (one city of 600,000, two towns, 30 villages of 2,000), fixed random seed 7. Straight lines at 60 mph, so a mile is a minute.
- **Three hubs** at any of 100 grid sites. Plan A minimizes the average trip (the p-median problem). Plan B caps the farthest trip, then minimizes the average (a coverage constraint). The smallest possible farthest trip is the p-center.
- **Checked three ways:** brute force over all 161,700 plans; an exact integer program (PuLP with CBC); and a swap heuristic (Teitz and Bart, 1968) from 200 random starts.

## Limits (read these)
- The county is made up. Real places have uneven villages, rivers and roads that bend, which can move the best sites (the next topic swaps straight lines for real roads).
- Everyone makes one trip and every trip counts the same. Weighting by need changes the answer (see the food bank case folder).
- Hubs have no capacity, rent or staff limits, so "anywhere on the grid" is generous.

## Sources
- Hakimi, S. L. (1964). Optimum locations of switching centers and the absolute centers and medians of a graph. *Operations Research* 12(3), 450-459.
- Church, R. and ReVelle, C. (1974). The maximal covering location problem. *Papers of the Regional Science Association* 32, 101-118.
- Teitz, M. B. and Bart, P. (1968). Heuristic methods for estimating the generalized vertex median of a weighted graph. *Operations Research* 16(5), 955-961.

MIT licensed (see the LICENSE file at the top of this repository). The Network Scientist.

