# Pakistan place names

Source: [GeoNames Gazetteer](https://www.geonames.org/), [country extract PK.zip](https://download.geonames.org/export/dump/PK.zip), [admin1 labels](https://download.geonames.org/export/dump/admin1CodesASCII.txt), and [admin2 labels](https://download.geonames.org/export/dump/admin2Codes.txt), downloaded 17 December 2026. Source data is made available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The app bundles a modified extract: Pakistani populated places, administrative areas and selected landmarks. The build script selects columns, caps aliases, excludes historic or abandoned populated places, rounds coordinates to five decimals and splits the records into compressed CSV files. Place names and coordinates are not workshop listings. Names and administrative designations are supplied as-is by the source and may be incomplete.

Generate the bundle with `python scripts/build_pakistan_places.py PK.zip admin1CodesASCII.txt admin2Codes.txt data`. Each row holds GeoNames ID, name, pipe-delimited aliases, latitude, longitude, region, district, feature class and population.
