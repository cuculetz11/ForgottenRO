# Backend Flask – ForgottenRO

Folder rezervat pentru API-ul REST Python Flask + PostgreSQL (Supabase) — **Responsabil: Alexia-Ioana Oprisan (`B1–B14`)**.

## Structura propusă (Blueprints)
- `/api/auth` — înregistrare, login (`bcrypt` + `flask-jwt-extended`)
- `/api/users` — profil, setări (`mod_descoperire`)
- `/api/proposals` — propuneri locuri noi, verificare duplicat 100 m, upload Supabase Storage, moderare
- `/api/places` — recenzii, rapoarte de stare
- `/api/trips` — excursii și plimbări salvate (`trips`, `trip_stops`)
- `/api/outings` — ieșiri în grup (creare, listă, alăturare, retragere, mesaje)
- `/api/visits` — check-in GPS + badge-uri (extra)
- `/api/admin` — gestionare utilizatori și roluri

