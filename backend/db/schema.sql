-- =====================================================================
-- ForgottenRO – schema bazei de date (Task B1)
-- PostgreSQL pe Supabase. Rulează în Supabase → SQL Editor → New query.
-- Scriptul poate fi rulat de mai multe ori: șterge și recreează tabelele.
--
-- place_oid = ObjectId2-ul punctului din Feature Layer-ul Locuri_Abandonate
-- (ArcGIS Online), adică ID-ul real (Object ID field) al layer-ului publicat.
-- ATENȚIE: NU câmpul OBJECTID. Acela e doar o coloană copiată din CSV; un loc
-- adăugat prin applyEdits (propunere aprobată) primește ObjectId2 automat, dar
-- OBJECTID rămâne gol. Pentru cele 198 de locuri inițiale valorile coincid.
-- NU e cheie străină: backendul verifică existența locului printr-un query pe
-- Feature Layer (where ObjectId2 = ...) înainte de a scrie.
-- =====================================================================

drop table if exists notifications       cascade;
drop table if exists outing_messages     cascade;
drop table if exists comments            cascade;
drop table if exists user_badges         cascade;
drop table if exists badges              cascade;
drop table if exists visits              cascade;
drop table if exists outing_participants cascade;
drop table if exists outings             cascade;
drop table if exists trip_stops          cascade;
drop table if exists trips               cascade;
drop table if exists photos              cascade;
drop table if exists status_reports      cascade;
drop table if exists reviews             cascade;
drop table if exists place_proposals     cascade;
drop table if exists users               cascade;

-- ---------------------------------------------------------------------
-- Conturi (autentificare proprie în Flask: bcrypt + JWT, nu Supabase Auth)
-- ---------------------------------------------------------------------
create table users (
    id               bigint generated always as identity primary key,
    username         varchar(50)  not null unique,
    email            varchar(255) not null unique,
    password_hash    varchar(255) not null,
    role             varchar(20)  not null default 'explorator'
                     check (role in ('explorator', 'moderator', 'admin')),
    oras             varchar(100),
    descriere_profil text,
    mod_descoperire  boolean      not null default true,   -- true = poze ascunse
    created_at       timestamptz  not null default now()
);

-- ---------------------------------------------------------------------
-- Propuneri de locuri noi + moderare
-- ---------------------------------------------------------------------
create table place_proposals (
    id          bigint generated always as identity primary key,
    user_id     bigint not null references users(id) on delete cascade,
    nume        varchar(200) not null,
    categorie   varchar(20)  not null
                check (categorie in ('fabrica','conac','cetate','gara','sanatoriu','militar','sat','altele')),
    judet       varchar(50),
    lat         double precision not null check (lat between 43.6 and 48.3),
    lon         double precision not null check (lon between 20.2 and 29.7),
    acces       varchar(20) not null check (acces in ('public','bilet','privat','interzis')),
    risc        varchar(20) not null check (risc in ('scazut','mediu','ridicat')),
    descriere   text,
    poza_url    varchar(500),
    status      varchar(20) not null default 'pending'
                check (status in ('pending','approved','rejected')),
    reviewed_by bigint references users(id) on delete set null,
    review_note text,
    place_oid   integer,               -- completat la aprobare: objectId întors de applyEdits (= ObjectId2)
    created_at  timestamptz not null default now()
);
create index idx_proposals_status on place_proposals(status);
create index idx_proposals_user   on place_proposals(user_id);

-- ---------------------------------------------------------------------
-- Recenzii, rapoarte de stare, poze
-- ---------------------------------------------------------------------
create table reviews (
    id             bigint generated always as identity primary key,
    user_id        bigint  not null references users(id) on delete cascade,
    place_oid      integer not null,
    rating_interes smallint not null check (rating_interes between 1 and 5),
    rating_acces   smallint not null check (rating_acces between 1 and 5),
    text           text,
    created_at     timestamptz not null default now(),
    unique (user_id, place_oid)
);
create index idx_reviews_place on reviews(place_oid);

create table status_reports (
    id         bigint generated always as identity primary key,
    user_id    bigint  not null references users(id) on delete cascade,
    place_oid  integer not null,
    status     varchar(20) not null
               check (status in ('accesibil','pazit','blocat','demolat','restaurat')),
    comentariu text,
    created_at timestamptz not null default now()
);
create index idx_reports_place on status_reports(place_oid, created_at desc);

create table photos (
    id         bigint generated always as identity primary key,
    user_id    bigint  not null references users(id) on delete cascade,
    place_oid  integer not null,
    url        varchar(500) not null,   -- URL din Supabase Storage (bucket place-photos)
    created_at timestamptz not null default now()
);
create index idx_photos_place on photos(place_oid);

-- ---------------------------------------------------------------------
-- Excursii și plimbări salvate
-- ---------------------------------------------------------------------
create table trips (
    id          bigint generated always as identity primary key,
    user_id     bigint not null references users(id) on delete cascade,
    nume        varchar(200) not null,
    tip         varchar(20)  not null check (tip in ('excursie','plimbare')),
    distanta_km double precision check (distanta_km >= 0),
    durata_min  integer check (durata_min >= 0),
    created_at  timestamptz not null default now()
);
create index idx_trips_user on trips(user_id);

create table trip_stops (
    id        bigint generated always as identity primary key,
    trip_id   bigint  not null references trips(id) on delete cascade,
    place_oid integer not null,
    ordine    smallint not null check (ordine >= 1),
    unique (trip_id, ordine)
);

-- ---------------------------------------------------------------------
-- Ieșiri în grup
-- ---------------------------------------------------------------------
create table outings (
    id              bigint generated always as identity primary key,
    organizer_id    bigint  not null references users(id) on delete cascade,
    place_oid       integer not null,
    trip_id         bigint references trips(id) on delete set null,   -- opțional
    data_ora        timestamptz not null,
    punct_intalnire varchar(300) not null,
    locuri_max      smallint not null check (locuri_max between 2 and 50),
    descriere       text,
    status          varchar(20) not null default 'deschisa'
                    check (status in ('deschisa','completa','anulata')),
    created_at      timestamptz not null default now()
);
create index idx_outings_status on outings(status, data_ora);

create table outing_participants (
    outing_id bigint not null references outings(id) on delete cascade,
    user_id   bigint not null references users(id)   on delete cascade,
    status    varchar(20) not null default 'inscris'
              check (status in ('inscris','confirmat','retras')),
    joined_at timestamptz not null default now(),
    primary key (outing_id, user_id)
);

-- ---------------------------------------------------------------------
-- Check-in GPS și badge-uri (extra)
-- ---------------------------------------------------------------------
create table visits (
    id         bigint generated always as identity primary key,
    user_id    bigint  not null references users(id) on delete cascade,
    place_oid  integer not null,
    lat        double precision not null,
    lon        double precision not null,
    distanta_m double precision not null check (distanta_m between 0 and 200),
    visited_at timestamptz not null default now()
);
create index idx_visits_user on visits(user_id);

create table badges (
    id        bigint generated always as identity primary key,
    cod       varchar(50)  not null unique,
    nume      varchar(100) not null,
    descriere text,
    regula    text
);

create table user_badges (
    user_id   bigint not null references users(id)  on delete cascade,
    badge_id  bigint not null references badges(id) on delete cascade,
    earned_at timestamptz not null default now(),
    primary key (user_id, badge_id)
);

-- ---------------------------------------------------------------------
-- Tabele în timp real (Supabase Realtime)
-- ---------------------------------------------------------------------
create table comments (
    id         bigint generated always as identity primary key,
    user_id    bigint  not null references users(id) on delete cascade,
    place_oid  integer not null,
    text       varchar(1000) not null,
    created_at timestamptz not null default now()
);
create index idx_comments_place on comments(place_oid, created_at);

create table outing_messages (
    id         bigint generated always as identity primary key,
    outing_id  bigint not null references outings(id) on delete cascade,
    user_id    bigint not null references users(id)   on delete cascade,
    text       varchar(1000) not null,
    created_at timestamptz not null default now()
);
create index idx_messages_outing on outing_messages(outing_id, created_at);

create table notifications (
    id         bigint generated always as identity primary key,
    user_id    bigint not null references users(id) on delete cascade,
    tip        varchar(50) not null,   -- ex. propunere_aprobata, propunere_respinsa, iesire_alaturare
    mesaj      text not null,
    citita     boolean not null default false,
    created_at timestamptz not null default now()
);
create index idx_notifications_user on notifications(user_id, citita);

-- Clientul Angular se abonează la INSERT-urile din aceste trei tabele.
alter publication supabase_realtime add table comments, outing_messages, notifications;

-- ---------------------------------------------------------------------
-- Row Level Security: activat pe toate tabelele, fără politici încă.
-- Flask folosește cheia service_role, care ocolește RLS, deci backendul
-- merge normal. Clientul (cheia anon) nu poate citi nimic până nu adăugăm
-- politicile (Task C2): comments public, outing_messages doar participanții,
-- notifications doar proprietarul.
--
-- DE DECIS până la C2/C11: login-ul e făcut de Flask, deci pentru Supabase
-- clientul Angular e mereu anonim, iar politicile „doar participanții” /
-- „doar proprietarul” nu au după ce să filtreze. Varianta uzuală: Flask
-- semnează tokenul și cu secretul JWT al proiectului Supabase (claim-uri
-- sub = id-ul din users, role = 'authenticated'), Angular îl trimite la
-- Supabase, iar politicile citesc (auth.jwt() ->> 'sub')::bigint.
-- ---------------------------------------------------------------------
alter table users               enable row level security;
alter table place_proposals     enable row level security;
alter table reviews             enable row level security;
alter table status_reports      enable row level security;
alter table photos              enable row level security;
alter table trips               enable row level security;
alter table trip_stops          enable row level security;
alter table outings             enable row level security;
alter table outing_participants enable row level security;
alter table visits              enable row level security;
alter table badges              enable row level security;
alter table user_badges         enable row level security;
alter table comments            enable row level security;
alter table outing_messages     enable row level security;
alter table notifications       enable row level security;
