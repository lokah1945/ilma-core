---
name: geofeed-ops
description: Use when editing geofeeds. Edit, verify, track fetches.
---
# Geofeed operations (RFC 8805)

## Edit entries
1. Locate live file: grep vhost docRoot; check which CSV providers actually GET in access log.
2. Before edit: `cp -p file file.bak-YYYYMMDD`; grep all CSVs for the IP (avoid duplicates).
3. Line format: `prefix/len,CC,ISO3166-2,City,postal` (5 fields, no trailing comma). Single IP = /32.
4. City = district/kota geo DBs know (e.g. Kuta Utara), not village nor province (province is the region field). Empty city allowed; province-only = `,ID-BA,,`.
5. Postal optional; Indonesian postcode sources conflict — use owner's, mention conflict.
6. Edit with anchored sed; verify `awk -F, 'NF<5'` and `cut -d, -f1 | sort | uniq -d` (report dupes, don't auto-fix).
7. Verify publicly with cache-buster `?t=$(date +%s)`; Cloudflare caches .csv ~4h so plain URL lags — tell user to purge.

## Check MaxMind result
No license key needed: GeoLite2-City.mmdb mirror (github.com/P3TERX/GeoLite.mmdb/raw/download/GeoLite2-City.mmdb), venv + `pip install maxminddb`, `get_with_prefix_len(ip)`. Country-only + lat -6.175/106.8286 radius 1000 = Indonesia default. Report DB build date vs feed edit date.

## Fetch-tracking dashboard (pattern)
- `data/collect.php`: parse OLS access logs for `\.csv` GETs -> `data/fetches.json` (dedupe ts|ip|path|ua, atomic tmp+rename, flock, rDNS cache per IP).
- `dashboard.php` requires collector on load + meta refresh 30s; root `.htaccess` `RewriteRule ^dashboard/?$ dashboard.php`; `data/.htaccess` `RewriteRule .* - [F]` (verify 403 publicly).
- OLS PHP runs as `nobody`: chown data dir to nobody; cron `runuser -u nobody -- lsphp84/bin/php collect.php`.
- New .htaccess needs `lswsctrl restart` (affects all vhosts).
- Name a provider only if UA declares it; else 'unidentified' + network from rDNS (googleusercontent = Google Cloud customer, not Google).

## Pitfalls
- Remove test lines from a live log by rewriting the same inode (`grep -v > tmp; cat tmp > log`), never `sed -i` — OLS keeps writing to the old inode.
- Use a distinctive UA for test fetches so they can be purged from JSON and log.
- Origin logs miss Cloudflare cache hits; full tracking needs `Cache-Control: no-store` on the feed (ask before touching vhost config).
