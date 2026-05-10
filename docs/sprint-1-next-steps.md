# Sprint 1 - Etapes manuelles a executer

Ces etapes ne peuvent pas etre automatisees par l'IDE car elles requierent un compte tiers
ou une saisie de credentials. Le code dans le repo attend ces ressources.

## 1. Supabase (compte + projet dev)

1. Creer un compte sur https://supabase.com (gratuit).
2. Cree un nouveau projet: region `Frankfurt (eu-central-1)`, nom `phdradar-dev`.
3. Une fois cree, copier dans Project Settings > API:
   - `Project URL` -> `NEXT_PUBLIC_SUPABASE_URL` et `SUPABASE_URL`.
   - `anon` public key -> `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
   - `service_role` secret key -> `SUPABASE_SERVICE_KEY` (jamais cote client).
4. Installer la CLI Supabase localement:
   ```bash
   brew install supabase/tap/supabase
   ```
5. Lier le repo au projet et pousser le schema:
   ```bash
   cd ~/Code/phdradar
   supabase login
   supabase link --project-ref <project-ref>
   supabase db push
   ```
6. (Optionnel) injecter le seed dev pour avoir des donnees a afficher:
   ```bash
   supabase db reset --linked        # destructif: efface la DB distante !
   # OU pour ne pas reset, executer manuellement supabase/seed.sql via l editeur SQL Supabase
   ```

## 2. Frontend `apps/web`

1. Creer `.env.local` a partir du template:
   ```bash
   cp apps/web/.env.example apps/web/.env.local
   ```
2. Remplir `NEXT_PUBLIC_SUPABASE_URL` et `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
3. Lancer en local:
   ```bash
   pnpm --filter web dev
   ```
4. Verifier:
   - http://localhost:3000 -> hero + waitlist (l'envoi inserer dans `public.waitlist`).
   - http://localhost:3000/search -> grille des positions (vide tant que le scraper n'a pas tourne).

## 3. Scraper Euraxess

1. Setup Python:
   ```bash
   cd packages/scrapers/euraxess
   python3 -m venv .venv && source .venv/bin/activate
   pip install -e ".[dev]"
   cp .env.example .env
   ```
2. Remplir `.env` (au minimum `SUPABASE_URL` et `SUPABASE_SERVICE_KEY`).
3. Test dry-run (n'ecrit pas dans Supabase):
   ```bash
   python -m euraxess --limit 20 --dry-run --log-level INFO
   ```
4. Premier run reel:
   ```bash
   python -m euraxess --limit 50
   ```
5. Verifier dans Supabase Studio (Table Editor > positions) que des lignes apparaissent.

## 4. Deploiement Cloudflare Pages (frontend)

Le projet a besoin d'un remote GitHub avant que Cloudflare Pages puisse s'y connecter.

1. Creer un repo prive sur GitHub: `phdradar` (par exemple `tcitherl/phdradar`).
2. Push initial:
   ```bash
   cd ~/Code/phdradar
   gh repo create tcitherl/phdradar --private --source=. --remote=origin --push
   ```
3. Sur le dashboard Cloudflare Pages > Create project > Connect to Git > selectionner `phdradar`.
4. Configuration build:
   - Framework: `Next.js`.
   - Root directory: `apps/web`.
   - Build command: `pnpm install && pnpm dlx @cloudflare/next-on-pages`.
   - Build output: `.vercel/output/static`.
   - Compatibility flags: `nodejs_compat` (Production + Preview).
   - Variables: `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
5. Optionnel: ajouter le package `@cloudflare/next-on-pages` en dev dependency:
   ```bash
   pnpm --filter web add -D @cloudflare/next-on-pages
   ```

## 5. Deploiement Fly.io (scraper)

```bash
brew install flyctl
flyctl auth signup        # ou flyctl auth login si compte existant
cd packages/scrapers/euraxess
flyctl launch --no-deploy --copy-config --name phdradar-scraper-euraxess --org personal --region fra
flyctl secrets set \
    SUPABASE_URL=... \
    SUPABASE_SERVICE_KEY=... \
    EUR_TO_CHF=0.95 \
    GBP_TO_CHF=1.10 \
    USD_TO_CHF=0.88
flyctl deploy
# Cron toutes les 6h via Fly Machines (facturation seulement pendant le run).
flyctl machine run . --schedule "0 */6 * * *" --restart no \
    --region fra --vm-memory 256 --vm-cpus 1
```

## 6. Verification Sprint 1 complete

- [ ] `python -m euraxess --limit 50` ecrit >= 10 lignes dans `public.positions`.
- [ ] `pnpm --filter web dev` rend la page `/search` avec >= 1 carte.
- [ ] Filtre `?countries=Switzerland` reduit la liste.
- [ ] Filtre `?min_stipend_chf=2000` filtre les positions sous le seuil.
- [ ] Pagination next/prev fonctionne.
- [ ] Inscription waitlist depuis `/` cree une ligne dans `public.waitlist`.
- [ ] Cloudflare Pages prod build vert sur le commit principal.
- [ ] `flyctl status -a phdradar-scraper-euraxess` montre la machine en idle (cron arme).
