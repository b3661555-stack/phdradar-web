export type PositionSource =
  | 'euraxess'
  | 'findaphd'
  | 'phdportal'
  | 'nature'
  | 'x'
  | 'linkedin'
  | 'other';

export interface Position {
  id: string;
  source: PositionSource;
  source_id: string;
  title: string;
  description: string | null;
  country: string | null;
  institution: string | null;
  disciplines: string[] | null;
  stipend_chf: number | null;
  language: string | null;
  deadline: string | null;
  posted_at: string | null;
  url: string;
  scraped_at: string;
  rank?: number;
}
