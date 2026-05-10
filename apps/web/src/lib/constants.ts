import type { PositionSource } from '@/lib/types';

export const COUNTRIES = [
  'Switzerland',
  'United Kingdom',
  'Germany',
  'France',
  'Netherlands',
  'Belgium',
  'Austria',
  'Italy',
  'Spain',
  'Sweden',
  'Norway',
  'Denmark',
  'Finland',
  'Ireland',
  'Portugal',
  'Czech Republic',
  'Poland',
  'United States',
  'Canada',
  'Australia',
] as const;

export const LANGUAGES = [
  { value: 'en', label: 'Anglais' },
  { value: 'fr', label: 'Francais' },
  { value: 'de', label: 'Allemand' },
  { value: 'it', label: 'Italien' },
  { value: 'es', label: 'Espagnol' },
] as const;

export const DISCIPLINES = [
  'Computer Science',
  'Machine Learning',
  'Mathematics',
  'Physics',
  'Chemistry',
  'Biology',
  'Neuroscience',
  'Medicine',
  'Engineering',
  'Climate Science',
  'Earth Science',
  'Economics',
  'Psychology',
  'Sociology',
  'Linguistics',
  'Art History',
  'Humanities',
  'Law',
] as const;

export const SOURCES: { value: PositionSource; label: string }[] = [
  { value: 'euraxess', label: 'Euraxess' },
  { value: 'findaphd', label: 'FindAPhD' },
  { value: 'phdportal', label: 'PhDportal' },
  { value: 'nature', label: 'Nature Careers' },
  { value: 'x', label: 'X' },
  { value: 'linkedin', label: 'LinkedIn' },
];
