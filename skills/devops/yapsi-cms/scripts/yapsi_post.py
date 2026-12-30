#!/usr/bin/env python3
"""YAPSI CMS: Unsplash image -> media upload -> article draft -> QA -> (submit) -> (publish).

  yapsi_post.py search "muslim prayer sunset"            # list Unsplash candidates
  yapsi_post.py post article.json --photo <unsplash_id>  # upload cover + create draft + QA
  yapsi_post.py qa <article_id>
  yapsi_post.py submit <article_id>                      # needs qc_checklist.islamic_validated=true for religious cats
  yapsi_post.py publish <article_id>                     # publisher; only after a human approved

article.json = ArticleInput fields (title, slug, content_markdown, category slug, seo_title<=60,
meta_description<=160, focus_keyword, references[], qc_checklist, client_reference_id...).
"""
import json, sys, uuid, urllib.request, urllib.parse, urllib.error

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
    r = unsplash("/search/photos?" + urllib.parse.urlencode({"query": q, "per_page": 10, "orientation": "landscape"}))
    for p in r["results"]:
        print(p["id"], f'{p["width"]}x{p["height"]}', p["user"]["name"], "|", p.get("alt_description"), "|", p["links"]["html"])


def upload_photo(tok, pid, slug, alt=None):
    p = unsplash("/photos/" + pid)
    unsplash(urllib.parse.urlparse(p["links"]["download_location"]).path + "?" + urllib.parse.urlparse(p["links"]["download_location"]).query)  # Unsplash API rule: count the download
    img = urllib.request.urlopen(urllib.request.Request(p["urls"]["raw"] + "&w=1600&h=900&fit=crop&fm=jpg&q=82", headers={"User-Agent": UA})).read()
    fields = {"alt": alt or (p.get("alt_description") or "").capitalize(),
              "caption": f'Foto: {p["user"]["name"]} / Unsplash',
              "media_source_type": "lisensi",
              "media_source_note": f'Unsplash License — {p["links"]["html"]} ({p["user"]["name"]})',
              "slug": slug}
    b = uuid.uuid4().hex
    body = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items())
    body += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{slug}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + img + f"\r\n--{b}--\r\n".encode()
    return api("POST", "/media", tok, raw=body, headers={"Content-Type": "multipart/form-data; boundary=" + b})


def main(a):
    cmd = a[0] if a else ""
    if cmd == "search":
        return search(" ".join(a[1:]))
    if cmd == "post":
        art = json.load(open(a[1]))
        assert art.get("title") and art.get("category") and art.get("client_reference_id"), "title, category, client_reference_id wajib"
        tok = token("local-editor")
        if "--photo" in a:
            m = upload_photo(tok, a[a.index("--photo") + 1], art.get("slug", "cover"), art.pop("cover_alt", None))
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
