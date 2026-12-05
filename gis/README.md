# Date GIS – ForgottenRO (`A1–A5`)

## Fișiere generate (`A1–A3`)
- `overpass_query.ql` — query Overpass QL pentru locurile abandonate din România (rulabil și pe https://overpass-turbo.eu)
- `fetch_and_clean.py` — script Python care rulează query-ul Overpass (`A1`), curăță și clasifică datele (`A2`) și le combină cu Lista Monumentelor Istorice (`A3`)
- `locuri_osm.geojson` — export brut din OpenStreetMap
- `locuri_initiale.csv` — setul curățat gata de upload în ArcGIS Online (`A4`)
- `locuri_initiale.geojson` — același set în format GeoJSON (folosit și în frontend până la/împreună cu Feature Layer-ul găzduit)

## Publicare în ArcGIS Online / Location Platform (`A4` & `A5`)
1. Intră pe https://location.arcgis.com sau https://developers.arcgis.com → **Layers** → **Create data** → **Import data**.
2. Încarcă `locuri_initiale.csv` (câmpuri de coordonate: `lat`, `lon`), denumește layer-ul **`Locuri_Abandonate`**, și definește domeniile de valori:
   - `categorie`: `fabrica`, `conac`, `cetate`, `gara`, `sanatoriu`, `militar`, `sat`, `altele`
   - `acces`: `public`, `bilet`, `privat`, `interzis`
   - `risc`: `scazut`, `mediu`, `ridicat`
3. Copiază URL-ul Feature Layer-ului (`.../FeatureServer/0`) și adaugă-l în **API Keys → Maps, layers, and data → Set content item scopes**.
4. Pune URL-ul în `frontend/src/environments/environment.ts` la `locuriFeatureLayerUrl`.

