"""Build the compact GeoNames Pakistan place index from published country files."""
import argparse
import csv
import gzip
import io
from pathlib import Path
from zipfile import ZipFile

LANDMARKS = {"AIRP", "RSTN", "STNB", "UNIV", "HSP", "HTL", "MALL", "BLDG", "PK", "MKT", "FRT",
             "SHRN", "MSQE", "TMB", "PAL", "PASS", "PT", "CAPE", "PRK", "AREA", "LCTY", "RD",
             "HSP", "BRDG", "SQR", "MUS", "HSTS"}


def administrative_labels(path):
    with open(path, encoding="utf-8") as source:
        return {cells[0]: cells[1] for line in source if line.startswith("PK.")
                for cells in [line.rstrip("\n").split("\t")] if len(cells) >= 2}


def build(source, admin1, admin2, output):
    provinces, districts = administrative_labels(admin1), administrative_labels(admin2)
    counts, rows = {}, {}
    with ZipFile(source) as archive, archive.open("PK.txt") as data:
        for row in csv.reader(io.TextIOWrapper(data, encoding="utf-8"), delimiter="\t"):
            if len(row) < 19 or row[8] != "PK":
                continue
            gid, name, ascii_name, alt, lat, lon, category, feature = row[:8]
            if category not in {"P", "A"} and feature not in LANDMARKS:
                continue
            if feature in {"PPLQ", "PPLH", "PPLW", "PPLXH", "PPLCH"} or not name:
                continue
            region_key = "PK." + row[10]
            region = provinces.get(region_key, "")
            district = districts.get(region_key + "." + row[11], "")
            pop = int(row[14] or 0)
            aliases = list(dict.fromkeys(x.strip() for x in (ascii_name + "," + alt).split(",")
                                         if x.strip() and x.strip() != name and len(x.strip()) <= 90))[:9]
            n = int(gid) % 16
            rows.setdefault(n, []).append((gid, name, "|".join(aliases), round(float(lat), 5),
                                            round(float(lon), 5), region, district, category, pop))
    output.mkdir(exist_ok=True, parents=True)
    for i, places in sorted(rows.items()):
        filename = output / f"pk-places-{i:02}.csv.gz"
        with gzip.open(filename, "wt", newline="", encoding="utf-8", compresslevel=9) as dest:
            csv.writer(dest).writerows(places)
        counts[str(filename.name)] = len(places)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("source", "admin1", "admin2", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    counts = build(args.source, args.admin1, args.admin2, args.output)
    print(f"{sum(counts.values()):,} places in {len(counts)} shards")
