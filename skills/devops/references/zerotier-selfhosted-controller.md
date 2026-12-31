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
Report two lists: **online** (the member appears in peers, joined with its ZT IP and public IP) and **registered but offline or without an IP**. Flag members on RELAY. Authorized members with an empty `ipAssignments` are a finding in their own right.

## Planet vs moon check
- `zerotier-cli peers | grep -E 'PLANET|MOON'`. Root IDs `778cde7190` and `cafe*` are the official public planet.
- `planet` file: about 570 bytes with an mtime equal to the identity creation date means the default planet was never replaced.
- `zerotier-cli listmoons`: compare `stableEndpoints` with the current public IP (`curl -4 ifconfig.me`). A moon that appears in no `MOON` peer row is unused.
- `ss -lunp | grep 9993` bound only to a private IP means the host is behind NAT. A private planet or moon needs 9993/UDP forwarded on the router.

## Consistency audit checklist
1. Public IP: current value vs moon stableEndpoints vs `/var/www/html/moon.json` vs `local.conf` (`primaryIP` should be a local interface IP, not the public one).
2. Updater cron (`crontab -l`, `/var/log/zt-controller-updater.log`): cron's minimal PATH can miss `zerotier-idtool`, which is often only a symlink in `/var/lib/zerotier-one/`. Call it by absolute path. A failing run leaves `moon.json`/`moon.tmp` as 0 bytes with a fresh mtime.
3. `moons.d/`: only `000000<id>.moon` belongs there. Any `*.json` file holding text output is junk left by a bad redirect.
4. Network routes: each LAN route must match the real LAN CIDR (`ip -br a` on eth0), and its `via` gateway must be the controller's ZT IP **inside that same network**. A gateway from another network is unreachable.
5. NAT: `ip_forward=1` alone is not enough. Check MASQUERADE in both `iptables -t nat -S` and `nft list ruleset`.
6. Helpers: check `zt-autoapprove.timer`, `ztncui.service` (:3000), and the leftover `deploy_controller*.sh` versions in `/root`.

The moon updater restarts `zerotier-one`, which drops every node briefly. Ask before running it or applying fixes.
