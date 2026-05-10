# PhDRadar

Agregateur mondial des opportunites de PhD financees, avec alertes email hyper personnalisees.

Sources cibles: FindAPhD, Euraxess, PhDportal, Nature Careers, X, LinkedIn.

## Stack

- Frontend: Next.js 15 (App Router) + TypeScript + Tailwind + shadcn/ui, deploye sur Cloudflare Pages.
- Auth + base de donnees: Supabase (region Frankfurt).
- Workers scrapers: Python 3.12 async (httpx, selectolax), conteneurises sur Fly.io.
- Recherche full text: Postgres tsvector natif.
- Email: Brevo (300/jour gratuit), MJML pour les digests.
- LLM extraction (X, LinkedIn): Groq Llama 3.3 70B.
- Analytics: PostHog Cloud free.
- Monitoring: Sentry + BetterStack.
- Paiements (S2+): Stripe.

Tout reste sur les paliers gratuits jusqu'a environ 5000 utilisateurs.

## Structure

```
phdradar/
  apps/
    web/                      Next.js 15 App Router
  packages/
    scrapers/                 Workers Python (un sous-dossier par source)
      euraxess/
  supabase/
    migrations/               Migrations SQL versionnees
  infra/
    fly/                      Configurations Fly.io par service
  docs/                       Specs produit, architecture, planning
```

## Demarrage rapide

```bash
pnpm install
pnpm dev                      # lance turbo run dev (web)
```

Pour le scraper:

```bash
cd packages/scrapers/euraxess
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env          # remplir SUPABASE_URL et SUPABASE_SERVICE_KEY
python -m euraxess --limit 50
```

## Conventions

- Commits: Conventional Commits (feat, fix, chore, refactor, docs, test, ci, build).
- Code TypeScript: strict, pas de `any`, pas de `console.log` oublie.
- Code Python: async par defaut, type hints partout, ruff + mypy.
- Pas de em-dash ni en-dash dans le code, les docs ou les messages.

## Licence

Proprietaire (a definir).
