#!/usr/bin/env python3
"""YAPSI CMS: Unsplash image -> media upload -> article draft -> QA -> (submit) -> (publish).

  yapsi_post.py history                                  # all articles: date, status, category, keyword, angle (anti-repetition)
  yapsi_post.py search "muslim prayer sunset"            # list Unsplash candidates (size check + preview url)
  yapsi_post.py seo-check article.json                   # SEO gate offline (also enforced automatically by `post`)
  yapsi_post.py seo-audit                                # SEO problems of every article in the CMS
  yapsi_post.py post article.json --photo <unsplash_id>  # upload cover + create draft + QA
  yapsi_post.py qa <article_id>
  yapsi_post.py submit <article_id>                      # needs qc_checklist.islamic_validated=true for religious cats
  yapsi_post.py publish <article_id>                     # publisher; only after a human approved

article.json = ArticleInput fields (title, slug, content_markdown, category slug, seo_title<=60,
meta_description<=160, focus_keyword, references[], qc_checklist, client_reference_id...).
"""
import json, re, sys, uuid, urllib.request, urllib.parse, urllib.error

CRED = "/root/.credential/"
BASE = "https://www.yapsidarussalam.or.id"
UA = "Mozilla/5.0 (X11; Linux x86_64) Chrome/130 yapsi-agent"  # Cloudflare 1010 blocks Python's default UA


def http(method, url, body=None, headers=None, raw=None):
    h = {"User-Agent": UA, "Origin": BASE, **(headers or {})}
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    if body is not None:
        h.setdefault("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h, method=method)) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {url} -> {e.code}: {e.read().decode()[:800]}")


def unsplash(path):
    key = json.load(open(CRED + "unsplash.json"))["access_key"]
    return http("GET", "https://api.unsplash.com" + path, headers={"Authorization": "Client-ID " + key})


def token(role):
    c = json.load(open(CRED + "yapsi-landing.json"))[role]
    return http("POST", BASE + "/api/v1/auth/token", {"client_id": c["client_id"], "client_secret": c["client_secret"]})["access_token"]


def api(method, path, tok, body=None, **kw):
    return http(method, BASE + "/api/v1" + path, body, {"Authorization": "Bearer " + tok, **kw.pop("headers", {})}, **kw)


def search(q):
    r = unsplash("/search/photos?" + urllib.parse.urlencode({"query": q, "per_page": 15, "orientation": "landscape"}))
    for p in r["results"]:
        ok = "OK" if p["width"] >= 1200 and p["height"] >= 630 else "SMALL"
        print(p["id"], f'{p["width"]}x{p["height"]}', ok, p["user"]["name"], "|", p.get("alt_description"),
              "|", (p.get("description") or "")[:80], "|", p["urls"]["small"], "|", p["links"]["html"])


def history(tok):
    """Editorial memory = CMS itself: every article keeps category, keywords, references, qc_checklist."""
    page = 1
    while True:
        r = api("GET", f"/articles?per_page=50&page={page}&sort=-created_at", tok)
        for a in r["items"]:
            q = a.get("qc_checklist") or {}
            print((a.get("created_at") or a.get("date") or "")[:10], a.get("status") or (a.get("editorial") or {}).get("state"),
                  a.get("category"), "|", a.get("title"), "| kw:", a.get("focus_keyword"), "| tags:", ",".join(a.get("tags") or []),
                  "| origin:", q.get("origin", ""), "| angle:", q.get("editorial_angle", ""), "| img:", q.get("image_source", ""))
        if page >= r["pagination"]["total_pages"]:
            return
        page += 1


def seo_problems(a):
    """Hard SEO gate run before any draft is created; returns list of problems (empty = OK)."""
    p, kw = [], (a.get("focus_keyword") or "").lower().strip()
    body = (a.get("content_markdown") or a.get("content_html") or "").lower()
    for f in ("seo_title", "meta_description", "focus_keyword", "slug", "category", "excerpt"):
        if not a.get(f):
            p.append(f + " kosong")
    if len(a.get("seo_title") or "") > 60: p.append("seo_title > 60")
    if not 70 <= len(a.get("meta_description") or "") <= 160: p.append("meta_description harus 70-160 karakter")
    if not 2 <= len(a.get("secondary_keywords") or []) <= 5: p.append("secondary_keywords harus 2-5")
    if a.get("search_intent") not in ("informational", "transactional", "navigational"): p.append("search_intent kosong/salah")
    if not a.get("internal_links"): p.append("internal_links kosong (ambil dari `history`, format /berita/<slug>/)")
    if not all(str(l).startswith("/berita/") and str(l) in body for l in a.get("internal_links") or []):
        p.append("internal_links harus /berita/<slug>/ dan benar-benar ditautkan di isi artikel")
    has = lambda text: all(w in text for w in kw.split())  # all keyword words, any order: natural Indonesian, no exact-phrase stuffing
    if kw and not has((a.get("title") or "").lower() + " " + (a.get("seo_title") or "").lower()): p.append("focus_keyword tidak ada di title/seo_title")
    if kw and not has(body[:900]): p.append("focus_keyword tidak muncul di ~100 kata pertama")
    if kw and not has((a.get("meta_description") or "").lower()): p.append("focus_keyword tidak ada di meta_description")
    if len(a.get("slug") or "") > 75: p.append("slug terlalu panjang (>75)")
    return p


def seo_audit(tok):
    r = api("GET", "/articles?per_page=50", tok)
    for x in r["items"]:
        f = api("GET", "/articles/" + x["id"], tok)
        f = f.get("article", f)
        print(f.get("status"), f["id"], f["slug"][:50], "->", "; ".join(seo_problems(f)) or "OK")


def unsplash_meta(p):
    return {"id": p["id"], "raw": p["urls"]["raw"], "name": p["user"]["name"], "username": p["user"]["username"]}


def backfill_unsplash(tok):
    """Add hotlink/credit metadata to older Unsplash media. 1 API call each; download already counted at upload.
    Media used by PUBLISHED articles return 403 for the agent (by design) -> listed for the owner."""
    items = api("GET", "/media?per_page=100", tok)
    for m in items.get("items", items):
        note = (m.get("media_source") or {}).get("note", "")
        pid = re.search(r"unsplash\.com/photos/(?:[\w-]*-)?([\w-]{11})\b", note)
        if not pid or m.get("unsplash"):
            continue
        meta = unsplash_meta(unsplash("/photos/" + pid.group(1)))
        try:
            api("PATCH", "/media/" + m["id"], tok, {"unsplash": meta})
            print("OK     ", m.get("title"), pid.group(1))
        except SystemExit as e:
            print("SKIP   ", m.get("title"), pid.group(1), "->", str(e)[:120])


def upload_photo(tok, pid, slug, alt=None, caption=None):
    p = unsplash("/photos/" + pid)
    unsplash(urllib.parse.urlparse(p["links"]["download_location"]).path + "?" + urllib.parse.urlparse(p["links"]["download_location"]).query)  # Unsplash API rule: count the download
    img = urllib.request.urlopen(urllib.request.Request(p["urls"]["raw"] + "&w=1600&h=900&fit=crop&fm=jpg&q=82", headers={"User-Agent": UA})).read()
    fields = {"alt": alt or (p.get("alt_description") or "").capitalize(),
              "caption": caption or f'Ilustrasi. Foto: {p["user"]["name"]} / Unsplash',  # stock photo must never look like event documentation
              "media_source_type": "lisensi",
              "media_source_note": f'Unsplash License — {p["links"]["html"]} ({p["user"]["name"]})',
              "slug": slug,
              "unsplash": json.dumps(unsplash_meta(p))}  # site hotlinks + credits from this (Unsplash API guidelines)
    b = uuid.uuid4().hex
    body = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items())
    body += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{slug}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + img + f"\r\n--{b}--\r\n".encode()
    return api("POST", "/media", tok, raw=body, headers={"Content-Type": "multipart/form-data; boundary=" + b})


def main(a):
    cmd = a[0] if a else ""
    if cmd == "search":
        return search(" ".join(a[1:]))
    if cmd == "history":
        return history(token("local-editor"))
    if cmd == "backfill-unsplash":
        return backfill_unsplash(token("local-editor"))
    if cmd == "seo-audit":
        return seo_audit(token("local-editor"))
    if cmd == "seo-check":
        pr = seo_problems(json.load(open(a[1])))
        print("\n".join(pr) or "SEO OK")
        sys.exit(1 if pr else 0)
    if cmd == "post":
        art = json.load(open(a[1]))
        assert art.get("title") and art.get("category") and art.get("client_reference_id"), "title, category, client_reference_id wajib"
        if seo_problems(art):
            sys.exit("SEO GATE GAGAL (draft tidak dibuat):\n- " + "\n- ".join(seo_problems(art)))
        art.setdefault("qc_checklist", {})["seo_gate"] = True
        tok = token("local-editor")
        if "--photo" in a:
            m = upload_photo(tok, a[a.index("--photo") + 1], art.get("slug", "cover"), art.pop("cover_alt", None), art.pop("cover_caption", None))
            art["featured_media_id"] = m["id"]
            print("media", m["id"], m["width"], m["height"])
        art.setdefault("publish_mode", "MANUAL_APPROVAL")
        r = api("POST", "/articles", tok, art)
        print("article", r["id"], r["status"], r["allowed_actions"])
        return print(json.dumps(api("POST", f'/articles/{r["id"]}/qa/run', tok, {}), ensure_ascii=False, indent=1))
    if cmd in ("qa", "submit"):
        path = "/qa/run" if cmd == "qa" else "/submit"
        return print(json.dumps(api("POST", f"/articles/{a[1]}{path}", token("local-editor"), {}), ensure_ascii=False, indent=1))
    if cmd == "publish":
        return print(json.dumps(api("POST", f"/articles/{a[1]}/publish", token("local-publisher"), {}), ensure_ascii=False, indent=1))
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
