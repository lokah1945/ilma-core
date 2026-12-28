# Geofeed (RFC 8805) maintenance on the YAPSI SiakadServer

## Locate
- Host 172.16.103.253 (hostname YAPSIDarussalam), OpenLiteSpeed vhost `geofeed.yapsidarussalam.or.id`, docRoot `/var/www/geofeed/`.
- Find it quickly: `find / -xdev -iname '*geofeed*' -not -path '/proc/*'` then read docRoot from `/usr/local/lsws/conf/vhosts/<vhost>/*.conf`.
- Current data file = newest CSV by mtime (`find . -type f -printf '%TY-%Tm-%Td %p\n' | sort -r`); it is `update.csv`. `maxmind.csv`, `ipinfo-old.csv`, `*.save` are stale copies.

## Add / edit entries
1. Back up first: `cp -p update.csv update.csv.bak-YYYYMMDD` (keeps www-data owner).
2. Grep all CSVs for the IPs first to avoid duplicates.
3. Line format: `IP/32,ID,ID-<ISO3166-2>,City,Postal` — 5 fields, no trailing comma (older lines have a stray trailing comma; leave them unless asked).
4. Map the postcode to the specific kecamatan the user wants; user may refine city (e.g. 80361 → `Kuta Utara`, Bali = `ID-BA`). State the guess when the user gave only a province.
5. Append with `printf '%s\n' ... >> update.csv`; edit with an anchored `sed -i` on the exact prefix.
6. Verify: `awk -F, 'NF<5' update.csv | wc -l` → 0; `cut -d, -f1 update.csv | sort | uniq -d` reports pre-existing duplicates — mention them, don't silently fix.

## Verify publicly — Cloudflare caches it
- The site is behind Cloudflare with `max-age=14400`; a plain `curl` can return the OLD content for up to 4h after an edit.
- Verify origin with a cache-buster: `curl -s "https://geofeed.yapsidarussalam.or.id/update.csv?t=$(date +%s)"`. Tell the user to purge `/update.csv` in Cloudflare if it must be live now.
