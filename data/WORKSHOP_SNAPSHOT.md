# Pakistan workshop fallback database

Source: [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), via the
[Geofabrik Pakistan extract](https://download.geofabrik.de/asia/pakistan.html).
The derived JSON database is published under the
[Open Data Commons Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The snapshot date is in the JSON header. Listed types: car repair, motorcycle repair,
and tyre shops. Opening hours and contact details are not distributed with the snapshot.
Mapped businesses are not independently verified; coverage is not exhaustive.

To refresh the bundled data, obtain a complete Pakistan OSM PBF from Geofabrik,
install the `osmium` Python package in a build environment, and run:

```sh
python scripts/build_workshop_snapshot.py pakistan-latest.osm.pbf data/pakistan_workshops.json
```

Before committing a refresh, verify record counts and spot-check more than one
province, including a small town. This is a data-generation tool, not an app dependency.
