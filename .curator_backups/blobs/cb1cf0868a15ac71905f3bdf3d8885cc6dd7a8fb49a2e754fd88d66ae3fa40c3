---
name: yapsi-cms
description: Use when touching YAPSI CMS. Post, image, publish.
---

# YAPSI Darussalam CMS (www.yapsidarussalam.or.id)

Custom Next.js 16 flat-file CMS (not WordPress). Source: `/root/project/yapsi-landing` (no git remote — commit locally only). Prod: VPS yapsi `/var/www/yapsi-landing` (service `yapsi-main`, app 127.0.0.1:3999, proxy 3990-3997; units panti/kb-ra/mi/mts/masjid/ponpes/tahfiz run own copies). Data: `/var/www/yapsi-landing/storage/`. Articles are managed ONLY on main site (`YAPSI_UNIT` unset ⇒ article scopes); unit panels have none.

## Understand first
1. Public spec: `curl https://www.yapsidarussalam.or.id/api/v1/openapi`. `/api/agent/articles` is retired (410).
2. Workflow: `lib/editorial/workflow.ts` (`allowedActions`); panel: `components/admin/editorial/` (review.tsx, article-form.tsx, form-flow.ts `runFlow` = save→submit→approve→publish chain — reuse it for any new one-click action).
3. Legacy articles without `editorial` count as PUBLISHED (`stateOf`), not stuck drafts.

## Reproduce against prod data locally (never touch prod storage)
- `rsync -a --exclude uploads root@yapsi:/var/www/yapsi-landing/storage/ <scratch>/yapsi-data/`
- After `npm run build`, run `npx next start -p 3999 -H 127.0.0.1` from repo root (standalone server.js may miss sharp's libvips) with `YAPSI_DATA_DIR=<copy> YAPSI_ENV=staging ADMIN_USERNAME=admin ADMIN_PASSWORD=<tmp> JWT_SECRET=<tmp>`.
- Login `POST /api/auth` JSON + `origin` header, keep cookie; call `/api/v1/...` with same origin. Read `allowed_actions` to know which panel buttons render.

## Article submit gate
seo_title, meta_description, focus_keyword, featured_media_id (≥1200×630 with alt), non-empty qc_checklist, category slug from `GET /categories` (labels like "sosial" are NOT slugs); min_words 800. Religious categories need `qc_checklist.islamic_validated=true` + quran/hadis/ulama reference. Service accounts must send `client_reference_id`; media upload needs alt + media_source_type.

## Daily editorial (cron 05:00 WIB, job "YAPSI Daily Editorial")
Follow `references/editorial-pipeline.md` (phases A→G: calendar+news context, ≥3 scored candidates ≥80/100, multi-source research trail in `references[]`, angle, 5-pass edit + anti-slop, scored Unsplash pick ≥80, QC recorded in `qc_checklist`, draft only, report). Fixed dates: `references/calendar.md`. Editorial memory = the CMS: `yapsi_post.py history`. SEO gate is automatic in `post` (`seo-check` to test, `seo-audit` for the site); agent cannot edit PUBLISHED articles (403, human admin only). No article is a valid outcome.

## Article pipeline: Unsplash → post → publish (one unit) — `scripts/yapsi_post.py`
1. Write article (≥800 words; facts from site/owner or verified sources per editorial-pipeline.md) to a JSON of ArticleInput fields + optional `cover_alt`.
2. `yapsi_post.py search "<english query>"` (several queries from the angle; score per editorial-pipeline §E; caption auto "Ilustrasi. Foto: … / Unsplash") → pick a REAL photo (not AI-looking), ≥1200×630, culturally fitting (Islamic/Indonesian). Vision may be down → say so, owner checks preview.
3. `yapsi_post.py post art.json --photo <id>` → uploads 1600×900 crop with alt + photographer credit + `lisensi` note, triggers Unsplash download_location (API rule), creates DRAFT, runs QA.
0. Before writing/posting on request ("buat artikel", "post draft"), run `history` + look in `cache/scratch/editorial/<date>/` — a cron/background run may already have a draft in flight; posting again creates a duplicate.
4. Fix QA warnings with `PATCH /articles/{id}` (seo_title ≤60, meta ≤160). Only DRAFT/REVISION_REQUESTED of service-created articles are patchable by the agent.
- `qc_checklist` values must be boolean or string — numbers (e.g. `sources_count: 5`) are rejected 422; send `"5"`.
- SEO backfill on PUBLISHED/legacy articles: agent gets 403 by design. Build values, validate them with `seo_problems()` from the script, verify every internal link slug exists, and hand the owner a ready-to-paste markdown (kategori, judul SEO, meta, keywords, intent, 'Baca juga' line, change_summary). Don't bypass via VPS storage.
5. Religious category: owner/ustadz validates dalil → sets `islamic_validated`; then `submit`. Human approves in panel. Then `publish` (publisher creds) or owner presses Terbitkan.
- Creds: `/root/.credential/yapsi-landing.json` `{local-editor|local-publisher:{client_id,client_secret}}`, `/root/.credential/unsplash.json` `{access_key,...}` (chmod 600).
- Cloudflare blocks default Python UA (403 code 1010) — script sends browser UA + Origin.
- Fill `references[]` (quran needs translation, hadis needs grade) and give the category slug, not the label. Never set islamic_validated or approve yourself.

## Roles
`editor-agent` = write/submit/media/qa; `publisher-worker` = publish/qa. `article:approve` is human-only — agent drafts, human approves. Keep `auto_publish_24h` off unless owner says otherwise. Secrets are stored hashed; owner regenerates in panel and drops them in a file, never via chat.

## Release (docs/RILIS.md)
1. `npx tsc --noEmit && npx vitest run` → `npm run build && bash scripts/package.sh release`.
2. scp tarball+.sha256, `scripts/release-editorial.py`, `scripts/start-main.sh` to `/var/www/yapsi-landing/cms-upload/rilis/`; `sha256sum -c`; diff start.sh.
3. `/usr/local/bin/yapsi-backup.sh` must print BERHASIL 8/8.
4. `python3 release-editorial.py prepare <tar> --start start-main.sh --build-id <ID>` (omit `--proxy` unless proxy diff understood).
5. Quiet hours: `deploy` (~2s outage), then `status`, `curl -ks https://127.0.0.1:3990/api/health`, ports 3980/3990-3997 = 200, grep new UI string in `standalone/.next/static/chunks`.
6. Rollback: `python3 release-editorial.py rollback`.

SSH: `ssh -i /root/.credential/lokah1945.pem root@172.16.103.253`.
