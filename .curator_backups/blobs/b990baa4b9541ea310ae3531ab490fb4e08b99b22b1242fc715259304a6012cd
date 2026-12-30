---
name: yapsi-cms
description: Use when touching YAPSI site CMS. Edit, release, post.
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
