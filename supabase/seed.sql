-- Seed dev: quelques positions pour iterer sur l'UI sans avoir scrape Euraxess.
-- Idempotent grace au unique(hash).

insert into public.positions (
    source, source_id, hash, title, description, country, institution,
    disciplines, stipend_chf, stipend_raw, language, deadline, url
) values
(
    'euraxess', 'demo-1',
    encode(sha256('seed-1'::bytea), 'hex'),
    'PhD Position in Computational Neuroscience',
    'Joint PhD between EPFL and University of Geneva on large-scale neural network modeling for cognitive control.',
    'Switzerland', 'EPFL',
    array['Neuroscience', 'Computer Science'],
    4500.00, 'CHF 4500/month',
    'en',
    (current_date + interval '45 days')::date,
    'https://example.org/jobs/demo-1'
),
(
    'findaphd', 'demo-2',
    encode(sha256('seed-2'::bytea), 'hex'),
    'Doctoral Researcher in Climate Modeling',
    'Three year fully funded PhD on regional climate downscaling using deep learning surrogates.',
    'United Kingdom', 'University of Edinburgh',
    array['Climate Science', 'Machine Learning'],
    2400.00, 'GBP 19,237/year',
    'en',
    (current_date + interval '60 days')::date,
    'https://example.org/jobs/demo-2'
),
(
    'nature', 'demo-3',
    encode(sha256('seed-3'::bytea), 'hex'),
    'Doctorant en Histoire de l art moderne',
    'These doctorale FNS sur la circulation des estampes en Europe au XVIIe siecle.',
    'Switzerland', 'Universite de Lausanne',
    array['Art History', 'Humanities'],
    4200.00, 'CHF 4200/mois',
    'fr',
    (current_date + interval '30 days')::date,
    'https://example.org/jobs/demo-3'
)
on conflict (hash) do nothing;
