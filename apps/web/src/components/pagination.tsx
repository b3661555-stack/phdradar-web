import Link from 'next/link';
import { buttonVariants } from '@/components/ui/button';
import { cn } from '@/lib/utils';
import { searchParamsToQueryString, type SearchParams } from '@/lib/search-params';

interface PaginationProps {
  current: SearchParams;
  hasNext: boolean;
}

export function Pagination({ current, hasNext }: PaginationProps) {
  const prevDisabled = current.page <= 1;
  const prevPage = Math.max(1, current.page - 1);
  const nextPage = current.page + 1;

  const prevHref = `/search?${searchParamsToQueryString({ ...current, page: prevPage })}`;
  const nextHref = `/search?${searchParamsToQueryString({ ...current, page: nextPage })}`;

  const baseClass = cn(buttonVariants({ variant: 'outline' }));
  const disabledClass = 'pointer-events-none opacity-50';

  return (
    <div className="flex items-center justify-between gap-2">
      <Link
        href={prevHref}
        className={cn(baseClass, prevDisabled && disabledClass)}
        aria-disabled={prevDisabled}
        tabIndex={prevDisabled ? -1 : undefined}
      >
        Precedent
      </Link>
      <span className="text-sm text-muted-foreground">Page {current.page}</span>
      <Link
        href={nextHref}
        className={cn(baseClass, !hasNext && disabledClass)}
        aria-disabled={!hasNext}
        tabIndex={!hasNext ? -1 : undefined}
      >
        Suivant
      </Link>
    </div>
  );
}
