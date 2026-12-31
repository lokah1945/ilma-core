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
- Distribute the binary `000000<id>.moon`, not just the endpoint: `orbit` can answer `200 orbit OK` yet never fetch the world, while a file placed in node `moons.d` + safe restart shows `MOON DIRECT` at once.
- Controller publishes `moon.json` (no secret) AND the `.moon` next to it; self-heal with `cmp` vs installed.
- Node fetch order: controller ZT IP first (`http://<ctrl-zt-ip>/moon.json`), public domain as fallback — a LAN resolver's NXDOMAIN is final (next nameserver never tried), so domain-only fetch dies silently.
- Node updater: skip if `cmp` equal AND endpoint in listmoons; else install, restart (§4), verify via listmoons, roll back on failure. Log OK/FAILED only from the listmoons check.
- Shipping a fix in the repo does not reach nodes without a self-update cron; check each node (§6) and deploy manually where missing.
- Node SSH: ProxyJump via controller, root + keys from github.com/smahud.keys; some nodes use port 2222. Run the updater detached (`setsid nohup ... &`) since it restarts ZT, which carries the SSH session; verify after ~2 min.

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
- Reach nodes via controller as ProxyJump (`ProxyJump ztc`, node ZT IPs from §1). Build the online list from controller `peers` LEAF ids mapped to member IPs.
- Probe SSH ports first (22, 2222, ...) through the jump host; nodes differ.
- Keys: match local fingerprints against GitHub `<user>.keys` (`ssh-keygen -yf k | ssh-keygen -lf -`); list all candidate IdentityFiles in one ssh config so each user costs ONE connection — repeated failed connects trip rate limits and close the node for minutes.
- Per node, report: updater new/old, self-update cron present, controller row MOON vs LEAF. Never trust updater logs; old scripts log "successful" without checking.
- Debug DNS with `dig @<each nameserver>` from the node.
- Before restarting ZT on many production nodes, back up the old updater and ask the user (each restart drops the node ~1 min).

Repo-side changes (smahud/speedtest installer): see `references/speedtest-repo.md`.

## 7. Consistency checklist
- LAN route must match real subnet; each network's `via` must be controller's IP inside that network.
- LAN via ZT needs MASQUERADE zt->LAN; persist with oneshot systemd unit using `iptables -C || -A`.
- Remove non-moon junk in `moons.d/`; move stale deploy scripts to backup.
