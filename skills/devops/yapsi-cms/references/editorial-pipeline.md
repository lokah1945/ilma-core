# YAPSI Daily Editorial Pipeline (A→G)

Site audience: donatur, wali santri, masyarakat Muslim Indonesia; lembaga = yayasan pendidikan Islam + panti asuhan + amil zakat (Darussalam). Every article must serve them.
Quality over quantity: **no article is a valid outcome.** Never force a topic.
Quota (owner rule):
- Mode from `date` at start: 05:00–05:59 WIB = SCHEDULED, any other time = MANUAL (owner asked in chat / manual run).
- SCHEDULED: max 1 article per day. Skip only if `history` shows an article created today with `origin: scheduled`.
- MANUAL: no cap — produce as many as the owner asked (each its own topic, no repeats). Articles made earlier today never block a manual run.
- Always set `qc_checklist.origin` = "scheduled" or "manual".
- Besides the quota, skip only when no candidate scores ≥80 or every candidate repeats a recent topic. Follow only rules written here; do not invent extra ones.

## A. Context discovery
1. `date` (WIB). Look at today AND the next 21 days (plan ahead; an article for a day that is 3-10 days out is often better than a same-day one).
2. Calendar: check `calendar.md` (fixed dates). Islamic/movable dates (Ramadan, Idul Fitri/Adha, Maulid, Isra Mi'raj, 1 Muharram, Nisfu Sya'ban, Imlek, Nyepi, Waisak, Paskah, Kenaikan): `web_search "<hari> <tahun> tanggal SKB libur nasional"` and confirm from kemenag.go.id / SKB 3 Menteri. Never trust model memory for these.
3. News: `web_search` with recency words (hari ini, terbaru, <bulan tahun>) across: pendidikan, pesantren/madrasah, anak & panti/perlindungan anak, zakat/wakaf/filantropi (BAZNAS, BWI), kebijakan Kemenag/Kemendikdasmen/Kemensos, bencana (BNPB), kesehatan anak, lingkungan, ekonomi keluarga. Then Asia Tenggara / global only if Indonesian impact.
4. Classify each item: Breaking / Developing / Trending / Public interest / Evergreen / Calendar-based. Viral alone ≠ reason.

## B. Editorial selection
5. Run `yapsi_post.py history` — reject topics/keywords/angles used in the last ~60 days; prefer under-served categories.
6. List ≥3 candidates. For each answer the 8 questions: apa yang terjadi, kenapa penting sekarang, hubungan ke pembaca, siapa terdampak, info yang perlu diketahui, perspektif yang jarang dibahas, nilai tambah, kenapa terbit hari ini.
7. Score (0-100): konteks/momentum 20, nilai informasi 20, kekuatan sumber & fakta 20, kedalaman perspektif 15, relevansi pembaca 15, kebaruan 10. Need ≥80.
8. Hard vetoes regardless of score: facts unverifiable, single weak source, legal allegation about named people, SARA/political partisanship, high-risk medical claims, tragedy exploitation, overlapping a recent article.
9. Pick angle. Bad: "Selamat Hari Ibu". Good: "Peran Ibu dalam Pendidikan Keluarga: Fondasi Karakter yang Sering Tidak Terlihat". Choose format deliberately: news / feature / analysis / explainer / opini / human interest / edukasi / perspektif sejarah. Structure follows format (news = inverted pyramid; feature = scene→context→meaning; explainer = question-led sections; analysis = claim→evidence→implication).

## C. Research (before writing, never from model memory alone)
10. Source tiers: T1 primer (go.id, regulasi/JDIH, BPS, jurnal asli, siaran pers lembaga, pernyataan langsung); T2 (media nasional kredibel: Kompas, Tempo, Antara, detik, CNN Indonesia, Republika; kampus; lembaga riset; UN/UNICEF/WHO); T3 (media sekunder, analisis pakar). Social media = lead only unless it is the official primary account.
11. Use `web_extract` to read the actual page; record publish date and event date; reject stale news presented as new.
12. Each key fact (angka, tanggal, kutipan, nama jabatan) ≥2 independent sources for current news, or 1 T1 source. Conflicts → state both proportionally.
13. Synthesize: fakta utama, konteks historis, sebab, dampak, perbedaan perspektif, apa yang belum diketahui, implikasi bagi keluarga/pembaca. Do not paraphrase one article.
14. Research trail → article `references[]` (type `website`/`regulasi`/`quran`/`hadis`/`ulama`): title, source (penerbit), url, author, note = "terbit YYYY-MM-DD; diakses YYYY-MM-DD; fakta: …; peran: fakta|opini|analisis". Religious: quran needs translation, hadis needs grade. No invented references — if you cannot open it, do not cite it.

## D. Writing (Bahasa Indonesia)
15. Headline: spesifik, jujur, ≤~70 chars, tanpa clickbait/bombastis.
16. Lead by type: faktual / naratif / deskriptif / kontekstual / pertanyaan. Banned openers: "Di era modern saat ini", "Seiring perkembangan zaman", "Sebagaimana kita ketahui bersama", "Tidak dapat dipungkiri", "Pada dasarnya", "Dalam kehidupan sehari-hari".
17. ≥800 words (CMS gate), but length only from substance. Every paragraph has a job; vary sentence/paragraph length; subheadings only where they help navigation; bullets only for genuine lists (steps, data).
18. Link to YAPSI programs only where genuinely relevant, once, not as an ad.
19. Five edit passes, in order, each a real reread: (1) struktur & alur, (2) substansi — cut filler, add missing evidence, (3) fakta — every number/name/date vs trail, (4) bahasa — run humanizer skill patterns; kill: "penting untuk dicatat", "mari kita", "tak hanya … namun juga" chains, "secara keseluruhan", "menjadi kunci", triads on everything, rhetorical Q spam, moral-lesson endings, (5) proofread (ejaan KBBI/PUEBI, nama, tanda baca).
20. Anti-slop test — all must be "ya": bernilai? cukup dalam? tiap paragraf berkontribusi? terdengar seperti penulis manusia profesional? tidak ada bagian tak perlu? beda dari artikel AI generik? pembaca dapat lebih dari sekadar ringkasan sumber? Any "tidak" → rewrite that part. Never claim "bebas AI"; claim quality only.

## E. Visual (existing Unsplash integration: `yapsi_post.py search/post`)
21. Brief first: inti artikel, subjek, aktivitas, suasana, konteks geografis/budaya (Indonesia, Muslim — hijab/peci/pesantren/madrasah where fitting), what the reader should understand from the image.
22. 3-5 English queries from the angle, not the headline word (Hari Ibu → "mother teaching child at home", "muslim mother and child reading"; pendidikan → "indonesian classroom teacher students"; lingkungan → "community tree planting indonesia").
23. Look at ≥8 candidates across queries; open preview (`urls.small`) with vision_analyze when available; never auto-take #1.
24. Score: relevansi isi 35, subjek & aktivitas 25, budaya & geografis 15, kualitas (tajam, komposisi aman di-crop 16:9, ≥1200×630 = "OK" in search output) 15, kesesuaian editorial 10. Need ≥80; else re-search more specific; still <80 → say so and pick the least-bad only if ≥70 and flag it, or leave for owner.
25. Integrity: stock photo = illustration; caption defaults to "Ilustrasi. Foto: <nama> / Unsplash" (keep it). Never imply photo shows the actual event/person; no stereotypes; no AI-looking/AI-generated images for factual stories; for real events prefer official documentation with permission — otherwise illustration with the label.
26. `cover_alt`: factual description of what is visible (no keyword stuffing). `cover_caption` only to override (must still say Ilustrasi + credit). Script already fires Unsplash download_location and stores license note.

## F. Quality control (record results in `qc_checklist`)
Put in qc_checklist (free-form allowed): `editorial_angle`, `article_type`, `target_reader`, `editorial_score` (number + short breakdown), `sources_count`, `primary_sources`, `fact_check` ("verified"/"partial: …"), `anti_slop_passed` true, `five_pass_edit` true, `seo_reviewed` true, `image_source` ("unsplash:<id>"), `visual_score`, `visual_direction`, `limitations`, `publish_recommendation`. Never set `islamic_validated`.
SEO (auto-enforced: `post` runs `seo_problems()` and refuses to create the draft — run `yapsi_post.py seo-check art.json` first and fix until "SEO OK"). Always fill ALL of: `seo_title` ≤60, `meta_description` 70-160 (honest summary containing the keyword words), `focus_keyword` (words present in title, first ~100 words, meta; natural word order allowed), `secondary_keywords` 2-5, `search_intent` (informational for most articles; transactional for donation guides; navigational for reports/announcements), `slug` ≤75, `excerpt`, `category` slug, `internal_links` ≥1 = `/berita/<slug>/` of relevant articles from `history`, each ALSO linked inside the body (e.g. closing "Baca juga: [judul](/berita/<slug>/)"). One H2 may carry the keyword. No stuffing.
Published articles can only be corrected by a human admin (service account → 403 by design, workflow.ts updateArticle). Never work around it; give the owner ready-to-paste values instead. Check the whole site with `yapsi_post.py seo-audit`.
Gate fails (fact unverified, score <80, visual <70, anti-slop no) → do NOT create the draft; report why.

## G. Draft & report
27. `yapsi_post.py post art.json --photo <id>` (publish_mode MANUAL_APPROVAL default — never change). Fix QA warnings via PATCH. Religious category → leave for ustadz validation; non-religious → `submit` is allowed (human still approves). Never approve, never publish, never enable auto_publish_24h.
28. Report (send to owner):
```
DAILY EDITORIAL REPORT
Execution: tanggal | waktu | status (DRAFT_CREATED / NO_ARTICLE / FAILED)
Discovery: momentum hari ini & 3 minggu ke depan | isu aktual | kandidat (skor) | terpilih | alasan
Article: headline | kategori | jenis | angle | target pembaca | ringkasan 2 kalimat
Research: jumlah sumber | sumber primer | status verifikasi | keterbatasan
Visual: direction | unsplash URL | skor relevansi | kredit | alt text
QA: editorial score | fakta | anti-slop | SEO | visual | QA CMS warnings
Publication: draft id + panel URL https://www.yapsidarussalam.or.id/admin | approval: menunggu manusia | publikasi: belum
```
If NO_ARTICLE: list candidates, scores, and the specific veto/reason.

## Pending drafts >24h (run each day at step B)
From `history`, any DRAFT/IN_REVIEW older than 24h: recheck relevance, news developments, facts/links, image; PATCH with change_summary if outdated, or recommend withdrawal. Auto-publish is NOT authorized (auto_publish_24h=false) — silence ≠ approval. Sensitive topics always wait for manual approval.

## Continuous improvement
Monthly (first run of the month): from `history` note category mix, gaps, rejected/revised drafts (audit-logs), any page-view data if owner provides it. Adjust topic mix; never trade integrity for traffic. Save durable lessons into this file.
