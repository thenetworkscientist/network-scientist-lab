# The Network Scientist Lab

Small, honest simulations behind The Network Scientist's videos and Substack articles.
Each folder is one topic: the code reproduces every number we computed ourselves, with the assumptions written down.

| Topic | What it shows | Article |
|---|---|---|
| [Bullwhip effect](bullwhip-effect/) | Why a small sale makes factory orders swing almost 5x more than shoppers | [Read on Substack](https://thenetworkscientist.substack.com/p/why-the-factory-panics-when-you-barely) | 
| [Newsvendor Problem](newsvendor/) | Why the best bakery plans for leftovers on 3 days out of 4, and how one ratio sets how much to bake | [Read on Substack](https://thenetworkscientist.substack.com/p/why-bakeries-bake-more-bread-than) |
| [Safety stock and risk pooling](safety-stock/) | Why one shared pool of spares needs far fewer than many private ones, and how linked bad days shrink the saving | [Read on Substack](https://thenetworkscientist.substack.com/p/why-sharing-spare-parts-beats-hoarding) |
| [Little's Law](littles-law/) | Arrivals × stay gives 100 beds in use; a bed on 95% of days needs 117; cut to 105 and half the patients board in the ER | [Read on Substack](https://thenetworkscientist.substack.com/p/how-does-a-hospital-know-how-many) |
| [Queueing and utilization](queueing/) | Why waits explode as a server gets busier, checked three ways | [Read on Substack](https://thenetworkscientist.substack.com/p/why-the-line-doubles-when-the-barista) |
| [Economic order quantity](economic-order-quantity/) | Why one 30-roll pack fits most homes: the flat-bottomed cost curve and the square-root rule, checked three ways | [Read on Substack](https://thenetworkscientist.substack.com/p/why-costco-makes-you-buy-30-rolls) |
| [Facility location](facility-location/) | Why the best single site is the median, not the middle, and what fairness costs when you place three hubs, checked three ways | [Read on Substack](https://thenetworkscientist.substack.com/p/why-the-best-spot-for-a-warehouse) |
| [Shortest paths](shortest-paths/) | How the ripple (Dijkstra's algorithm) finds the fastest route without trying every route, and why miles, minutes and straight lines pick different winners, checked three ways | [Read on Substack](https://thenetworkscientist.substack.com/p/your-maps-app-never-checks-most-routes) |
| [Food bank case](food-bank-case/) | A running case on one real 12-county food bank network, one new layer per topic (so far: where three hubs go, then real drive times) | [Read on Substack](https://thenetworkscientist.substack.com/p/why-the-best-spot-for-a-warehouse) |
## How to use any folder
```bash
cd <topic-folder>
pip install -r requirements.txt
python <script>.py
```

Questions or a result that looks off? Open an issue. Breaking the models is the point.

*The right question is always more valuable than the fastest answer.*

MIT licensed. The Network Scientist.
