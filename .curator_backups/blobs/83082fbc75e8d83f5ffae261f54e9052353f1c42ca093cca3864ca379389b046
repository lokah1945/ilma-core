---
name: zerotier-controller-ops
description: Use when managing a self-hosted ZeroTier controller.
---

# Self-hosted ZeroTier controller & moon ops

Controller host + SSH key: see MEMORY. Push multi-line scripts with `ssh host bash -s < local.sh`.

## 1. List members + IPs
- Token `/var/lib/zerotier-one/authtoken.secret`, header `X-ZT1-Auth`, base `http://localhost:9993`.
- `/controller/network` -> `/controller/network/<nwid>/member` -> `/member/<id>` (`authorized`, `ipAssignments`).
- Online = `zerotier-cli peers` LEAF rows (DIRECT/RELAY + physical path). Report connected vs registered.
- Authorized members with no IP are normal if never online; don't "fix".

## 2. Planet vs moon
- `zerotier-cli peers | grep -E 'PLANET|MOON'`; `cafe*`/`778cde7190` = official public roots; untouched `planet` file = public planet.
- `zerotier-cli -j listmoons`: endpoint, timestamp, updatesMustBeSignedBy.
- stableEndpoints take IP/port only (no hostnames): dynamic IP needs regenerate-on-change.

## 3. Moon auto-updater (cron)
- `export PATH=...:/usr/sbin:...` in the script: zerotier-idtool is in /usr/sbin, absent from cron PATH.
- Keep ONE master json from a single `initmoon` (has signingKey_SECRET, chmod 600); per run only jq-edit `.roots[0].stableEndpoints`. New initmoon = new signing key, orbiting nodes reject it.
- genmoon stamps current time, so nodes accept the newer world via HELLO with the controller (reachable through planet even if old moon IP is dead).
- Publish `jq 'del(.signingKey_SECRET)'` only.
- Compare against INSTALLED moon (listmoons), require 2 IP sources agree, reject private/CGNAT, flock, silent when unchanged.

## 3b. Distributing the moon to nodes
- `zerotier-cli orbit <id> <ep>` returns `200 orbit OK` but the world was never fetched (listmoons empty for minutes). Installing the binary `000000<id>.moon` into node `moons.d` + safe restart -> `MOON DIRECT` at once. Distribute the file, not just the endpoint.
- Controller publishes `moon.json` (no secret) AND the `.moon` next to it; self-heal with `cmp` vs installed.
- Node fetch: controller ZT IP first (`http://<ctrl-zt-ip>/moon.json`), public domain as fallback: a site resolver returned NXDOMAIN for the whole domain, so first-nameserver NXDOMAIN silently killed the download.
- Node updater: skip if `cmp` equal and endpoint in listmoons; else install, restart, verify, roll back on failure. Never log success without checking listmoons.
- Legacy v7 nodes run an old updater with no self-update; they need a one-time manual update.

## 4. Restart safely
- `cannot bind to local control interface port 9993` = TIME-WAIT sockets from local API clients (ztncui, autoapprove, cli); quick retries trip systemd start limit and controller stays DOWN.
- Stop clients + zerotier-one -> wait until `ss -tan | grep ':9993 '` empty -> reset-failed -> start -> poll `zerotier-cli info` -> start clients.
- local.conf is not the cause/needed (primaryIP/externalIP keys are ignored).
- tar-backup `/var/lib/zerotier-one` first; verify ONLINE after every restart.

## 5. Testing inbound forward
- UDP: temporary LOG in `raw PREROUTING`, NO source filter, matched by unique length (`-m length --length <payload+28>`); send that size from outside with `nc -u`; read `journalctl -k`; delete rules, confirm 0 left.
- Never exclude private sources: upstream dst-nat + broad masquerade rewrites source to the router IP.
- check-host UDP "timeout" is normal (ZT ignores junk); "Connection refused" = not forwarded.
- Traceroute first to see NAT layers. Only report "not forwarded" after a source-agnostic, payload-unique probe sees nothing.

## 6. Client nodes (moon consumers)
- Reach nodes via controller as ProxyJump (`ProxyJump ztc`, node ZT IPs from §1); keys from the GitHub `<user>.keys` list; match local key fingerprints with `ssh-keygen -yf k | ssh-keygen -lf -` instead of trial-and-error (many failed auths trip fail2ban).
- Verify a node truly orbits: `zerotier-cli -j listmoons` non-empty and controller row shows MOON. Never trust updater logs: old scripts log "successful" without checking orbit.
- Node updater fetching moon.json by domain can fail silently when the node's LAN resolver returns NXDOMAIN (first nameserver's NXDOMAIN is final); test `dig @<each nameserver>`. Fetching via the controller's ZT IP (`http://<ctrl-zt-ip>/moon.json`) avoids DNS.
- `orbit` returning `200 orbit OK` does not mean the world was fetched; recheck listmoons after a few minutes.

## 7. Consistency checklist
- LAN route must match real subnet; each network's `via` must be controller's IP inside that network.
- LAN via ZT needs MASQUERADE zt->LAN; persist with oneshot systemd unit using `iptables -C || -A`.
- Remove non-moon junk in `moons.d/`; move stale deploy scripts to backup.
