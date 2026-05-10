'use client';

import { useRouter, useSearchParams } from 'next/navigation';
import { useState, useTransition } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { COUNTRIES, DISCIPLINES, LANGUAGES, SOURCES } from '@/lib/constants';

const ANY = '__any__';

export function SearchFilters() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [pending, startTransition] = useTransition();

  const [q, setQ] = useState(searchParams.get('q') ?? '');
  const [country, setCountry] = useState(searchParams.get('countries') ?? '');
  const [discipline, setDiscipline] = useState(searchParams.get('disciplines') ?? '');
  const [language, setLanguage] = useState(searchParams.get('languages') ?? '');
  const [source, setSource] = useState(searchParams.get('sources') ?? '');
  const [minStipend, setMinStipend] = useState(searchParams.get('min_stipend_chf') ?? '');
  const [deadlineBefore, setDeadlineBefore] = useState(searchParams.get('deadline_before') ?? '');

  function buildHref(): string {
    const sp = new URLSearchParams();
    if (q.trim()) sp.set('q', q.trim());
    if (country) sp.set('countries', country);
    if (discipline) sp.set('disciplines', discipline);
    if (language) sp.set('languages', language);
    if (source) sp.set('sources', source);
    if (minStipend) sp.set('min_stipend_chf', minStipend);
    if (deadlineBefore) sp.set('deadline_before', deadlineBefore);
    const qs = sp.toString();
    return qs ? `/search?${qs}` : '/search';
  }

  function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    startTransition(() => {
      router.push(buildHref());
    });
  }

  function onReset() {
    setQ('');
    setCountry('');
    setDiscipline('');
    setLanguage('');
    setSource('');
    setMinStipend('');
    setDeadlineBefore('');
    startTransition(() => {
      router.push('/search');
    });
  }

  return (
    <form
      onSubmit={onSubmit}
      className="grid gap-4 rounded-lg border border-border bg-card p-4"
    >
      <div className="grid gap-2">
        <Label htmlFor="q">Mots cles</Label>
        <Input
          id="q"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="ex: machine learning climate"
        />
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        <SingleSelect
          label="Pays"
          value={country}
          onChange={setCountry}
          options={COUNTRIES.map((c) => ({ value: c, label: c }))}
        />
        <SingleSelect
          label="Discipline"
          value={discipline}
          onChange={setDiscipline}
          options={DISCIPLINES.map((d) => ({ value: d, label: d }))}
        />
        <SingleSelect
          label="Langue"
          value={language}
          onChange={setLanguage}
          options={LANGUAGES.map((l) => ({ value: l.value, label: l.label }))}
        />
        <SingleSelect
          label="Source"
          value={source}
          onChange={setSource}
          options={SOURCES.map((s) => ({ value: s.value, label: s.label }))}
        />

        <div className="grid gap-2">
          <Label htmlFor="min_stipend_chf">Stipend min (CHF / mois)</Label>
          <Input
            id="min_stipend_chf"
            type="number"
            min={0}
            step={100}
            value={minStipend}
            onChange={(e) => setMinStipend(e.target.value)}
            placeholder="ex: 2000"
          />
        </div>

        <div className="grid gap-2">
          <Label htmlFor="deadline_before">Deadline avant le</Label>
          <Input
            id="deadline_before"
            type="date"
            value={deadlineBefore}
            onChange={(e) => setDeadlineBefore(e.target.value)}
          />
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        <Button type="submit" disabled={pending}>
          {pending ? 'Recherche...' : 'Rechercher'}
        </Button>
        <Button type="button" variant="ghost" onClick={onReset} disabled={pending}>
          Reinitialiser
        </Button>
      </div>
    </form>
  );
}

interface SingleSelectProps {
  label: string;
  value: string;
  onChange: (val: string) => void;
  options: { value: string; label: string }[];
}

function SingleSelect({ label, value, onChange, options }: SingleSelectProps) {
  return (
    <div className="grid gap-2">
      <Label>{label}</Label>
      <Select
        value={value || ANY}
        onValueChange={(v) => onChange(!v || v === ANY ? '' : v)}
      >
        <SelectTrigger>
          <SelectValue placeholder={`Toutes ${label.toLowerCase()}`} />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ANY}>Toutes</SelectItem>
          {options.map((opt) => (
            <SelectItem key={opt.value} value={opt.value}>
              {opt.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
