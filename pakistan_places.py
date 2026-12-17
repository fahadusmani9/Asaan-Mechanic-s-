"""Offline place-name lookup for the workshop search. Data: GeoNames (CC BY 4.0)."""
import csv
import gzip
import heapq
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

DATA_DIR = Path(__file__).resolve().parent / "data"


class Place(NamedTuple):
    ident: str
    name: str
    lat: float
    lon: float
    province: str
    district: str

    @property
    def label(self) -> str:
        region = list(dict.fromkeys(x for x in (self.name, self.district, self.province) if x))
        return " · ".join(region) + f" ({self.lat:.3f}, {self.lon:.3f})"


def normalize(name: str) -> str:
    raw = unicodedata.normalize("NFKD", name.casefold()).translate(str.maketrans("يك", "یک"))
    raw = "".join(ch for ch in raw if not unicodedata.category(ch).startswith("M"))
    return " ".join(re.findall(r"[^\W_]+", raw, flags=re.UNICODE))


@lru_cache(maxsize=1)
def get_index() -> tuple:
    paths = sorted(DATA_DIR.glob("pk-places-*.csv.gz"))
    if len(paths) != 16:
        raise OSError("Pakistan place-name data missing or incomplete")
    items = []
    for path in paths:
        with gzip.open(path, "rt", encoding="utf-8", newline="") as source:
            for ident, name, alias, lat, lon, province, district, category, pop in csv.reader(source):
                names = tuple(dict.fromkeys(normalize(n) for n in [name, *alias.split("|")] if n))
                qualifiers = normalize(f"{district} {province}")
                items.append((Place(ident, name, float(lat), float(lon), province, district),
                              names, qualifiers, int(pop), category))
    return tuple(items)


@lru_cache(maxsize=128)
def search_places(query: str, limit: int = 10) -> tuple[Place, ...]:
    """Rank exact names, spelling aliases and area-qualified matches before partial matches."""
    q = normalize(query[:90])
    if len(q) < 2 or not 1 <= limit <= 25:
        return ()
    terms = q.split()

    def matches():
        for place, names, qualifier, pop, category in get_index():
            if not names:
                continue
            if q == names[0]:
                rank = 0
            elif q in names:
                rank = 1
            elif any(n.startswith(q + " ") for n in names):
                rank = 2
            elif len(terms) > 1 and any(
                (q == n + " " + qualifier or
                 (len(n) >= 2 and q.startswith(n + " ") and all(t in qualifier.split() for t in q[len(n)+1:].split())))
                for n in names
            ):
                rank = 2
            elif len(q) >= 3 and any(n.startswith(q) for n in names):
                rank = 3
            elif len(q) >= 4 and any(q in (" " + n + " ") for n in names):
                rank = 4
            else:
                continue
            yield ((rank, -pop, 0 if category == "P" else 1, len(names[0]), place.ident), place)

    return tuple(p for _, p in heapq.nsmallest(limit, matches(), key=lambda hit: hit[0]))
