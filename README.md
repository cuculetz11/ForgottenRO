# ForgottenRO – Trasee spre locurile uitate ale României

Aplicație web GIS (Proiect ISI) care afișează pe o hartă ArcGIS locurile abandonate din România (fabrici, conace, cetăți, gări părăsite, sanatorii) și generează trasee, excursii și plimbări către ele.

## Echipa

| Nume | Grupa | Rol |
|---|---|---|
| Viorel-Cosmin Cucu | 343C1 | Lider de echipă — Date GIS, ArcGIS & Rutare |
| Alexia-Ioana Oprisan | 344C4 | Backend Flask, Baza de date Supabase & RLS |
| Rares-Alexandru Anton | 344C4 | Frontend Angular UI, Filtre/Widgeturi & Realtime |

- **Board Trello:** https://trello.com/b/VskOe0Z7/forgottenro

## Structura repository-ului

```text
ForgottenRO/
├── frontend/   # Aplicația Angular 21 + Angular Material + ArcGIS Maps SDK (@arcgis/core)
├── backend/    # API REST Python Flask (Blueprints + Supabase PostgreSQL + JWT)
└── gis/        # Scripturi Overpass/curățare și seturile inițiale GeoJSON / CSV
```

## Pornire rapidă (Frontend)

1. Copiază fișierul de configurare local și completează cheia ta ArcGIS Developers:
   ```bash
   cp frontend/src/environments/environment.example.ts frontend/src/environments/environment.ts
   ```
2. Instalează dependențele și pornește serverul de dev:
   ```bash
   cd frontend
   npm install
   npm start
   ```
3. Deschide `http://localhost:4200`.

## Reguli Git (fără conflicte)

- **Cosmin:** `gis/` + `frontend/src/app/pages/map/` + `frontend/src/app/services/arcgis*`
- **Alexia:** `backend/` + scripturi SQL/RLS Supabase + `frontend/src/app/services/supabase.service.ts`
- **Rareș:** componente UI noi în `frontend/src/app/pages/` (login, register, profile, place-details, proposal, moderation, trip, walk, outings, chat)
- Lucrați pe branch-uri per task (ex. `feat/B1-supabase-schema`, `feat/A7-renderer`) și deschideți Pull Request către `main`.

