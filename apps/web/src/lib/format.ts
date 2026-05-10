const dateFormatter = new Intl.DateTimeFormat('fr-CH', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
});

const stipendFormatter = new Intl.NumberFormat('fr-CH', {
  style: 'currency',
  currency: 'CHF',
  maximumFractionDigits: 0,
});

export function formatDate(value: string | null): string {
  if (!value) return '';
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return '';
  return dateFormatter.format(d);
}

export function formatStipend(value: number | null): string {
  if (value == null) return 'Stipend non communique';
  return `${stipendFormatter.format(value)} / mois`;
}

export function formatDaysUntil(value: string | null): string {
  if (!value) return '';
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return '';
  const diff = Math.ceil((d.getTime() - Date.now()) / (1000 * 60 * 60 * 24));
  if (diff < 0) return 'Echu';
  if (diff === 0) return "Aujourd'hui";
  if (diff === 1) return 'Demain';
  return `Dans ${diff} jours`;
}
