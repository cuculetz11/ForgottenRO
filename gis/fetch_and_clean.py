#!/usr/bin/env python3
"""
ForgottenRO – Pipeline Date GIS (Task-uri A1, A2, A3)
- A1: Rulează query-ul Overpass API pentru locuri abandonate din România -> locuri_osm.geojson
- A2: Curăță datele OSM (fără nume, duplicate pe 100 m, în afara României) și mapează categoria + județul
- A3: Combină cu locuri documentate din Lista Monumentelor Istorice -> locuri_initiale.csv & locuri_initiale.geojson

Județul fiecărui loc se determină prin point-in-polygon pe judete_ro.geojson
(generat de fetch_judete.py, Task A5); locurile din afara județelor sunt eliminate.

Utilizare:
    python3 fetch_judete.py              # o singură dată (sau când vrei contururi noi)
    python3 fetch_and_clean.py           # descarcă OSM din nou + regenerează setul
    python3 fetch_and_clean.py --offline # refolosește locuri_osm.geojson existent
"""

import csv
import json
import math
import pathlib
import sys
import urllib.parse
import urllib.request

GIS_DIR = pathlib.Path(__file__).resolve().parent
QUERY_FILE = GIS_DIR / "overpass_query.ql"
RAW_OSM_GEOJSON = GIS_DIR / "locuri_osm.geojson"
OUT_CSV = GIS_DIR / "locuri_initiale.csv"
OUT_GEOJSON = GIS_DIR / "locuri_initiale.geojson"
COUNTIES_GEOJSON = GIS_DIR / "judete_ro.geojson"

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

# Locuri documentate din Lista Monumentelor Istorice (LMI) & surse publice (Task A3)
LMI_PLACES = [
    {
        "nume": "Palatul Micul Trianon (Conacul Cantacuzino)",
        "categorie": "conac",
        "judet": "Prahova",
        "lat": 45.0258,
        "lon": 25.7924,
        "acces": "public",
        "risc": "mediu",
        "stare": "accesibil",
        "descriere": "Ruinele palatului neoclasic construit între 1911 și 1916 de Gheorghe Grigore Cantacuzino (Nababul) la Florești, inspirat de Micul Trianon de la Versailles.",
        "an_constructie": 1911,
        "cod_lmi": "PH-II-m-A-16490.01",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.7,
        "poza_url": "",
    },
    {
        "nume": "Moara lui Assan",
        "categorie": "fabrica",
        "judet": "București",
        "lat": 44.4526,
        "lon": 26.1228,
        "acces": "interzis",
        "risc": "ridicat",
        "stare": "blocat",
        "descriere": "Prima moară cu aburi din România, construită în 1853 de George Assan. Ansamblu industrial de patrimoniu aflat într-o stare avansată de degradare.",
        "an_constructie": 1853,
        "cod_lmi": "B-II-a-A-19692",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.5,
        "poza_url": "",
    },
    {
        "nume": "Cazinoul din Băile Herculane (Băile Neptun)",
        "categorie": "sanatoriu",
        "judet": "Caraș-Severin",
        "lat": 44.8891,
        "lon": 22.4234,
        "acces": "interzis",
        "risc": "ridicat",
        "stare": "pazit",
        "descriere": "Clădire monumentală a Băilor Imperiale Austriece (Băile Neptun), construită între 1883 și 1886, aflată în proces de punere în siguranță.",
        "an_constructie": 1883,
        "cod_lmi": "CS-II-m-A-10996",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.8,
        "poza_url": "",
    },
    {
        "nume": "Cetatea Poenari",
        "categorie": "cetate",
        "judet": "Argeș",
        "lat": 45.3538,
        "lon": 24.6352,
        "acces": "bilet",
        "risc": "scazut",
        "stare": "accesibil",
        "descriere": "Cetate medievală din secolul al XIV-lea, consolidată de Vlad Țepeș pe vârful muntelui Cetățuia, la 1480 de trepte deasupra văii Argeșului.",
        "an_constructie": 1350,
        "cod_lmi": "AG-II-m-A-13507",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.8,
        "poza_url": "",
    },
    {
        "nume": "Castelul Bánffy din Răscruci (Ruinele anexei / parcului)",
        "categorie": "conac",
        "judet": "Cluj",
        "lat": 46.9056,
        "lon": 23.7764,
        "acces": "bilet",
        "risc": "scazut",
        "stare": "restaurat",
        "descriere": "Ansamblu nobiliar din secolul al XVIII-lea în stil eclectic, cu parc dendrologic și lac artificial.",
        "an_constructie": 1750,
        "cod_lmi": "CJ-II-a-A-07742",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.6,
        "poza_url": "",
    },
    {
        "nume": "Castelul Teleki din Posmuș",
        "categorie": "conac",
        "judet": "Bistrița-Năsăud",
        "lat": 46.9739,
        "lon": 24.5858,
        "acces": "public",
        "risc": "scazut",
        "stare": "accesibil",
        "descriere": "Ansamblu arhitectural în stil baroc târziu din secolul al XVIII-lea, fostă reședință a familiei Teleki.",
        "an_constructie": 1752,
        "cod_lmi": "BN-II-a-A-01686",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.5,
        "poza_url": "",
    },
    {
        "nume": "Cetatea Enisala (Heracleea)",
        "categorie": "cetate",
        "judet": "Tulcea",
        "lat": 44.8839,
        "lon": 28.8352,
        "acces": "bilet",
        "risc": "scazut",
        "stare": "accesibil",
        "descriere": "Cetate medievală genoveză construită în a doua jumătate a secolului al XIV-lea pe un deal calcaros între lacurile Razim și Babadag.",
        "an_constructie": 1370,
        "cod_lmi": "TL-I-m-A-05785.01",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.9,
        "poza_url": "",
    },
    {
        "nume": "Cetatea Câlnic (Ruinele incintei)",
        "categorie": "cetate",
        "judet": "Alba",
        "lat": 45.8891,
        "lon": 23.6606,
        "acces": "bilet",
        "risc": "scazut",
        "stare": "accesibil",
        "descriere": "Cetate țărănească din secolul al XIII-lea inclusă în patrimoniul UNESCO.",
        "an_constructie": 1272,
        "cod_lmi": "AB-II-a-A-00196",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.7,
        "poza_url": "",
    },
    {
        "nume": "Fortul 13 Jilava (Bateria de fortificații București)",
        "categorie": "militar",
        "judet": "Ilfov",
        "lat": 44.3316,
        "lon": 26.1023,
        "acces": "bilet",
        "risc": "mediu",
        "stare": "pazit",
        "descriere": "Parte din centura de fortificații a Bucureștiului proiectată de Henri Alexis Brialmont la sfârșitul secolului al XIX-lea.",
        "an_constructie": 1890,
        "cod_lmi": "IF-II-m-B-15291",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.6,
        "poza_url": "",
    },
    {
        "nume": "Satul scufundat Geamăna (Biserica din lacul de decantare)",
        "categorie": "sat",
        "judet": "Alba",
        "lat": 46.3264,
        "lon": 23.2088,
        "acces": "public",
        "risc": "mediu",
        "stare": "accesibil",
        "descriere": "Fost sat din Munții Apuseni acoperit treptat de sterilul de la cariera Roșia Poieni începând cu 1978; turla bisericii este încă vizibilă deasupra lacului.",
        "an_constructie": 1826,
        "cod_lmi": "",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.8,
        "poza_url": "",
    },
    {
        "nume": "Sanatoriul Moroeni (Pavilionul vechi)",
        "categorie": "sanatoriu",
        "judet": "Dâmbovița",
        "lat": 45.2392,
        "lon": 25.4368,
        "acces": "privat",
        "risc": "mediu",
        "stare": "pazit",
        "descriere": "Complex sanatorial montan construit în perioada interbelică (1932–1938) în stil modernist de arhitectul Gheorghe Simotta.",
        "an_constructie": 1938,
        "cod_lmi": "DB-II-m-B-17582",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.3,
        "poza_url": "",
    },
    {
        "nume": "Gara veche Anina (Linia Semmeringul Bănățean)",
        "categorie": "gara",
        "judet": "Caraș-Severin",
        "lat": 45.0919,
        "lon": 21.8536,
        "acces": "public",
        "risc": "scazut",
        "stare": "accesibil",
        "descriere": "Capătul celei mai vechi căi ferate montane din România (Oravița–Anina, 1863), cu clădiri feroviare istorice parțial nefolosite.",
        "an_constructie": 1863,
        "cod_lmi": "CS-II-m-A-10955",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.7,
        "poza_url": "",
    },
    {
        "nume": "Cetatea Colț (Suseni)",
        "categorie": "cetate",
        "judet": "Hunedoara",
        "lat": 45.4792,
        "lon": 22.8744,
        "acces": "public",
        "risc": "mediu",
        "stare": "accesibil",
        "descriere": "Cetate de refugiu din secolul al XIV-lea a cnejilor Cândea, sursa de inspirație pentru romanul «Castelul din Carpați» de Jules Verne.",
        "an_constructie": 1310,
        "cod_lmi": "HD-II-m-A-03457",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.8,
        "poza_url": "",
    },
    {
        "nume": "Uzina de Fier Govăjdia (Furnalul nr. 2)",
        "categorie": "fabrica",
        "judet": "Hunedoara",
        "lat": 45.7418,
        "lon": 22.7905,
        "acces": "public",
        "risc": "mediu",
        "stare": "accesibil",
        "descriere": "Furnal construit în 1806–1810, unul dintre cele mai vechi din Europa păstrate în picioare, unde s-a produs fontă inclusiv pentru Turnul Eiffel.",
        "an_constructie": 1806,
        "cod_lmi": "HD-II-m-A-03322",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.6,
        "poza_url": "",
    },
    {
        "nume": "Cetatea Șoimoș (Lipova)",
        "categorie": "cetate",
        "judet": "Arad",
        "lat": 46.1086,
        "lon": 21.7222,
        "acces": "public",
        "risc": "mediu",
        "stare": "accesibil",
        "descriere": "Cetate medievală construită spre sfârșitul secolului al XIII-lea pe o stâncă deasupra Mureșului, abandonată din 1788.",
        "an_constructie": 1278,
        "cod_lmi": "AR-II-m-A-00623",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.7,
        "poza_url": "",
    },
    {
        "nume": "Cetatea Șiria",
        "categorie": "cetate",
        "judet": "Arad",
        "lat": 46.2665,
        "lon": 21.6512,
        "acces": "public",
        "risc": "mediu",
        "stare": "accesibil",
        "descriere": "Ruinele cetății medievale din secolul al XIII-lea, distrusă de habsburgi în 1784, cu panoramă largă spre Câmpia Aradului.",
        "an_constructie": 1250,
        "cod_lmi": "AR-II-m-A-00653",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.6,
        "poza_url": "",
    },
    {
        "nume": "Conacul Bellu (Ruinele anexei) / Conacul Filipescu-Cesianu",
        "categorie": "conac",
        "judet": "Prahova",
        "lat": 44.9912,
        "lon": 26.2355,
        "acces": "public",
        "risc": "mediu",
        "stare": "accesibil",
        "descriere": "Conac boieresc istoric din zona dealurilor Prahovei (Urlați / Filipești), monument de arhitectură tradițională.",
        "an_constructie": 1850,
        "cod_lmi": "PH-II-a-A-16804",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.4,
        "poza_url": "",
    },
    {
        "nume": "Mănăstirea Chiajna (Ruine)",
        "categorie": "altele",
        "judet": "București",
        "lat": 44.4694,
        "lon": 26.0172,
        "acces": "public",
        "risc": "mediu",
        "stare": "accesibil",
        "descriere": "Ruinele bisericii neoclasice ridicate în secolul al XVIII-lea în timpul lui Alexandru Ipsilanti, niciodată sfințită și bombardată de turci.",
        "an_constructie": 1780,
        "cod_lmi": "IF-II-m-B-15269",
        "sursa": "lmi",
        "osm_id": "",
        "rating_mediu": 4.5,
        "poza_url": "",
    },
]


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def load_counties() -> list[tuple[str, tuple[float, float, float, float], list]]:
    """Încarcă poligoanele județelor: (nume, bbox, multipoligon)."""
    if not COUNTIES_GEOJSON.exists():
        sys.exit(f"Lipsește {COUNTIES_GEOJSON.name}: rulează întâi `python3 fetch_judete.py` (Task A5).")
    counties = []
    for feat in json.loads(COUNTIES_GEOJSON.read_text(encoding="utf-8"))["features"]:
        polygons = feat["geometry"]["coordinates"]
        xs = [x for poly in polygons for x, _ in poly[0]]
        ys = [y for poly in polygons for _, y in poly[0]]
        counties.append((feat["properties"]["judet"], (min(xs), min(ys), max(xs), max(ys)), polygons))
    return counties


def _point_in_ring(x: float, y: float, ring: list) -> bool:
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def county_for_point(lat: float, lon: float, counties: list) -> str | None:
    """Județul care conține punctul, sau None dacă punctul e în afara României."""
    for name, (minx, miny, maxx, maxy), polygons in counties:
        if not (minx <= lon <= maxx and miny <= lat <= maxy):
            continue
        for outer, *holes in polygons:
            if _point_in_ring(lon, lat, outer) and not any(_point_in_ring(lon, lat, h) for h in holes):
                return name
    return None


def classify_category(name: str, tags: dict) -> str:
    text = f"{name} {tags.get('historic', '')} {tags.get('building', '')} {tags.get('abandoned:building', '')} {tags.get('ruins', '')} {tags.get('landuse', '')} {tags.get('railway', '')} {tags.get('military', '')}".lower()
    if any(k in text for k in ["cetat", "castle", "fortress", "citadel", "turnul", "turn "]):
        return "cetate"
    if any(k in text for k in ["conac", "castel", "palat", "manor", "curia", "vila "]):
        return "conac"
    if any(k in text for k in ["fabric", "uzin", "moara", "industrial", "brownfield", "combinat", "mina", "furnal", "silo"]):
        return "fabrica"
    if any(k in text for k in ["gara", "gară", "halta", "haltă", "station", "railway", "depou"]):
        return "gara"
    if any(k in text for k in ["sanator", "spital", "hospital", "baile", "băile", "cazino"]):
        return "sanatoriu"
    if any(k in text for k in ["buncar", "buncăr", "fort ", "fortul", "cazarm", "militar", "bunker", "bateria"]):
        return "militar"
    if any(k in text for k in ["sat ", "satul", "village", "hamlet", "ghost"]):
        return "sat"
    return "altele"


def parse_year(raw: str) -> int | None:
    """An întreg sau None – câmpul rămâne numeric atât în CSV cât și în GeoJSON."""
    if not raw:
        return None
    digits = "".join(ch for ch in raw if ch.isdigit())
    if len(digits) >= 4:
        yr = int(digits[:4])
        if 1000 <= yr <= 2026:
            return yr
    return None


def fetch_overpass() -> dict:
    query = QUERY_FILE.read_text(encoding="utf-8")
    data = urllib.parse.urlencode({"data": query}).encode("utf-8")
    last_err = None
    for url in OVERPASS_ENDPOINTS:
        try:
            print(f"[A1] Interogare Overpass API: {url} ...")
            req = urllib.request.Request(
                url,
                data=data,
                headers={"User-Agent": "ForgottenRO-ISI-Project/1.0"},
            )
            with urllib.request.urlopen(req, timeout=75) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            print(f"  -> Eroare la {url}: {exc}")
            last_err = exc
    raise RuntimeError(f"Nu s-a putut contacta Overpass API: {last_err}")


def load_raw_osm() -> list:
    if not RAW_OSM_GEOJSON.exists():
        return []
    features = json.loads(RAW_OSM_GEOJSON.read_text(encoding="utf-8"))["features"]
    print(f"[A1] Refolosesc {len(features)} elemente brute din {RAW_OSM_GEOJSON.name}")
    return features


def main() -> None:
    offline = "--offline" in sys.argv[1:]
    counties = load_counties()

    # 1) A1: Query Overpass & export raw GeoJSON
    raw_features = []
    try:
        if offline:
            raise RuntimeError("mod --offline")
        osm_json = fetch_overpass()
        for el in osm_json.get("elements", []):
            lat = el.get("lat") or (el.get("center") or {}).get("lat")
            lon = el.get("lon") or (el.get("center") or {}).get("lon")
            tags = el.get("tags") or {}
            if lat is None or lon is None or not tags.get("name"):
                continue
            raw_features.append(
                {
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [round(float(lon), 6), round(float(lat), 6)]},
                    "properties": {
                        "osm_id": f"{el.get('type', 'node')}/{el.get('id')}",
                        "name": tags.get("name", "").strip(),
                        "historic": tags.get("historic", ""),
                        "building": tags.get("building", tags.get("abandoned:building", "")),
                        "start_date": tags.get("start_date", ""),
                        "addr_county": tags.get("addr:county", ""),
                        "access": tags.get("access", ""),
                        "description": tags.get("description", ""),
                        "heritage": tags.get("heritage:ref", tags.get("ref:ro:lmi", "")),
                    },
                }
            )
        RAW_OSM_GEOJSON.write_text(
            json.dumps({"type": "FeatureCollection", "features": raw_features}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"[A1] Salvat {len(raw_features)} elemente brute în {RAW_OSM_GEOJSON.name}")
    except Exception as exc:
        print(f"[A1] Overpass indisponibil ({exc}).")
        raw_features = load_raw_osm()
        if not raw_features:
            print("[A1] Avertisment: nu există date OSM salvate; continui doar cu setul LMI.")

    # 2) A2 + A3: Curățare OSM (în România, fără duplicate pe 100 m, clasificare categorie/județ) + îmbinare cu LMI
    places = []

    # Prioritate LMI (date verificate, descrieri complete)
    for item in LMI_PLACES:
        county = county_for_point(item["lat"], item["lon"], counties)
        if county != item["judet"]:
            print(f"  -> Avertisment LMI: «{item['nume']}» are județul {item['judet']}, dar coordonatele cad în {county}.")
        places.append(dict(item))

    # Adaugă din OSM doar dacă e într-un județ al României și nu există deja un loc la < 100 m
    outside_ro = 0
    for feat in raw_features:
        lon, lat = feat["geometry"]["coordinates"]
        county = county_for_point(lat, lon, counties)
        if county is None:
            outside_ro += 1
            continue
        props = feat["properties"]
        name = props["name"].strip()
        if len(name) < 3:
            continue
        if any(haversine_m(lat, lon, p["lat"], p["lon"]) < 100.0 for p in places):
            continue

        cat = classify_category(name, props)
        raw_access = (props.get("access") or "").lower()
        if raw_access in ("no", "private"):
            acces = "privat"
        elif raw_access in ("customers", "fee"):
            acces = "bilet"
        else:
            acces = "public"

        risc = "mediu" if cat in ("fabrica", "sanatoriu", "militar") else "scazut"
        desc = props.get("description") or f"Obiectiv identificat din OpenStreetMap ({cat}) în județul {county}."
        places.append(
            {
                "nume": name,
                "categorie": cat,
                "judet": county,
                "lat": lat,
                "lon": lon,
                "acces": acces,
                "risc": risc,
                "stare": "accesibil",
                "descriere": desc,
                "an_constructie": parse_year(props.get("start_date", "")),
                "cod_lmi": props.get("heritage", ""),
                "sursa": "osm",
                "osm_id": props["osm_id"],
                "rating_mediu": 0.0,
                "poza_url": "",
            }
        )

    # Limităm opțional dacă sunt mii? Păstrăm până la 350 cele mai relevante (LMI + primele OSM) ca să meargă instant în ArcGIS Online & browser
    places = places[:350]
    print(f"[A2] Eliminate {outside_ro} elemente OSM aflate în afara României")
    print(f"[A2+A3] Total locuri curate: {len(places)} (LMI: {len(LMI_PLACES)}, OSM adăugate: {len(places) - len(LMI_PLACES)})")

    # Export CSV (gata de upload în ArcGIS Online pentru Task A4)
    fieldnames = [
        "OBJECTID", "nume", "categorie", "judet", "lat", "lon", "acces", "risc",
        "stare", "descriere", "an_constructie", "cod_lmi", "sursa", "osm_id",
        "rating_mediu", "poza_url",
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for idx, p in enumerate(places, start=1):
            row = {"OBJECTID": idx, **p}
            writer.writerow(row)

    # Export GeoJSON (pentru ArcGIS Online sau GeoJSONLayer în frontend)
    geojson_features = []
    for idx, p in enumerate(places, start=1):
        props = {k: v for k, v in p.items() if k not in ("lat", "lon")}
        props["OBJECTID"] = idx
        geojson_features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [p["lon"], p["lat"]]},
                "properties": props,
            }
        )
    OUT_GEOJSON.write_text(
        json.dumps({"type": "FeatureCollection", "features": geojson_features}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[A3] Exportat: {OUT_CSV.name} și {OUT_GEOJSON.name}")


if __name__ == "__main__":
    main()
