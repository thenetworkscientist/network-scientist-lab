"""Pull once, freeze, record the date (freeze rule: one pull for the whole running case). Run on the Mac.

Sources (public, US Census Bureau, TIGERweb, Census 2020 layer):
- Census tracts (layer 6): GEOID, POP100 (2020 count), internal point.
- Incorporated places (layer 26): the 12 county seats, internal point.
"""
import csv, datetime, json, urllib.parse, urllib.request, pathlib

BASE = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_Census2020/MapServer"
COUNTIES = {"085": "Collin", "113": "Dallas", "119": "Delta", "139": "Ellis", "147": "Fannin",
            "181": "Grayson", "223": "Hopkins", "231": "Hunt", "257": "Kaufman", "277": "Lamar",
            "349": "Navarro", "397": "Rockwall"}
SEATS = {"085": "McKinney", "113": "Dallas", "119": "Cooper", "139": "Waxahachie", "147": "Bonham",
         "181": "Sherman", "223": "Sulphur Springs", "231": "Greenville", "257": "Kaufman",
         "277": "Paris", "349": "Corsicana", "397": "Rockwall"}
OUT = pathlib.Path(__file__).parent / "data"


def query(layer, where, fields):
    q = urllib.parse.urlencode({"where": where, "outFields": fields, "returnGeometry": "false", "f": "json"})
    with urllib.request.urlopen(f"{BASE}/{layer}/query?{q}", timeout=60) as r:
        d = json.load(r)
    assert not d.get("exceededTransferLimit"), "server truncated the result"
    return [f["attributes"] for f in d["features"]]


def main():
    OUT.mkdir(exist_ok=True)
    cl = ",".join(f"'{c}'" for c in COUNTIES)
    tracts = query(6, f"STATE='48' AND COUNTY IN ({cl})", "GEOID,POP100,INTPTLAT,INTPTLON")
    with open(OUT / "tracts_2020.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["geoid", "county", "pop2020", "lat", "lon"])
        for a in sorted(tracts, key=lambda a: a["GEOID"]):
            w.writerow([a["GEOID"], COUNTIES[a["GEOID"][2:5]], int(a["POP100"]), float(a["INTPTLAT"]), float(a["INTPTLON"])])
    nl = ",".join(f"'{n}'" for n in SEATS.values())
    places = {a["BASENAME"]: a for a in query(26, f"STATE='48' AND BASENAME IN ({nl})", "GEOID,BASENAME,INTPTLAT,INTPTLON")}
    with open(OUT / "county_seats.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["county", "seat", "place_geoid", "lat", "lon"])
        for c, n in SEATS.items():
            a = places[n]
            w.writerow([COUNTIES[c], n, a["GEOID"], float(a["INTPTLAT"]), float(a["INTPTLON"])])
    (OUT / "PULLED.md").write_text(
        f"Pulled {datetime.date.today().isoformat()} from {BASE} (layers 6 and 26).\n"
        f"{len(tracts)} tracts, {sum(int(a['POP100']) for a in tracts):,} people (Census 2020 counts).\n"
        "Frozen for the running case: do not re-pull.\n")
    print(f"{len(tracts)} tracts, 12 seats saved to {OUT}")


if __name__ == "__main__":
    main()
