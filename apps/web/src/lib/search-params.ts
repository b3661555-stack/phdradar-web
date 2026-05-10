import { z } from 'zod';

const csvArray = z
  .string()
  .optional()
  .transform((val) =>
    val
      ? val
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean)
      : [],
  );

export const searchParamsSchema = z.object({
  q: z.string().trim().optional().default(''),
  countries: csvArray,
  disciplines: csvArray,
  languages: csvArray,
  sources: csvArray,
  min_stipend_chf: z.coerce.number().nonnegative().optional(),
  deadline_before: z.string().optional(),
  page: z.coerce.number().int().positive().default(1),
});

export type SearchParams = z.infer<typeof searchParamsSchema>;

export const PAGE_SIZE = 20;

export function parseSearchParams(input: Record<string, string | string[] | undefined>): SearchParams {
  const flat: Record<string, string | undefined> = {};
  for (const [key, value] of Object.entries(input)) {
    if (Array.isArray(value)) {
      flat[key] = value.join(',');
    } else {
      flat[key] = value;
    }
  }
  const parsed = searchParamsSchema.safeParse(flat);
  if (!parsed.success) {
    return searchParamsSchema.parse({});
  }
  return parsed.data;
}

export function searchParamsToQueryString(params: Partial<SearchParams>): string {
  const sp = new URLSearchParams();
  if (params.q) sp.set('q', params.q);
  if (params.countries?.length) sp.set('countries', params.countries.join(','));
  if (params.disciplines?.length) sp.set('disciplines', params.disciplines.join(','));
  if (params.languages?.length) sp.set('languages', params.languages.join(','));
  if (params.sources?.length) sp.set('sources', params.sources.join(','));
  if (params.min_stipend_chf != null) sp.set('min_stipend_chf', String(params.min_stipend_chf));
  if (params.deadline_before) sp.set('deadline_before', params.deadline_before);
  if (params.page && params.page > 1) sp.set('page', String(params.page));
  return sp.toString();
}
