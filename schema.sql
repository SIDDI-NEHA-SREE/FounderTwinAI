-- Run this script in Supabase SQL Editor.
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  phone text,
  full_name text,
  location text,
  preferred_language text default 'English',
  founder_type text,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists public.businesses (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  name text not null,
  idea text not null,
  category text,
  location text,
  budget numeric default 0,
  target_customers text,
  stage text default 'Idea',
  created_at timestamptz default now()
);

create table if not exists public.evidence (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  business_id uuid not null references public.businesses(id) on delete cascade,
  evidence_type text,
  title text,
  content text,
  source_type text,
  created_at timestamptz default now()
);

create table if not exists public.financial_scenarios (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  business_id uuid not null references public.businesses(id) on delete cascade,
  scenario_name text,
  inputs jsonb,
  results jsonb,
  created_at timestamptz default now()
);

create table if not exists public.tasks (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  business_id uuid not null references public.businesses(id) on delete cascade,
  task text not null,
  due_date date,
  priority text default 'Medium',
  status text default 'pending',
  created_at timestamptz default now()
);

create table if not exists public.opportunities (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  business_id uuid not null references public.businesses(id) on delete cascade,
  kind text,
  name text not null,
  details text,
  source_url text,
  location text,
  created_at timestamptz default now()
);

alter table public.profiles enable row level security;
alter table public.businesses enable row level security;
alter table public.evidence enable row level security;
alter table public.financial_scenarios enable row level security;
alter table public.tasks enable row level security;
alter table public.opportunities enable row level security;

-- Users can only access their own rows. Supabase Auth UID is used.
create policy "profile owner access" on public.profiles for all using (auth.uid() = id) with check (auth.uid() = id);
create policy "business owner access" on public.businesses for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "evidence owner access" on public.evidence for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "finance owner access" on public.financial_scenarios for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "task owner access" on public.tasks for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "opportunity owner access" on public.opportunities for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
