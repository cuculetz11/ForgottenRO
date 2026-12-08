# Date GIS – ForgottenRO (`A1–A5`)

## Fișiere

| Fișier | Task | Ce conține |
|---|---|---|
| `overpass_query.ql` | A1 | Query Overpass QL pentru locurile abandonate (rulabil și pe https://overpass-turbo.eu) |
| `locuri_osm.geojson` | A1 | Export brut din OpenStreetMap |
| `fetch_judete.py` | A5 | Descarcă contururile celor 41 de județe + București din OSM și le simplifică |
| `judete_ro.geojson` | A5 | 42 de poligoane (`judet`, `cod`, `osm_id`) – sursa pentru layer-ul **Judete_RO** |
| `fetch_and_clean.py` | A1–A3 | Curăță datele OSM, le combină cu Lista Monumentelor Istorice și atribuie județul prin point-in-polygon pe `judete_ro.geojson` (locurile din afara României sunt eliminate) |
| `locuri_initiale.csv` | A4 | Setul curățat, gata de import în ArcGIS Online ca **Locuri_Abandonate** |
| `locuri_initiale.geojson` | A3 | Același set în GeoJSON (copiat și în `frontend/public/data/`, folosit cât timp layer-ul găzduit nu e configurat) |

### Regenerare

```bash
cd gis
python3 fetch_judete.py              # contururile județelor (doar când vrei date noi)
python3 fetch_and_clean.py           # descarcă OSM din nou + regenerează setul
python3 fetch_and_clean.py --offline # refolosește locuri_osm.geojson existent
cp locuri_initiale.geojson judete_ro.geojson ../frontend/public/data/
```

Doar biblioteca standard Python 3.10+. Date © OpenStreetMap contributors (ODbL).

## Schema `Locuri_Abandonate`

| Câmp | Tip | Domeniu de valori (listă fixă) |
|---|---|---|
| `nume` | String | – |
| `categorie` | String | `fabrica`, `conac`, `cetate`, `gara`, `sanatoriu`, `militar`, `sat`, `altele` |
| `judet` | String | numele județului, identic cu `judet` din **Judete_RO** |
| `acces` | String | `public`, `bilet`, `privat`, `interzis` |
| `risc` | String | `scazut`, `mediu`, `ridicat` |
| `stare` | String | `accesibil`, `pazit`, `blocat`, `demolat`, `restaurat` (opțional ca domeniu) |
| `descriere` | String (lungime 1000) | – |
| `an_constructie` | Integer | gol dacă nu se cunoaște |
| `cod_lmi`, `sursa`, `osm_id`, `poza_url` | String | `sursa`: `osm`, `lmi`, `utilizator` |
| `rating_mediu` | Double | – |

## A4 – Publicare `Locuri_Abandonate` în ArcGIS Online

1. Intră pe https://www.arcgis.com (sau https://location.arcgis.com pentru conturi ArcGIS Location Platform) → **Content** → **New item** → încarcă `locuri_initiale.csv`.
2. Alege **Add `locuri_initiale.csv` and create a hosted feature layer**.
3. La **Location settings** alege **Coordinates**, cu `lon` = Longitude și `lat` = Latitude.
4. La câmpuri verifică tipurile din tabelul de mai sus: `an_constructie` → Integer, `rating_mediu` → Double, `descriere` → String.
5. Titlu: **`Locuri_Abandonate`**, apoi **Save**.
6. Pe pagina item-ului → **Data** → **Fields** → selectează `categorie` → **Create List** și adaugă valorile din tabel (Label = textul afișat, Code = valoarea din tabel). Repetă pentru `acces` și `risc` (și opțional `stare`), apoi **Save**.
7. **Settings** → bifează **Enable editing** (cu **Add**, **Update**). E necesar pentru propunerile aprobate de moderatori (C7/B8).
8. **Share**: cel mai simplu e **Everyone (public)** pentru citire. Dacă rămâne privat, adaugă item-ul la cheia API: developers.arcgis.com → **API keys** → cheia voastră → **Set content item scopes**.
9. Pe pagina item-ului, în dreapta jos, copiază **URL**-ul layer-ului și adaugă `/0` la final: `https://services….arcgis.com/…/arcgis/rest/services/Locuri_Abandonate/FeatureServer/0`.

## A5 – Publicare `Judete_RO`

1. **Content** → **New item** → încarcă `judete_ro.geojson` → **Add and create a hosted feature layer**.
2. Titlu: **`Judete_RO`**, apoi **Save**. Editarea rămâne dezactivată, pentru că e un layer de referință.
3. **Share** la fel ca la A4 (public sau prin content item scopes ale cheii API).
4. Copiază URL-ul `…/Judete_RO/FeatureServer/0`.

## Configurare în frontend

Pune URL-urile în `frontend/src/environments/environment.ts` și în `environment.example.ts`, ca să le aibă toată echipa (URL-urile nu sunt secrete; cheia API este):

```ts
locuriFeatureLayerUrl: 'https://…/Locuri_Abandonate/FeatureServer/0',
judeteFeatureLayerUrl: 'https://…/Judete_RO/FeatureServer/0',
```

Cât timp sunt goale, harta folosește fișierele locale din `frontend/public/data/`. Badge-ul din colțul hărții arată ce sursă e activă (`ArcGIS FeatureLayer` sau `GeoJSON local`).
