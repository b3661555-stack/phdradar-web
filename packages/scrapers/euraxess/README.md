# Scraper Euraxess

Worker Python 3.12 async qui aspire les annonces de PhD finances depuis
[Euraxess](https://euraxess.ec.europa.eu/jobs/search) et les insere dans la table `public.positions`
via la service role key Supabase.

## Setup local

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e .[dev]
cp .env.example .env
# editer .env: SUPABASE_URL, SUPABASE_SERVICE_KEY (Project Settings > API > service_role)
python -m euraxess --limit 50 --log-level INFO
# dry-run pour itererer sans toucher la DB:
python -m euraxess --limit 20 --dry-run
```

## Tests

```bash
pip install -e .[dev]
pytest -q
ruff check src tests
```

## Deploiement Fly.io

```bash
flyctl launch --no-deploy --copy-config --name phdradar-scraper-euraxess --org personal
flyctl secrets set SUPABASE_URL=... SUPABASE_SERVICE_KEY=... \
                   EUR_TO_CHF=0.95 GBP_TO_CHF=1.10 USD_TO_CHF=0.88
flyctl deploy
# Cron via Fly Machines (ne facture que pendant l'execution)
flyctl machine run . --schedule "0 */6 * * *" --restart no \
  --region fra --vm-memory 256 --vm-cpus 1
```

## Limites Sprint 1

- Le rate des taux de change est fixe dans `.env`. Sprint 2 introduira un fallback API.
- Le parsing HTML cible la page publique stable `/jobs/search`. Si la structure change cote Euraxess,
  les selecteurs `div.field--name-body` et co. peuvent casser - couvrir avec fixtures HTML.
- Pas encore d'extraction LLM des descriptions (Sprint 2 via Groq).
