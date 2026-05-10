-- PhDRadar - Initial schema
-- Region: Frankfurt (eu-central-1)
-- Conventions:
--   * Singular table names? No. Plural: positions, profiles, alert_profiles, notifications_sent, waitlist.
--   * RLS on every table that touches user data.
--   * Hash-based dedup on positions.hash (sha256(source + source_id + title + deadline)).

----------------------------------------------------------------------
-- Extensions
----------------------------------------------------------------------
create extension if not exists "pgcrypto";
create extension if not exists "pg_trgm";
create extension if not exists "citext";

----------------------------------------------------------------------
-- Enums
----------------------------------------------------------------------
do $$
begin
    if not exists (select 1 from pg_type where typname = 'alert_frequency') then
        create type alert_frequency as enum ('instant', 'daily', 'weekly');
    end if;

    if not exists (select 1 from pg_type where typname = 'notification_channel') then
        create type notification_channel as enum ('email', 'webpush');
    end if;

    if not exists (select 1 from pg_type where typname = 'position_source') then
        create type position_source as enum (
            'euraxess',
            'findaphd',
            'phdportal',
            'nature',
            'x',
            'linkedin',
            'other'
        );
    end if;
end$$;

----------------------------------------------------------------------
-- Table: positions
----------------------------------------------------------------------
create table if not exists public.positions (
    id              uuid primary key default gen_random_uuid(),
    source          position_source not null,
    source_id       text not null,
    hash            text not null unique,
    title           text not null,
    description     text,
    country         text,
    institution     text,
    disciplines     text[] default '{}'::text[],
    stipend_chf     numeric(10, 2),
    stipend_raw     text,
    language        text,
    deadline        date,
    posted_at       timestamptz,
    url             text not null,
    raw             jsonb,
    scraped_at      timestamptz not null default now(),
    updated_at      timestamptz not null default now(),
    tsv             tsvector generated always as (
                        setweight(to_tsvector('simple', coalesce(title, '')), 'A') ||
                        setweight(to_tsvector('simple', coalesce(institution, '')), 'B') ||
                        setweight(to_tsvector('simple', coalesce(description, '')), 'C')
                    ) stored
);

create index if not exists positions_tsv_idx        on public.positions using gin (tsv);
create index if not exists positions_disciplines_idx on public.positions using gin (disciplines);
create index if not exists positions_country_idx    on public.positions (country);
create index if not exists positions_deadline_idx   on public.positions (deadline);
create index if not exists positions_stipend_idx    on public.positions (stipend_chf);
create index if not exists positions_source_idx     on public.positions (source);
create index if not exists positions_scraped_at_idx on public.positions (scraped_at desc);

----------------------------------------------------------------------
-- Table: profiles (1:1 avec auth.users)
----------------------------------------------------------------------
create table if not exists public.profiles (
    id          uuid primary key references auth.users(id) on delete cascade,
    email       citext unique,
    full_name   text,
    locale      text default 'fr',
    is_premium  boolean not null default false,
    created_at  timestamptz not null default now(),
    updated_at  timestamptz not null default now()
);

----------------------------------------------------------------------
-- Table: alert_profiles
----------------------------------------------------------------------
create table if not exists public.alert_profiles (
    id                  uuid primary key default gen_random_uuid(),
    user_id             uuid not null references public.profiles(id) on delete cascade,
    name                text not null,
    query               text,
    countries           text[] default '{}'::text[],
    disciplines         text[] default '{}'::text[],
    languages           text[] default '{}'::text[],
    min_stipend_chf     numeric(10, 2),
    max_deadline_days   int,
    frequency           alert_frequency not null default 'daily',
    active              boolean not null default true,
    created_at          timestamptz not null default now(),
    updated_at          timestamptz not null default now()
);

create index if not exists alert_profiles_user_idx on public.alert_profiles (user_id);
create index if not exists alert_profiles_active_idx on public.alert_profiles (active) where active = true;

----------------------------------------------------------------------
-- Table: notifications_sent
----------------------------------------------------------------------
create table if not exists public.notifications_sent (
    id              uuid primary key default gen_random_uuid(),
    user_id         uuid not null references public.profiles(id) on delete cascade,
    alert_profile_id uuid references public.alert_profiles(id) on delete set null,
    position_id     uuid not null references public.positions(id) on delete cascade,
    channel         notification_channel not null default 'email',
    sent_at         timestamptz not null default now(),
    unique (user_id, position_id, alert_profile_id)
);

create index if not exists notifications_sent_user_idx on public.notifications_sent (user_id);
create index if not exists notifications_sent_position_idx on public.notifications_sent (position_id);

----------------------------------------------------------------------
-- Table: waitlist
----------------------------------------------------------------------
create table if not exists public.waitlist (
    id          uuid primary key default gen_random_uuid(),
    email       citext not null unique,
    locale      text default 'fr',
    referrer    text,
    user_agent  text,
    created_at  timestamptz not null default now()
);

----------------------------------------------------------------------
-- updated_at triggers
----------------------------------------------------------------------
create or replace function public.tg_set_updated_at()
returns trigger
language plpgsql
as $$
begin
    new.updated_at := now();
    return new;
end;
$$;

drop trigger if exists positions_set_updated_at on public.positions;
create trigger positions_set_updated_at
    before update on public.positions
    for each row execute function public.tg_set_updated_at();

drop trigger if exists profiles_set_updated_at on public.profiles;
create trigger profiles_set_updated_at
    before update on public.profiles
    for each row execute function public.tg_set_updated_at();

drop trigger if exists alert_profiles_set_updated_at on public.alert_profiles;
create trigger alert_profiles_set_updated_at
    before update on public.alert_profiles
    for each row execute function public.tg_set_updated_at();

----------------------------------------------------------------------
-- Auto-create profile on auth.users insert
----------------------------------------------------------------------
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
    insert into public.profiles (id, email, full_name, locale)
    values (
        new.id,
        new.email,
        coalesce(new.raw_user_meta_data ->> 'full_name', null),
        coalesce(new.raw_user_meta_data ->> 'locale', 'fr')
    )
    on conflict (id) do nothing;
    return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
    after insert on auth.users
    for each row execute function public.handle_new_user();

----------------------------------------------------------------------
-- RLS
----------------------------------------------------------------------
alter table public.positions          enable row level security;
alter table public.profiles           enable row level security;
alter table public.alert_profiles     enable row level security;
alter table public.notifications_sent enable row level security;
alter table public.waitlist           enable row level security;

-- positions: lecture publique, ecriture service role uniquement
drop policy if exists "positions_select_public" on public.positions;
create policy "positions_select_public"
    on public.positions
    for select
    using (true);

-- profiles: l'utilisateur voit et modifie son propre profil
drop policy if exists "profiles_select_own" on public.profiles;
create policy "profiles_select_own"
    on public.profiles
    for select
    using (auth.uid() = id);

drop policy if exists "profiles_update_own" on public.profiles;
create policy "profiles_update_own"
    on public.profiles
    for update
    using (auth.uid() = id)
    with check (auth.uid() = id);

-- alert_profiles: CRUD restreint au proprietaire
drop policy if exists "alert_profiles_select_own" on public.alert_profiles;
create policy "alert_profiles_select_own"
    on public.alert_profiles
    for select
    using (auth.uid() = user_id);

drop policy if exists "alert_profiles_insert_own" on public.alert_profiles;
create policy "alert_profiles_insert_own"
    on public.alert_profiles
    for insert
    with check (auth.uid() = user_id);

drop policy if exists "alert_profiles_update_own" on public.alert_profiles;
create policy "alert_profiles_update_own"
    on public.alert_profiles
    for update
    using (auth.uid() = user_id)
    with check (auth.uid() = user_id);

drop policy if exists "alert_profiles_delete_own" on public.alert_profiles;
create policy "alert_profiles_delete_own"
    on public.alert_profiles
    for delete
    using (auth.uid() = user_id);

-- notifications_sent: lecture seule par le proprietaire
drop policy if exists "notifications_sent_select_own" on public.notifications_sent;
create policy "notifications_sent_select_own"
    on public.notifications_sent
    for select
    using (auth.uid() = user_id);

-- waitlist: insert public, pas de lecture par les anonymes
drop policy if exists "waitlist_insert_public" on public.waitlist;
create policy "waitlist_insert_public"
    on public.waitlist
    for insert
    with check (true);

----------------------------------------------------------------------
-- Fonction: search_positions
-- Utilisee par Next.js via supabase.rpc('search_positions', { ... }).
----------------------------------------------------------------------
create or replace function public.search_positions(
    p_query             text default null,
    p_countries         text[] default null,
    p_disciplines       text[] default null,
    p_languages         text[] default null,
    p_min_stipend_chf   numeric default null,
    p_deadline_before   date default null,
    p_sources           text[] default null,
    p_limit             int default 20,
    p_offset            int default 0
)
returns table (
    id              uuid,
    source          position_source,
    source_id       text,
    title           text,
    description     text,
    country         text,
    institution     text,
    disciplines     text[],
    stipend_chf     numeric,
    language        text,
    deadline        date,
    posted_at       timestamptz,
    url             text,
    scraped_at      timestamptz,
    rank            real
)
language sql
stable
security definer
set search_path = public
as $$
    with q as (
        select case
            when p_query is null or length(trim(p_query)) = 0 then null
            else websearch_to_tsquery('simple', p_query)
        end as tsq
    )
    select
        p.id,
        p.source,
        p.source_id,
        p.title,
        p.description,
        p.country,
        p.institution,
        p.disciplines,
        p.stipend_chf,
        p.language,
        p.deadline,
        p.posted_at,
        p.url,
        p.scraped_at,
        case
            when (select tsq from q) is null then 0::real
            else ts_rank(p.tsv, (select tsq from q))
        end as rank
    from public.positions p, q
    where (q.tsq is null or p.tsv @@ q.tsq)
      and (p_countries is null or array_length(p_countries, 1) is null or p.country = any(p_countries))
      and (p_disciplines is null or array_length(p_disciplines, 1) is null or p.disciplines && p_disciplines)
      and (p_languages is null or array_length(p_languages, 1) is null or p.language = any(p_languages))
      and (p_min_stipend_chf is null or p.stipend_chf is null or p.stipend_chf >= p_min_stipend_chf)
      and (p_deadline_before is null or p.deadline is null or p.deadline <= p_deadline_before)
      and (p_sources is null or array_length(p_sources, 1) is null or p.source::text = any(p_sources))
    order by
        case when (select tsq from q) is null then 0 else ts_rank(p.tsv, (select tsq from q)) end desc,
        p.deadline asc nulls last,
        p.scraped_at desc
    limit greatest(p_limit, 1)
    offset greatest(p_offset, 0);
$$;

grant execute on function public.search_positions(
    text, text[], text[], text[], numeric, date, text[], int, int
) to anon, authenticated;

----------------------------------------------------------------------
-- Vue de comptage pour la pagination cote UI
----------------------------------------------------------------------
create or replace function public.count_positions(
    p_query             text default null,
    p_countries         text[] default null,
    p_disciplines       text[] default null,
    p_languages         text[] default null,
    p_min_stipend_chf   numeric default null,
    p_deadline_before   date default null,
    p_sources           text[] default null
)
returns bigint
language sql
stable
security definer
set search_path = public
as $$
    with q as (
        select case
            when p_query is null or length(trim(p_query)) = 0 then null
            else websearch_to_tsquery('simple', p_query)
        end as tsq
    )
    select count(*)::bigint
    from public.positions p, q
    where (q.tsq is null or p.tsv @@ q.tsq)
      and (p_countries is null or array_length(p_countries, 1) is null or p.country = any(p_countries))
      and (p_disciplines is null or array_length(p_disciplines, 1) is null or p.disciplines && p_disciplines)
      and (p_languages is null or array_length(p_languages, 1) is null or p.language = any(p_languages))
      and (p_min_stipend_chf is null or p.stipend_chf is null or p.stipend_chf >= p_min_stipend_chf)
      and (p_deadline_before is null or p.deadline is null or p.deadline <= p_deadline_before)
      and (p_sources is null or array_length(p_sources, 1) is null or p.source::text = any(p_sources));
$$;

grant execute on function public.count_positions(
    text, text[], text[], text[], numeric, date, text[]
) to anon, authenticated;
