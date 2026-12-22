# MC3-F: applying the approved E11 man-check rows to the package map

Task: lane 2 of run MC-3 (dev/decisions.md entry 24 (g); the human approved the E11 man-check list 2026-12-22). Role: editor, tier L. The approved list is the section B proposal block of dev/logs/MC3-L.md, exactly as written there. Changed: `tools/man-check/packages.txt` (insertion only), the 57 named `.missing` markers under `dev/cache/man-check/`, and this log. No container, no check-man run (that is lane MC3-R).

## 1. packages.txt insertion

- Inserted the section B block, from the line `# E11 tools (cards T120 to T124)...` to the end of the `zypper-log` comment: 129 lines, 25 tool lines. The text was extracted programmatically from the fenced block in dev/logs/MC3-L.md and re-read back after insertion; byte-for-byte equal, no rewording.
- Placed exactly as the proposal says: after the `supportconfig` block and before the `# ipmitool and nvme` block, one blank line separating the new block from the ipmitool comment, matching the file's block style.
- First line of the inserted block: `# E11 tools (cards T120 to T124): list proposed 2026-12-22 in dev/logs/MC3-L.md.`
- Last line of the inserted block: `# rhel/debian: not used in any row.`
- `git diff --stat -- tools/man-check/packages.txt`: `tools/man-check/packages.txt | 130 +++...`, `1 file changed, 130 insertions(+)` (the 129 block lines plus the one blank separator). Diff hunk `@@ -182,6 +182,136 @@`, insertion only.

## 2. Map check

- `python3 -B tools/check-man --help` runs and prints the usage (dry run, `--cards-dir`, `--topic`, `--out`, `--offline`, `--apply`); the tool exposes no separate map-check flag.
- Repeated the proposal's `load_packages` check on the real file by loading `tools/check-man` through `SourceFileLoader`: 68 tools loaded (43 pre-existing + 25 new), and all 25 E11 tools parse with the expected scope mappings, e.g. `systemctl {rhel: systemd, sles: systemd, debian: systemd}`, `zypper-log {sles: zypper-log}`, `resolvectl {rhel: systemd, sles: none, debian: systemd-resolved}`, `aa-status {rhel: none, sles: apparmor-parser, debian: apparmor}`, `ss {rhel: iproute, sles: iproute2, debian: iproute2}`.

## 3. Stale cache markers cleared (per dev/logs/MC3-L.md section C2)

- `dev/cache/man-check/almalinux_10/`: 16/16 cleared (hwclock, getenforce, sestatus, ausearch, auditctl, audit2allow, semodule, aa-status, aa-complain, aa-enforce, fuser, chronyc, dig, openssl, mokutil, ss). None absent.
- `dev/cache/man-check/registry.suse.com_bci_bci-base_15.6/`: 21/21 cleared (systemctl, systemd-analyze, journalctl, timedatectl, findmnt, getenforce, sestatus, ausearch, auditctl, audit2allow, semodule, aa-status, aa-complain, aa-enforce, fuser, chronyc, dig, update-crypto-policies, mokutil, ss, zypper-log). None absent.
- `dev/cache/man-check/debian_13/`: 20/20 cleared (systemctl, systemd-analyze, journalctl, timedatectl, hwclock, getenforce, sestatus, ausearch, auditctl, audit2allow, semodule, aa-status, aa-complain, aa-enforce, fuser, chronyc, dig, update-crypto-policies, mokutil, ss). None absent.
- Only the named `<tool>.missing` files were removed; `.man`, `.help` and `.present` files and the markers of other tools are untouched (`.man` counts after the cleanup: almalinux_10 61, registry.suse.com_bci_bci-base_15.6 53, debian_13 61).

## 4. Validation

- `python3 -B tools/validate.py`: `216 cards, 24 skills: 0 errors, 0 warnings` (exit 0).
- `git status --short` afterwards: ` M tools/man-check/packages.txt` plus the pre-existing untracked logs `dev/logs/G5C-FX.md` and `dev/logs/MC3-L.md`.

STATUS: DONE
cost: in=140000 out=5000 (estimate)
