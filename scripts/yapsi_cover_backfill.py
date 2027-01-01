#!/usr/bin/env python3
"""DISPOSABLE: upload the last 4 YAPSI cover photos when Unsplash quota allows, then delete its own cron job + this file.
Silent (no stdout) while waiting for quota, so the scheduler sends nothing."""
import json, os, subprocess, sys, urllib.error, urllib.request

sys.path.insert(0, "/root/.hermes/profiles/ilma/skills/devops/yapsi-cms/scripts")
import yapsi_post as y

JOB_NAME = "YAPSI cover backfill (disposable)"
TODO = {  # article -> (unsplash id, media slug, alt)
    "Pelestarian Lingkungan: Amanah Khalifah di Bumi": ("kxw6-fJSmtI", "pelestarian-lingkungan", "Perempuan berhijab kuning berdiri di samping tanaman hijau"),
    "Literasi Anak Usia Dini: Fondasi Belajar Seumur Hidup": ("AxvUeiWAxpI", "literasi-anak-usia-dini", "Seorang ayah membaca buku bersama anak perempuannya"),
    "Peran Pesantren dalam Membangun Masyarakat": ("47EwQ_mPUmY", "peran-pesantren", "Sekelompok santri duduk bersama di lantai"),
    "Tabligh Akbar: Membangun Keluarga Sakinah": ("izg-A7qKjo0", "tabligh-akbar-keluarga-sakinah", "Jamaah majelis duduk bersama menghadap layar saat kajian"),
}


def quota_left():
    key = json.load(open(y.CRED + "unsplash.json"))["access_key"]
    req = urllib.request.Request("https://api.unsplash.com/photos/random?count=1", headers={"Authorization": "Client-ID " + key, "User-Agent": y.UA})
    try:
        with urllib.request.urlopen(req) as r:
            return int(r.headers.get("X-Ratelimit-Remaining", 0))
    except urllib.error.HTTPError:
        return 0


def done_titles(tok):
    items = y.api("GET", "/media?per_page=100", tok)
    items = items.get("items", items)
    return {m.get("title", "") for m in items}


def main():
    tok = y.token("local-editor")
    have = done_titles(tok)
    todo = {a: v for a, v in TODO.items() if f"cover-{v[1]}.jpg" not in have}
    if todo and quota_left() < 2 * len(todo) + 1:
        return  # still rate-limited: stay silent, try next tick
    lines = []
    for art, (pid, slug, alt) in todo.items():
        m = y.upload_photo(tok, pid, "cover-" + slug, alt)
        lines.append(f"- {art} → cover-{slug}.jpg ({m.get('width')}×{m.get('height')}) · https://unsplash.com/photos/{pid}")
    if len(done_titles(tok) & {f"cover-{v[1]}.jpg" for v in TODO.values()}) == len(TODO):
        subprocess.run(["hermes", "-p", "ilma", "cron", "remove", JOB_NAME], capture_output=True)
        jobs = json.load(open("/root/.hermes/profiles/ilma/cron/jobs.json"))
        for j in jobs.get("jobs", jobs):
            if j.get("name") == JOB_NAME:
                subprocess.run(["hermes", "-p", "ilma", "cron", "remove", j["id"]], capture_output=True)
        os.remove(__file__)
        print("✅ 4 foto sampul sisa sudah diunggah ke media library YAPSI:\n" + "\n".join(lines or ["(sudah ada sebelumnya)"])
              + "\n\nGanti di panel: buka artikel → Koreksi → Gambar Utama = file cover-… di atas → change_summary 'Mengganti gambar sampul'."
              + "\nScheduler sekali pakai sudah dihapus otomatis.")


if __name__ == "__main__":
    main()
