# ZeroTier self-hosted controller ops

## Members + ZT IPs (authoritative)
Run on the controller as root:
```bash
T=$(cat /var/lib/zerotier-one/authtoken.secret); H="X-ZT1-Auth: $T"; B=http://localhost:9993
curl -s -H "$H" $B/controller/network                 # list of network IDs
curl -s -H "$H" $B/controller/network/<nwid>/member    # map of member IDs
curl -s -H "$H" $B/controller/network/<nwid>/member/<id>  # .authorized, .ipAssignments
zerotier-cli peers | grep LEAF                         # who is online right now (DIRECT/RELAY + public IP)
```
Report two lists: **online** (the member appears in peers, joined with its ZT IP and public IP) and **registered but offline or without an IP**. Flag members on RELAY. Authorized members with an empty `ipAssignments` are usually just offline: the controller assigns an IP when the member connects, so this is not a config fault.

## Planet vs moon check
- `zerotier-cli peers | grep -E 'PLANET|MOON'`. Root IDs `778cde7190` and `cafe*` are the official public planet.
- `planet` file: about 570 bytes with an mtime equal to the identity creation date means the default planet was never replaced.
- `zerotier-cli -j listmoons`: compare `stableEndpoints` with the current public IP. A moon that appears in no `MOON` peer row is unused.
- `ss -lunp | grep 9993` bound only to a private IP means the host is behind NAT. A private planet or moon needs 9993/UDP forwarded on the router.

## Consistency audit checklist
1. Public IP: current value vs moon stableEndpoints vs the web `moon.json` copy vs `local.conf`. `primaryIP`/`externalIP` are not real local.conf settings; a local.conf holding only those can be deleted (the daemon starts fine without it).
2. Web `moon.json`: must NOT contain `signingKey_SECRET`. Anyone who fetches it can sign moon updates. Its `signingKey` must also match the installed moon's `updatesMustBeSignedBy`.
3. Updater cron (`crontab -l`, its log): cron's PATH lacks `/usr/sbin`, so `zerotier-idtool` is not found. Set `PATH=` inside the script. A failing run leaves `moon.json`/`moon.tmp` as 0 bytes with a fresh mtime.
4. `moons.d/`: only `000000<id>.moon` belongs there. Any `*.json` file holding text output is junk left by a bad redirect.
5. Network routes: each LAN route must match the real LAN CIDR (`ip -br a` on eth0), and its `via` gateway must be the controller's ZT IP **inside that same network**. A gateway from another network is unreachable. Change routes with `POST /controller/network/<nwid> {"routes":[...]}`; no restart needed.
6. NAT: `ip_forward=1` alone is not enough. Check MASQUERADE in both `iptables -t nat -S` and `nft list ruleset`. To make it persistent, use a oneshot systemd unit that runs `iptables -C ... || iptables -A ...` (idempotent) for each ZT subnet to the LAN CIDR.
7. Helpers: check `zt-autoapprove.timer`, `ztncui.service` (:3000), and the leftover `deploy_controller*.sh` versions in `/root`.

## Fixing: order and gates
1. Back up first: `tar czf /root/zt-backup-<date>/zerotier-one.tgz -C /var/lib zerotier-one`, plus the updater script, the crontab and the web moon.json. Delete or move files only after this.
2. Ask before restarting `zerotier-one`, because every node drops briefly.
3. **Safe restart.** ztncui, autoapprove and `zerotier-cli` keep opening connections to :9993. Their TIME-WAIT sockets make the new daemon fail with `cannot bind to local control interface port 9993`, and `Restart=always` then hits systemd's start limit, so the service stays dead. Use:
   ```bash
   systemctl stop zt-autoapprove.timer ztncui zerotier-one
   for i in $(seq 120); do [ -z "$(ss -tan | grep ':9993 ')" ] && break; sleep 1; done
   systemctl reset-failed zerotier-one; systemctl start zerotier-one
   for i in $(seq 30); do zerotier-cli info >/dev/null 2>&1 && break; sleep 1; done
   systemctl start ztncui zt-autoapprove.timer
   ```
   Do not blame a config file for this bind error until you have repeated the safe restart with the original file. The bind failure is timing, not content.
4. Verify after every change with `zerotier-cli info` (expect ONLINE), `listmoons`, and `peers` (expect PLANET rows, and LEAF rows reconnecting within about 30s).

## Moon auto-updater design (dynamic public IP)
- Get the IP from at least 3 sources (OpenDNS via dig, icanhazip, ipify, ifconfig.me). Accept a value only when 2 sources agree, and reject private/CGNAT addresses, so a single bad responder cannot move the moon.
- Use the endpoint inside the **installed** moon (`zerotier-cli -j listmoons`) as the comparison source, plus the web copy. Comparing only the web file hides drift.
- Run `initmoon` exactly ONCE and keep the result in a private master json (mode 600) that holds `signingKey_SECRET`. A fresh key on every run makes clients that already orbit reject each update.
- For every change: jq the new endpoint into the master, run `genmoon` in a temp dir, `install` the `.moon` into `moons.d` owned by `zerotier-one`, publish `jq 'del(.signingKey_SECRET)'` to the web, do the safe restart, then verify.
- When nothing changed, exit silently so the log doesn't grow every cron tick. Use `flock` against overlapping runs.
- Write the endpoint as `ip/9993`, the format `zerotier-cli peers` prints. Client scripts that grep peers for the endpoint never match `ip:9993` and end up re-orbiting on every run.
