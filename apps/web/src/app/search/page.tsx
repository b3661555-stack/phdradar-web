import { Pagination } from '@/components/pagination';
import { PositionCard } from '@/components/position-card';
import { SearchFilters } from '@/components/search-filters';
import { PAGE_SIZE, parseSearchParams } from '@/lib/search-params';
import { createSupabaseServerClient } from '@/lib/supabase/server';
import type { Position } from '@/lib/types';

export const dynamic = 'force-dynamic';

interface PageProps {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}

export default async function SearchPage({ searchParams }: PageProps) {
  const raw = await searchParams;
  const params = parseSearchParams(raw);

  const supabase = await createSupabaseServerClient();

  const offset = (params.page - 1) * PAGE_SIZE;
  const limit = PAGE_SIZE + 1; // +1 pour detecter "page suivante existe"

  const rpcArgs = {
    p_query: params.q || null,
    p_countries: params.countries.length ? params.countries : null,
    p_disciplines: params.disciplines.length ? params.disciplines : null,
    p_languages: params.languages.length ? params.languages : null,
    p_min_stipend_chf: params.min_stipend_chf ?? null,
    p_deadline_before: params.deadline_before || null,
    p_sources: params.sources.length ? params.sources : null,
    p_limit: limit,
    p_offset: offset,
  };

  const { data, error } = await supabase.rpc('search_positions', rpcArgs);

  const rows = (data ?? []) as Position[];
  const hasNext = rows.length > PAGE_SIZE;
  const visible = rows.slice(0, PAGE_SIZE);

  return (
    <section className="flex flex-col gap-6">
      <header className="flex flex-col gap-2">
        <h1 className="text-2xl font-semibold tracking-tight">Recherche d&apos;opportunites</h1>
        <p className="text-sm text-muted-foreground">
          Filtrez par pays, discipline, stipend net en CHF et deadline. Toutes les sources sont
          fusionnees et dedupliquees.
        </p>
      </header>

      <SearchFilters />

      {error ? (
        <div className="rounded-md border border-destructive/40 bg-destructive/10 px-4 py-3 text-sm text-destructive">
          Erreur de recherche: {error.message}
        </div>
      ) : null}

      {visible.length === 0 && !error ? (
        <div className="rounded-md border border-border bg-card px-4 py-12 text-center text-sm text-muted-foreground">
          Aucune opportunite ne correspond aux filtres.
        </div>
      ) : null}

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {visible.map((position) => (
          <PositionCard key={position.id} position={position} />
        ))}
      </div>

      {(visible.length > 0 || params.page > 1) && (
        <Pagination current={params} hasNext={hasNext} />
      )}
    </section>
  );
}
