# Shortest paths, simulated

How a maps app finds the fastest route without trying every route (the ripple, Dijkstra's algorithm), and why "shortest" always needs a second word: miles, minutes or a straight line each pick a different place. Companion code for The Network Scientist's videos and Substack article.

![The ripple: minutes from the start to every corner of a toy town](fig1_ripple_town.png)

![Three pantries around a lake: closest by straight line, by road and by time](fig2_three_pantries.png)

## Run it
```bash
pip install -r requirements.txt   # only for the charts; the model needs plain Python
python path_model.py   # prints every number in the videos and article
python check_math.py   # checks them three ways (about 10 seconds)
python make_charts.py  # redraws the two charts
```

## The model, in plain words
- **Toy town:** a grid of 8 by 8 street corners. A block takes 2 minutes on a town street, 1 minute on the avenue, and 4 minutes in the school zone along the top street. Drive from the bottom-left corner to the top-right corner.
- **How many routes?** 789,360,053,252 ways from corner to corner that never revisit a corner (OEIS A007764). The lab lists every route one by one for grids up to 6 by 6, and the counts match.
- **The ripple:** lock in the nearest corner first, then grow outward. Each of the 64 corners is locked once. Fastest route: 22 minutes. Riding the avenue all the way: 31. Back streets only: 28.
- **Three pantries around a lake:** home on the west shore; back roads at 30 mph, a highway at 60 mph. Pantry A is closest in a straight line (3 miles) but 13 miles and 26 minutes by road. Pantry C is closest by road (8 miles). Pantry B is closest in time (10 minutes).
- **Checked three ways:** Dijkstra = Bellman-Ford = Floyd-Warshall = brute force over every route.

## Limits (read these)
- The town and the lake are made up, with round numbers so the math can be done by hand.
- Every street takes the same time all day. Real apps use live traffic and turn costs.
- Real apps don't run plain Dijkstra on a whole continent. They precompute shortcuts (contraction hierarchies and relatives) so a query takes milliseconds (Bast et al., 2015).

## Sources
- Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. *Numerische Mathematik* 1, 269-271.
- Bellman, R. (1958). On a routing problem. *Quarterly of Applied Mathematics* 16, 87-90.
- Floyd, R. W. (1962). Algorithm 97: Shortest path. *Communications of the ACM* 5(6), 345.
- Bast, H. et al. (2015). Route planning in transportation networks. arXiv:1504.05140.
- OEIS A007764, self-avoiding rook paths joining opposite corners of an n x n grid.

MIT licensed (see the LICENSE file at the top of this repository). The Network Scientist.
