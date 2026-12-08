-- =====================================================================
-- ForgottenRO – date inițiale (Task B1). Rulează după schema.sql.
-- Utilizatorii de test se creează prin POST /api/auth/register (B3),
-- ca parolele să fie criptate cu bcrypt de backend.
-- =====================================================================

insert into badges (cod, nume, descriere, regula) values
  ('primul_pas',   'Primul pas',        'Primul check-in la un loc abandonat',      'visits >= 1'),
  ('explorator_10','Explorator',        '10 locuri vizitate',                        'visits distincte >= 10'),
  ('castelan',     'Castelan',          '5 cetăți vizitate',                         'visits categorie=cetate >= 5'),
  ('industrial',   'Arheolog industrial','5 fabrici vizitate',                       'visits categorie=fabrica >= 5'),
  ('nomad',        'Nomad',             'Locuri vizitate în 5 județe diferite',     'judete distincte >= 5'),
  ('cartograf',    'Cartograf',         'Prima propunere aprobată de un moderator',  'place_proposals approved >= 1'),
  ('critic',       'Critic',            '10 recenzii scrise',                        'reviews >= 10'),
  ('in_gasca',     'În gașcă',          'Prima participare la o ieșire în grup',     'outing_participants >= 1')
on conflict (cod) do nothing;
