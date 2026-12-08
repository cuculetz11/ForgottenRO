#!/usr/bin/env python3
"""
ForgottenRO – Task A5: contururile județelor României -> judete_ro.geojson

Descarcă din OpenStreetMap (Overpass API) relațiile administrative de nivel 4
(41 de județe + Municipiul București), reconstruiește poligoanele din liniile
membre, le simplifică (Douglas–Peucker) și scrie un GeoJSON gata de publicat în
ArcGIS Online ca Hosted Feature Layer `Judete_RO`.

Doar biblioteca standard Python. Date © OpenStreetMap contributors (ODbL).
"""

import json
import pathlib
import urllib.parse
import urllib.request

GIS_DIR = pathlib.Path(__file__).resolve().parent
OUT_GEOJSON = GIS_DIR / "judete_ro.geojson"

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

QUERY = """
[out:json][timeout:300];
area["ISO3166-1"="RO"][admin_level=2]->.ro;
rel(area.ro)["boundary"="administrative"]["admin_level"="4"]["ISO3166-2"~"^RO-"];
out geom;
"""

# ~0.001° ≈ 80–110 m: suficient pentru afișare la nivel de țară/județ și
# pentru atribuirea județului unui punct, cu fișier de ordinul a 1–2 MB.
SIMPLIFY_TOLERANCE_DEG = 0.001
COORD_DECIMALS = 5


def fetch_overpass() -> dict:
    data = urllib.parse.urlencode({"data": QUERY}).encode("utf-8")
    last_err = None
    for url in OVERPASS_ENDPOINTS:
        try:
            print(f"[A5] Interogare Overpass API: {url} ...")
            req = urllib.request.Request(url, data=data, headers={"User-Agent": "ForgottenRO-ISI-Project/1.0"})
            with urllib.request.urlopen(req, timeout=330) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001 – încercăm următorul endpoint
            print(f"  -> Eroare la {url}: {exc}")
            last_err = exc
    raise RuntimeError(f"Nu s-a putut contacta Overpass API: {last_err}")


def assemble_rings(ways: list[list[tuple[float, float]]]) -> list[list[tuple[float, float]]]:
    """Unește liniile (în orice ordine/sens) în inele închise."""
    pending = [list(w) for w in ways if len(w) >= 2]
    rings = []
    while pending:
        ring = pending.pop(0)
        while ring[0] != ring[-1]:
            end = ring[-1]
            for i, way in enumerate(pending):
                if way[0] == end:
                    ring.extend(way[1:])
                elif way[-1] == end:
                    ring.extend(reversed(way[:-1]))
                else:
                    continue
                pending.pop(i)
                break
            else:
                break  # inel neînchis (date OSM incomplete) – îl ignorăm
        if ring[0] == ring[-1] and len(ring) >= 4:
            rings.append(ring)
    return rings


def _perp_dist(p, a, b) -> float:
    (x, y), (x1, y1), (x2, y2) = p, a, b
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
    t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
    return ((x - (x1 + t * dx)) ** 2 + (y - (y1 + t * dy)) ** 2) ** 0.5


def simplify(points: list, tol: float) -> list:
    """Douglas–Peucker iterativ (fără recursivitate, inelele au zeci de mii de puncte)."""
    if len(points) < 3:
        return points
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        start, end = stack.pop()
        max_d, idx = 0.0, -1
        for i in range(start + 1, end):
            d = _perp_dist(points[i], points[start], points[end])
            if d > max_d:
                max_d, idx = d, i
        if max_d > tol:
            keep[idx] = True
            stack.extend([(start, idx), (idx, end)])
    return [p for p, k in zip(points, keep) if k]


def simplify_ring(ring: list) -> list | None:
    # Inelul e închis (primul = ultimul punct); îl împărțim în două ca DP să aibă capete distincte.
    mid = len(ring) // 2
    out = simplify(ring[: mid + 1], SIMPLIFY_TOLERANCE_DEG)[:-1] + simplify(ring[mid:], SIMPLIFY_TOLERANCE_DEG)
    out = [(round(x, COORD_DECIMALS), round(y, COORD_DECIMALS)) for x, y in out]
    return out if len(out) >= 4 else None


def signed_area(ring: list) -> float:
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:])) / 2


def point_in_ring(x: float, y: float, ring: list) -> bool:
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def build_multipolygon(element: dict) -> list:
    outer_ways, inner_ways = [], []
    for m in element.get("members", []):
        if m.get("type") != "way" or not m.get("geometry"):
            continue
        coords = [(pt["lon"], pt["lat"]) for pt in m["geometry"]]
        (inner_ways if m.get("role") == "inner" else outer_ways).append(coords)

    outers = [r for r in (simplify_ring(r) for r in assemble_rings(outer_ways)) if r]
    inners = [r for r in (simplify_ring(r) for r in assemble_rings(inner_ways)) if r]

    # GeoJSON (RFC 7946): exterior în sens trigonometric, găuri în sens orar.
    polygons = [[o if signed_area(o) > 0 else o[::-1]] for o in outers]
    for hole in inners:
        hole = hole if signed_area(hole) < 0 else hole[::-1]
        for poly in polygons:
            if point_in_ring(*hole[0], poly[0]):
                poly.append(hole)
                break
    return polygons


def main() -> None:
    osm = fetch_overpass()
    features = []
    for el in sorted(osm.get("elements", []), key=lambda e: e["tags"].get("name", "")):
        tags = el.get("tags", {})
        polygons = build_multipolygon(el)
        if not polygons:
            print(f"  -> Avertisment: geometrie incompletă pentru {tags.get('name')}, sărit.")
            continue
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "MultiPolygon", "coordinates": [[list(map(list, r)) for r in p] for p in polygons]},
                "properties": {
                    "judet": tags["name"],
                    "cod": tags["ISO3166-2"].removeprefix("RO-"),
                    "osm_id": f"relation/{el['id']}",
                },
            }
        )

    for idx, feat in enumerate(features, start=1):
        feat["properties"] = {"OBJECTID": idx, **feat["properties"]}

    OUT_GEOJSON.write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    size_mb = OUT_GEOJSON.stat().st_size / 1_000_000
    print(f"[A5] Exportat {len(features)} județe în {OUT_GEOJSON.name} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
