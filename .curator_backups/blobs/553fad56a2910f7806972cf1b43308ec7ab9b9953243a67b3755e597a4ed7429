# smahud/speedtest installer — changing the ZeroTier parts

Clone to `/root/project/speedtest`. ZT logic: `bagian7_network.sh` (writes `/usr/local/bin/zt-moon-updater.sh`, cron 15 min). Config keys in `speedtest-repo.conf`.

## Adding a config key
Touch every parity point or the audit fails / value is silently ignored:
- `speedtest-repo.conf`
- `auto_update_lib.sh`: reset line, `case` in `au_load_repo_config()`, default, `export`
- `common_functions1.sh`: `: "${KEY:=default}"` + `export`
- consumer (`bagian7_network.sh`)
Check: `python3 tools/audit_cmd_deps.py | grep MASALAH` (expect none).

## Generated node scripts
- Write header values with `printf`, body with a QUOTED heredoc (`<<'EOF'`) — avoids `\$` escaping bugs.
- Keep literal lines tests grep for (e.g. `^export PATH` in bagian7) inside the heredoc body.
- To test generation locally, extract the function with `awk '/^fn\(\) \{/{p=1} /^next_fn\(\) \{/{p=0} p'` — `sed '/^}/'` stops at the first `}` inside the heredoc. Then `sh -n` / shellcheck the output and run it on one real node.

## Release
1. Run `tests/e2e_install_test.sh` on a `git stash` baseline and after the change; diff the sorted FAIL lines (baseline already has failures — only new ones matter).
2. Bump `VERSION`, add CHANGELOG entry (Indonesian, root cause + fix), README key table.
3. `bash tools/regen-checksums.sh` then `bash tools/publish-version.sh` (snapshot `versions/<VER>/`).
4. Commit and push. The repo belongs to `smahud`: push with that account's token from the PAT json (load to env, never print); the default gh account gets 403.
5. raw.githubusercontent may lag a few minutes; verify with `git ls-remote origin main`.

Self-update (`speedtest-selfupdate.sh`) re-runs `install.sh` → `bagian7`, so only nodes with the self-update cron receive the new updater.
