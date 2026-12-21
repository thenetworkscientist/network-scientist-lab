"""Shortest paths layer: pull the drive network once, compute drive times, freeze.
Run on the Mac (needs OpenStreetMap; about 10 to 30 minutes the first time).

Reads data/tracts_2020.csv and data/county_seats.csv (frozen in layer 1).
Writes:
- data/roads_12_counties.graphml.gz  (the frozen road graph; stays on the Mac, too big for GitHub)
- data/drive_matrix.csv              (tract x county seat: road miles and free-flow minutes)
- data/PULLED_ROADS.md               (date, versions, graph size)

Road data (c) OpenStreetMap contributors, ODbL. Speeds: OSM maxspeed where tagged,
otherwise the typical speed for the road type below. Free flow: no traffic, no lights.
"""
import csv, datetime, gzip, heapq, pathlib, shutil
import networkx as nx
import osmnx as ox

DATA = pathlib.Path(__file__).parent / "data"
COUNTIES = ["Collin", "Dallas", "Delta", "Ellis", "Fannin", "Grayson", "Hopkins",
            "Hunt", "Kaufman", "Lamar", "Navarro", "Rockwall"]
BUFFER_DEG = 0.15  # about 10 miles: a trip may leave the area and come back in
HWY_MPH = {"motorway": 65, "motorway_link": 45, "trunk": 55, "trunk_link": 40,
           "primary": 45, "primary_link": 35, "secondary": 40, "secondary_link": 30,
           "tertiary": 35, "tertiary_link": 30, "unclassified": 30, "residential": 25,
           "living_street": 15, "service": 15}
MPH_TO_KPH = 1.609344
GRAPH = DATA / "roads_12_counties.graphml"


def load_points():
    with open(DATA / "tracts_2020.csv") as f:
        tr = [r for r in csv.DictReader(f) if int(r["pop2020"]) > 0]
    with open(DATA / "county_seats.csv") as f:
        seats = list(csv.DictReader(f))
    return tr, seats


def pull():
    area = ox.geocode_to_gdf([f"{c} County, Texas, USA" for c in COUNTIES])
    poly = area.union_all().buffer(BUFFER_DEG)
    G = ox.graph_from_polygon(poly, network_type="drive", simplify=True)
    G = ox.truncate.largest_component(G, strongly=True)
    G = ox.routing.add_edge_speeds(G, hwy_speeds={k: v * MPH_TO_KPH for k, v in HWY_MPH.items()},
                                   fallback=30 * MPH_TO_KPH)
    G = ox.routing.add_edge_travel_times(G)
    ox.io.save_graphml(G, GRAPH)
    with open(GRAPH, "rb") as fi, gzip.open(str(GRAPH) + ".gz", "wb") as fo:
        shutil.copyfileobj(fi, fo)
    GRAPH.unlink()
    return G


def simple_digraph(G, attr):
    """Collapse parallel roads to the cheapest one, for the given weight."""
    H = nx.DiGraph()
    for u, v, d in G.edges(data=True):
        w = float(d[attr])
        if not H.has_edge(u, v) or w < H[u][v]["w"]:
            H.add_edge(u, v, w=w)
    return H


def main():
    DATA.mkdir(exist_ok=True)
    tr, seats = load_points()
    G = pull()
    tnode = ox.distance.nearest_nodes(G, [float(r["lon"]) for r in tr], [float(r["lat"]) for r in tr])
    snode = ox.distance.nearest_nodes(G, [float(s["lon"]) for s in seats], [float(s["lat"]) for s in seats])
    Hm, Ht = simple_digraph(G, "length"), simple_digraph(G, "travel_time")
    with open(DATA / "drive_matrix.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["geoid", "seat", "road_miles", "minutes"])
        for s, sn in zip(seats, snode):
            # Trucks leave the hub: one ripple (Dijkstra) from each county seat.
            dm = nx.single_source_dijkstra_path_length(Hm, sn, weight="w")
            dt = nx.single_source_dijkstra_path_length(Ht, sn, weight="w")
            for r, tn in zip(tr, tnode):
                w.writerow([r["geoid"], s["seat"], round(dm[tn] / 1609.344, 3), round(dt[tn] / 60, 3)])
    (DATA / "PULLED_ROADS.md").write_text(
        f"Pulled {datetime.date.today().isoformat()} from OpenStreetMap with OSMnx {ox.__version__} "
        f"(NetworkX {nx.__version__}).\n"
        f"Area: the 12 counties plus a {BUFFER_DEG} degree buffer. Drive network, largest strongly connected part.\n"
        f"{G.number_of_nodes():,} intersections, {G.number_of_edges():,} road segments.\n"
        f"{len(tr)} tracts x {len(seats)} county seats in drive_matrix.csv.\n"
        "Road data (c) OpenStreetMap contributors, ODbL. Frozen for the whole case: do not re-pull.\n")
    print(f"Done: {G.number_of_nodes():,} intersections; drive_matrix.csv written")


if __name__ == "__main__":
    main()
