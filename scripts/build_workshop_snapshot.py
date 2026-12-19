"""Build a Pakistan workshop snapshot from Geofabrik's OpenStreetMap PBF.

Install the 'osmium' package in the build environment, then run:
  python scripts/build_workshop_snapshot.py pakistan-latest.osm.pbf data/pakistan_workshops.json
The resulting database is available under ODbL 1.0, © OpenStreetMap contributors.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import osmium

TYPES = {"car_repair", "motorcycle_repair", "tyres"}


class Shops(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.rows = {}

    def collect(self, kind, oid, tags, points):
        category = tags.get("shop") or tags.get("craft")
        if category not in TYPES or not points:
            return
        lat = sum(p[0] for p in points) / len(points)
        lon = sum(p[1] for p in points) / len(points)
        if not (22 <= lat <= 38 and 58 <= lon <= 79):
            return
        # Store only mapping records and display names, not numbers or opening hours.
        n = tags.get("name") or tags.get("name:en") or tags.get("operator") or ""
        place = tags.get("addr:city") or tags.get("addr:suburb") or ""
        self.rows[(kind, oid)] = [f"OSM-{kind}-{oid}", n, category, round(lat, 6), round(lon, 6), place]

    def node(self, node):
        if (node.tags.get("shop") or node.tags.get("craft")) in TYPES and node.location.valid():
            self.collect("node", node.id, node.tags, [(node.location.lat, node.location.lon)])

    def way(self, way):
        if (way.tags.get("shop") or way.tags.get("craft")) in TYPES:
            points = list(dict.fromkeys((ref.location.lat, ref.location.lon) for ref in way.nodes if ref.location.valid()))
            self.collect("way", way.id, way.tags, points)

    def area(self, area):
        if not area.from_way() and (area.tags.get("shop") or area.tags.get("craft")) in TYPES:
            points = list(dict.fromkeys((ref.location.lat, ref.location.lon) for ring in area.outer_rings() for ref in ring if ref.location.valid()))
            self.collect("relation", area.orig_id(), area.tags, points)


def main():
    source, destination = sys.argv[1:]
    with osmium.io.Reader(source) as reader:
        timestamp = reader.header().get("osmosis_replication_timestamp")
    date = timestamp[:10] if timestamp else datetime.now(timezone.utc).date().isoformat()
    handler = Shops()
    handler.apply_file(source, locations=True, idx="sparse_mem_array")
    if len(handler.rows) < 200:
        raise RuntimeError("The source does not look like a complete Pakistan extract.")
    rows = sorted(handler.rows.values())
    metadata = {
        "source": "© OpenStreetMap contributors",
        "source_url": "https://download.geofabrik.de/asia/pakistan.html",
        "license": "ODbL-1.0",
        "license_url": "https://opendatacommons.org/licenses/odbl/1-0/",
        "date": date,
    }
    # Put each record on a separate line so the data can be reviewed easily.
    prefix = json.dumps(metadata, ensure_ascii=False)[:-1] + ', "listings":[\n'
    Path(destination).write_text(prefix + ",\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":"))
        for row in rows) + "\n]}\n", encoding="utf-8")
    print(f"{len(rows)} OpenStreetMap records, {date}")


if __name__ == "__main__":
    main()
