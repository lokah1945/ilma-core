# Unsplash API guidelines vs YAPSI (demo 50 req/h → production 1000 req/h)

Source: help.unsplash.com/en/articles/2511245-unsplash-api-guidelines (+ sub-pages hotlinking, attribution, triggering-a-download). Applications not clearly meeting ALL guidelines are rejected.

## Owner rules (binding)
- Photo files stay on the local server (`/uploads`); the backend decides what to render.
- OG image (and RSS enclosure) MUST stay the local file — never hotlink them.
- Ignore the "non-automated" guideline. Attribution on news cards is fine.

## Design (implemented in yapsi-landing)
- `lib/unsplash.ts`: `Media.unsplash {id, raw, name, username}` validated at the API boundary (`raw` must be `https://images.unsplash.com/…`); `display(url)` → `image_display` (hotlink `raw&w=1600&h=900&fit=crop&auto=format`) + `image_credit` (profile + unsplash links with `utm_source=yapsi_darussalam&utm_medium=referral`).
- `toPublic`/`summary` add `image_display`/`image_credit`; `a.image` stays `/uploads/...` because workflow, `featuredMedia` and OG match media by that URL — never rewrite `a.image`.
- Renderers: `views/artikel.tsx` (figure + figcaption "Ilustrasi · Foto: X di Unsplash"), `news-card.tsx` (small credit; NewsCard is also used by a client component, so it must get data via props, not `library()`).
- Upload: `POST /media` accepts `unsplash` (JSON string in multipart); `PATCH /media/{id}` accepts it too under the existing `checkEditable` rules; re-upload of identical bytes fills it only if empty.

## Checklist
| Guideline | State |
|---|---|
| Hotlink images.unsplash.com for display | via `image_display` (after release) |
| Trigger `links.download_location` | `upload_photo()` |
| Photographer + Unsplash credit with UTM | figcaption + card |
| Keys confidential | server-side only |
| App name not containing 'Unsplash' | owner checks developer dashboard |

## Verify / backfill
- Evidence is the rendered HTML: curl the article, `/` and `/berita/`; grep `images.unsplash.com`, photographer username, `utm_source`; confirm `og:image` and RSS `<enclosure>` still `/uploads/`. HTML contains `<!-- -->` between JSX text nodes — grep for the username, not the literal phrase "Foto: Name".
- After release: `yapsi_post.py backfill-unsplash` (1 API call per media). Media used by PUBLISHED articles → 403 for the agent by design; do not bypass via re-upload fill — owner/admin sets them.
- Any change here = site code + release; test on staging with a prod data copy, get owner go-ahead before deploy.
