# Maintaining already-published (legacy) articles

Hard constraint: service accounts get 403 on PATCH of any PUBLISHED article (`workflow.ts` updateArticle: only human `article:admin`). Editing keeps the article PUBLISHED (no unpublish) but needs `change_summary` ≥5 chars. Never bypass by writing VPS storage. Agent prepares everything; owner pastes in panel (buka artikel → Koreksi).

## Audit first (batch, one pass)
- `yapsi_post.py seo-audit` → SEO gaps per article.
- Covers: `GET /articles/{id}` → `featured_media_url`. Red flags: `.svg` (migrated text-card templates `/images/berita/*.svg`, reused across unrelated articles), same media id on several articles, alt that contradicts the article. Look up origin in VPS `storage/media.json` (`source`, `alt`): `/images/gallery/galeri-*.webp` = YAPSI's own photos → keep for real events, only replace when clearly mismatched.
- Flag articles that read like template seed content (unnamed "mubaligh terkemuka", round numbers, no date/place detail): recommend owner verify or withdraw, not just re-dress.

## SEO backfill
Build values per article from its own content (never invent figures), validate with `seo_problems()` imported from the script (ignore the first-100-words check — body is not ours to edit), assert every internal link slug exists, then hand over one markdown: kategori slug, judul SEO, meta, focus/secondary keywords, intent, 'Baca juga' line to append, change_summary "Melengkapi metadata SEO". Assigning a religious category to an old article may trigger dalil validation — mention it.

## Cover replacement
1. Search all articles' queries in one batch (Unsplash demo key = 50 req/h; search = 1 call, upload = 2 calls). Prefer Indonesian photographer/location/description; vision may fail → pick from metadata and tell owner to preview.
2. Upload picks to media library only: `upload_photo(tok, pid, "cover-<slug>", alt)` (editor role may upload; no article change). Name files `cover-<slug>.jpg` so the owner finds them.
3. On 403 Rate Limit: use a disposable watcher, not a blind one-shot: a `no_agent` cron script (`every 15m`) that (a) skips titles already in `GET /media` (idempotent), (b) checks `X-Ratelimit-Remaining` and exits silently (empty stdout = no message) while quota is short, (c) uploads the rest, then `hermes -p ilma cron remove <job id>` + deletes its own file and prints one report. Test the waiting path once by hand (silent, exit 0) before relying on it.
4. Owner: Koreksi → Gambar Utama → `cover-<slug>.jpg`, change_summary "Mengganti gambar sampul". Unused uploads can be deleted from the library harmlessly.
