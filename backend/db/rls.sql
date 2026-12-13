-- =====================================================================
-- ForgottenRO – politici Row Level Security (Task C2)
-- Rulează în Supabase → SQL Editor după schema.sql.
--
-- Angular doar citește comments, outing_messages și notifications; toate
-- scrierile trec prin Flask (cheia secretă ocolește RLS).
-- Utilizatorul logat e luat din tokenul Flask: sub = users.id,
-- role = 'authenticated', semnat cu Legacy JWT Secret din Supabase.
-- =====================================================================

-- id-ul utilizatorului logat, sau null dacă nu e logat
create or replace function public.current_user_id()
returns bigint
language sql
stable
set search_path = ''
as $$
    select case
        when (auth.jwt() ->> 'sub') ~ '^[0-9]+$' then (auth.jwt() ->> 'sub')::bigint
    end
$$;

-- organizator sau participant (neretras) al ieșirii
-- security definer: trebuie să citească outings/outing_participants, care n-au politici
create or replace function public.is_outing_member(p_outing_id bigint)
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
    select exists (
               select 1 from public.outings o
               where o.id = p_outing_id
                 and o.organizer_id = public.current_user_id()
           )
        or exists (
               select 1 from public.outing_participants p
               where p.outing_id = p_outing_id
                 and p.user_id   = public.current_user_id()
                 and p.status   <> 'retras'
           )
$$;

revoke execute on function public.is_outing_member(bigint) from public, anon;
grant  execute on function public.is_outing_member(bigint) to authenticated;
grant  execute on function public.current_user_id()        to anon, authenticated;

grant select on public.comments        to anon, authenticated;
grant select on public.outing_messages to authenticated;
grant select on public.notifications   to authenticated;

-- comments: publice
drop policy if exists comments_select_public on public.comments;
create policy comments_select_public
    on public.comments
    for select
    to anon, authenticated
    using (true);

-- outing_messages: doar membrii ieșirii
drop policy if exists outing_messages_select_members on public.outing_messages;
create policy outing_messages_select_members
    on public.outing_messages
    for select
    to authenticated
    using (public.is_outing_member(outing_id));

-- notifications: doar proprietarul
drop policy if exists notifications_select_owner on public.notifications;
create policy notifications_select_owner
    on public.notifications
    for select
    to authenticated
    using (user_id = public.current_user_id());

-- Test (simulează utilizatorul 1):
--   begin;
--   set local role authenticated;
--   select set_config('request.jwt.claims', '{"sub":"1","role":"authenticated"}', true);
--   select * from notifications;
--   rollback;
