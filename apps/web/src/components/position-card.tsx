import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { formatDate, formatDaysUntil, formatStipend } from '@/lib/format';
import type { Position } from '@/lib/types';

const SOURCE_LABEL: Record<string, string> = {
  euraxess: 'Euraxess',
  findaphd: 'FindAPhD',
  phdportal: 'PhDportal',
  nature: 'Nature Careers',
  x: 'X',
  linkedin: 'LinkedIn',
  other: 'Autre',
};

export function PositionCard({ position }: { position: Position }) {
  const deadlineLabel = formatDate(position.deadline);
  const deadlineHint = formatDaysUntil(position.deadline);
  const sourceLabel = SOURCE_LABEL[position.source] ?? position.source;

  return (
    <Card className="flex h-full flex-col">
      <CardHeader className="space-y-2">
        <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
          <Badge variant="secondary">{sourceLabel}</Badge>
          {position.country ? <span>{position.country}</span> : null}
          {position.institution ? <span>- {position.institution}</span> : null}
        </div>
        <CardTitle className="text-base leading-snug">
          <a
            href={position.url}
            target="_blank"
            rel="noopener noreferrer"
            className="hover:underline"
          >
            {position.title}
          </a>
        </CardTitle>
      </CardHeader>
      <CardContent className="mt-auto flex flex-col gap-3 text-sm">
        {position.disciplines && position.disciplines.length > 0 ? (
          <div className="flex flex-wrap gap-1">
            {position.disciplines.slice(0, 4).map((d) => (
              <Badge key={d} variant="outline" className="text-[11px]">
                {d}
              </Badge>
            ))}
          </div>
        ) : null}
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-muted-foreground">
          <span>{formatStipend(position.stipend_chf)}</span>
          {deadlineLabel ? (
            <span title={deadlineHint}>
              Deadline: <strong className="text-foreground">{deadlineLabel}</strong>
              {deadlineHint ? ` (${deadlineHint})` : ''}
            </span>
          ) : null}
        </div>
      </CardContent>
    </Card>
  );
}
