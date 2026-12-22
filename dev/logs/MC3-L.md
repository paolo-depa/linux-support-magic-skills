# MC3-L man-check list proposal for the E11 tools

Task: lane 1 of run MC-3 (dev/decisions.md entry 24 (g), human 2026-12-22). Role: survey, tier M. Proposal only: `tools/man-check/packages.txt`, the cards, `tools/` and the docs are untouched; this log is the only file written.

Read first: `dev/worker-brief.md`, `dev/backlog/templates/survey.md`, `dev/man-check.md`, `tools/man-check/packages.txt`. Then `tools/check-man` (to see how the map is used), `dev/logs/man-check-2026-12-14.md` (section "Rows not confirmed"), the 22 Commands tables of the E11 cards, and the T120 to T124 logs.

## E11 card set (22 cards)

Derived from the cards themselves, not from the count in entry 24 (g): T120 4, T121 4, T122 5, T123 4, T124 2 (19 cards, all in the 2026-12-14 report), plus the three cards added 2026-12-22 (`sssd-read-service-state-domain-status-logs-and-cache-files`, `systemd-resolved-read-status-stub-listener-dnsovertls-and-cache`, `case-summary-fields-for-a-vendor-escalation`), which no man-check run has covered. E11 is 22 cards in `dev/backlog/INDEX.md`, which matches.

Row count: 115 Commands rows, of which 2 are `n/a` rows (livepatch card rows 4 and 5). The 96 rows of the 19 older cards came out of the 2026-12-14 report as: 43 `tool-missing`, 29 confirmed (proposed `man`), 14 `not-checkable`, 8 `flag-missing` and 2 `n/a`; the remaining 19 rows (three new cards) have no result yet. So the "32 rows" of entry 24 (g) is a low count today: 43 rows are `tool-missing`.

Disposition codes in the table below:
- `P` a packages.txt row is proposed (section B) because the binary is missing from at least one family image.
- `map` the tool already has a packages.txt row; no change.
- `-` no row proposed: the binary is already in every family image, so a package install changes nothing; the reason per tool is in section B2.

## A. The E11 row list

| card | row | family | tool | result 2026-12-14 | tag | disposition |
| - | - | - | - | - | - | - |
| systemd-boot-targets-and-required-versus-wanted-units | 1 | all | systemctl | tool-missing | unverified | P |
| systemd-boot-targets-and-required-versus-wanted-units | 2 | all | systemctl | tool-missing | unverified | P |
| fstab-nofail-and-device-timeout-against-emergency-mode | 1 | all | findmnt | tool-missing | unverified | P |
| fstab-nofail-and-device-timeout-against-emergency-mode | 2 | all | systemctl | tool-missing | unverified | P |
| failed-unit-triage-is-system-running-and-systemctl-failed | 1 | all | systemctl | tool-missing | unverified | P |
| failed-unit-triage-is-system-running-and-systemctl-failed | 2 | all | systemctl | tool-missing | unverified | P |
| failed-unit-triage-is-system-running-and-systemctl-failed | 3 | all | systemctl | tool-missing | unverified | P |
| failed-unit-triage-is-system-running-and-systemctl-failed | 4 | all | systemctl | tool-missing | unverified | P |
| systemd-analyze-blame-critical-chain-time-and-verify | 1 | all | systemd-analyze | tool-missing | unverified | P |
| systemd-analyze-blame-critical-chain-time-and-verify | 2 | all | systemd-analyze | tool-missing | unverified | P |
| systemd-analyze-blame-critical-chain-time-and-verify | 3 | all | systemd-analyze | tool-missing | unverified | P |
| systemd-analyze-blame-critical-chain-time-and-verify | 4 | all | systemd-analyze | tool-missing | unverified | P |
| selinux-avc-search-and-dontaudit-visibility | 1 | all | getenforce | tool-missing | unverified | P |
| selinux-avc-search-and-dontaudit-visibility | 2 | all | sestatus | tool-missing | unverified | P |
| selinux-avc-search-and-dontaudit-visibility | 3 | all | ausearch | tool-missing | unverified | P |
| selinux-avc-search-and-dontaudit-visibility | 4 | all | audit2allow | tool-missing | unverified | P |
| selinux-avc-search-and-dontaudit-visibility | 5 | all | semodule | tool-missing | unverified | P |
| selinux-avc-search-and-dontaudit-visibility | 6 | all | semodule | tool-missing | unverified | P |
| apparmor-denied-and-allowed-lines-and-complain-mode | 1 | all | aa-status | tool-missing | unverified | P |
| apparmor-denied-and-allowed-lines-and-complain-mode | 2 | all | aa-status | tool-missing | unverified | P |
| apparmor-denied-and-allowed-lines-and-complain-mode | 3 | all | journalctl | tool-missing | unverified | P |
| apparmor-denied-and-allowed-lines-and-complain-mode | 4 | all | aa-complain | tool-missing | unverified | P |
| apparmor-denied-and-allowed-lines-and-complain-mode | 5 | all | aa-enforce | tool-missing | unverified | P |
| kauditd-backlog-full-stall-and-failure-mode | 1 | all | auditctl | tool-missing | unverified | P |
| kauditd-backlog-full-stall-and-failure-mode | 2 | all | auditctl | tool-missing | unverified | P |
| kauditd-backlog-full-stall-and-failure-mode | 3 | all | auditctl | tool-missing | unverified | P |
| slow-user-lookup-nss-order-getent-and-pam-leg | 1 | all | cat | confirmed (proposed man) | unverified | map |
| slow-user-lookup-nss-order-getent-and-pam-leg | 2 | all | getent | not-checkable | unverified | - |
| slow-user-lookup-nss-order-getent-and-pam-leg | 3 | all | getent | confirmed (proposed man) | man | - |
| package-history-sources-rpm-zypp-dnf-and-dpkg | 1 | rhel | rpm | flag-missing | lab | map |
| package-history-sources-rpm-zypp-dnf-and-dpkg | 2 | sles | rpm | flag-missing | lab | map |
| package-history-sources-rpm-zypp-dnf-and-dpkg | 3 | sles | zypper-log | tool-missing | lab | P |
| package-history-sources-rpm-zypp-dnf-and-dpkg | 4 | rhel | dnf | not-checkable | lab | map |
| package-history-sources-rpm-zypp-dnf-and-dpkg | 5 | debian | grep | confirmed (proposed man) | lab | - |
| rpm-database-check-on-a-copy-before-rebuild | 1 | rhel | rpm | confirmed (proposed man) | lab | map |
| rpm-database-check-on-a-copy-before-rebuild | 2 | sles | rpm | confirmed (proposed man) | lab | map |
| rpm-database-check-on-a-copy-before-rebuild | 3 | rhel | cp | confirmed (proposed man) | man | - |
| rpm-database-check-on-a-copy-before-rebuild | 4 | sles | cp | confirmed (proposed man) | man | - |
| rpm-database-check-on-a-copy-before-rebuild | 5 | rhel | rpmdb | confirmed (proposed man) | man | - |
| rpm-database-check-on-a-copy-before-rebuild | 6 | sles | rpmdb | flag-missing | unverified | - |
| rpm-database-check-on-a-copy-before-rebuild | 7 | rhel | rpm | flag-missing | lab | map |
| rpm-database-check-on-a-copy-before-rebuild | 8 | sles | rpm | flag-missing | lab | map |
| rpm-database-check-on-a-copy-before-rebuild | 9 | debian | dpkg | confirmed (proposed man) | man | map |
| rpm-database-check-on-a-copy-before-rebuild | 10 | rhel | rpmdb | confirmed (proposed man) | man | - |
| rpm-database-check-on-a-copy-before-rebuild | 11 | sles | rpmdb | confirmed (proposed man) | man | - |
| solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver | 1 | sles | zypper | not-checkable | unverified | map |
| solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver | 2 | sles | zypper | not-checkable | lab | map |
| solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver | 3 | rhel | dnf | not-checkable | unverified | map |
| solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver | 4 | debian | dpkg | confirmed (proposed man) | man | map |
| solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver | 5 | sles | zypper | not-checkable | unverified | map |
| package-manager-lock-holder-before-any-delete | 1 | all | fuser | tool-missing | unverified | P |
| package-manager-lock-holder-before-any-delete | 2 | all | ls | confirmed (proposed man) | man | map |
| livepatch-state-sysfs-directory-modules-and-taint | 1 | all | ls | not-checkable | lab | map |
| livepatch-state-sysfs-directory-modules-and-taint | 2 | all | lsmod | confirmed (proposed man) | lab | - |
| livepatch-state-sysfs-directory-modules-and-taint | 3 | all | cat | not-checkable | lab | map |
| livepatch-state-sysfs-directory-modules-and-taint | 4 | rhel | none | n/a row | none | n/a |
| livepatch-state-sysfs-directory-modules-and-taint | 5 | debian | none | n/a row | none | n/a |
| chrony-sources-symbols-makestep-and-rtc-before-stepping | 1 | all | chronyc | tool-missing | unverified | P |
| chrony-sources-symbols-makestep-and-rtc-before-stepping | 2 | all | chronyc | tool-missing | unverified | P |
| chrony-sources-symbols-makestep-and-rtc-before-stepping | 3 | all | chronyc | tool-missing | unverified | P |
| chrony-sources-symbols-makestep-and-rtc-before-stepping | 4 | all | hwclock | tool-missing | unverified | P |
| glibc-dns-timeouts-resolv-conf-options-and-res-options | 1 | all | dig | tool-missing | unverified | P |
| glibc-dns-timeouts-resolv-conf-options-and-res-options | 2 | all | getent | not-checkable | unverified | - |
| glibc-dns-timeouts-resolv-conf-options-and-res-options | 3 | all | printf | confirmed (proposed man) | unverified | - |
| dns-lookup-path-nsswitch-hosts-getent-versus-dig | 1 | all | getent | not-checkable | unverified | - |
| dns-lookup-path-nsswitch-hosts-getent-versus-dig | 2 | all | getent | not-checkable | unverified | - |
| dns-lookup-path-nsswitch-hosts-getent-versus-dig | 3 | all | dig | tool-missing | unverified | P |
| dns-lookup-path-nsswitch-hosts-getent-versus-dig | 4 | all | dig | tool-missing | unverified | P |
| crypto-policy-show-check-and-openssl-handshake-probe | 1 | all | update-crypto-policies | tool-missing | unverified | P |
| crypto-policy-show-check-and-openssl-handshake-probe | 2 | all | update-crypto-policies | tool-missing | unverified | P |
| crypto-policy-show-check-and-openssl-handshake-probe | 3 | all | update-crypto-policies | tool-missing | unverified | P |
| crypto-policy-show-check-and-openssl-handshake-probe | 4 | all | update-crypto-policies | tool-missing | unverified | P |
| crypto-policy-show-check-and-openssl-handshake-probe | 5 | all | update-crypto-policies | tool-missing | unverified | P |
| crypto-policy-show-check-and-openssl-handshake-probe | 6 | all | openssl | tool-missing | unverified | P |
| crypto-policy-show-check-and-openssl-handshake-probe | 7 | all | openssl | tool-missing | unverified | P |
| support-state-facts-to-record-before-escalation | 1 | all | cat | confirmed (proposed man) | unverified | map |
| support-state-facts-to-record-before-escalation | 2 | all | uname | confirmed (proposed man) | man | map |
| support-state-facts-to-record-before-escalation | 3 | all | cat | not-checkable | unverified | map |
| support-state-facts-to-record-before-escalation | 4 | all | cat | not-checkable | unverified | map |
| support-state-facts-to-record-before-escalation | 5 | all | lsmod | confirmed (proposed man) | man | - |
| support-state-facts-to-record-before-escalation | 6 | all | modinfo | confirmed (proposed man) | man | map |
| support-state-facts-to-record-before-escalation | 7 | all | mokutil | tool-missing | unverified | P |
| support-state-facts-to-record-before-escalation | 8 | rhel | rpm | flag-missing | unverified | map |
| support-state-facts-to-record-before-escalation | 9 | sles | rpm | flag-missing | unverified | map |
| support-state-facts-to-record-before-escalation | 10 | rhel | rpm | confirmed (proposed man) | man | map |
| support-state-facts-to-record-before-escalation | 11 | sles | rpm | confirmed (proposed man) | man | map |
| support-state-facts-to-record-before-escalation | 12 | sles | zypper | not-checkable | unverified | map |
| support-state-facts-to-record-before-escalation | 13 | debian | dpkg | confirmed (proposed man) | man | map |
| support-state-facts-to-record-before-escalation | 14 | debian | dpkg | confirmed (proposed man) | man | map |
| evidence-archive-check-size-and-checksum-before-upload | 1 | all | du | flag-missing | unverified | - |
| evidence-archive-check-size-and-checksum-before-upload | 2 | all | sha256sum | confirmed (proposed man) | man | - |
| evidence-archive-check-size-and-checksum-before-upload | 3 | all | sha256sum | confirmed (proposed man) | man | - |
| evidence-archive-check-size-and-checksum-before-upload | 4 | all | tar | confirmed (proposed man) | man | - |
| evidence-archive-check-size-and-checksum-before-upload | 5 | all | xz | confirmed (proposed man) | man | - |
| evidence-archive-check-size-and-checksum-before-upload | 6 | all | gzip | confirmed (proposed man) | man | - |
| evidence-archive-check-size-and-checksum-before-upload | 7 | all | split | confirmed (proposed man) | man | - |
| case-summary-fields-for-a-vendor-escalation | 1 | all | journalctl | not in report - no run yet | unverified | P |
| case-summary-fields-for-a-vendor-escalation | 2 | all | journalctl | not in report - no run yet | unverified | P |
| case-summary-fields-for-a-vendor-escalation | 3 | all | timedatectl | not in report - no run yet | unverified | P |
| case-summary-fields-for-a-vendor-escalation | 4 | all | uname | not in report - no run yet | unverified | map |
| sssd-read-service-state-domain-status-logs-and-cache-files | 1 | all | systemctl | not in report - no run yet | unverified | P |
| sssd-read-service-state-domain-status-logs-and-cache-files | 2 | all | sssctl | not in report - no run yet | unverified | P |
| sssd-read-service-state-domain-status-logs-and-cache-files | 3 | all | sssctl | not in report - no run yet | unverified | P |
| sssd-read-service-state-domain-status-logs-and-cache-files | 4 | all | sssctl | not in report - no run yet | unverified | P |
| sssd-read-service-state-domain-status-logs-and-cache-files | 5 | all | sssctl | not in report - no run yet | unverified | P |
| sssd-read-service-state-domain-status-logs-and-cache-files | 6 | all | ls | not in report - no run yet | unverified | map |
| sssd-read-service-state-domain-status-logs-and-cache-files | 7 | all | ls | not in report - no run yet | unverified | map |
| sssd-read-service-state-domain-status-logs-and-cache-files | 8 | all | journalctl | not in report - no run yet | unverified | P |
| systemd-resolved-read-status-stub-listener-dnsovertls-and-cache | 1 | all | systemctl | not in report - no run yet | unverified | P |
| systemd-resolved-read-status-stub-listener-dnsovertls-and-cache | 2 | all | readlink | not in report - no run yet | unverified | - |
| systemd-resolved-read-status-stub-listener-dnsovertls-and-cache | 3 | all | resolvectl | not in report - no run yet | unverified | P |
| systemd-resolved-read-status-stub-listener-dnsovertls-and-cache | 4 | all | resolvectl | not in report - no run yet | unverified | P |
| systemd-resolved-read-status-stub-listener-dnsovertls-and-cache | 5 | all | systemd-analyze | not in report - no run yet | unverified | P |
| systemd-resolved-read-status-stub-listener-dnsovertls-and-cache | 6 | all | ss | not in report - no run yet | unverified | P |
| systemd-resolved-read-status-stub-listener-dnsovertls-and-cache | 7 | all | journalctl | not in report - no run yet | unverified | P |

Totals: 115 rows; 58 `P`, 32 `map`, 23 `-`, 2 `n/a`.

## B. Proposed packages.txt rows, ready to paste

Insert after the `supportconfig` block and before the `# ipmitool and nvme` block. 25 tool lines. Sources used, exactly as the existing comments cite them:
- rhel: AlmaLinux 10 BaseOS or AppStream `primary.xml.gz`, which carries the file list (`https://repo.almalinux.org/almalinux/10/<BaseOS|AppStream>/x86_64/os/repodata/`).
- sles: `https://scc.suse.com/api/package_search/packages?product_id=2609&query=<pkg>` for the package in the SLE 15.6 module, plus the openSUSE Leap 15.6 oss filelists under `https://download.opensuse.org/distribution/leap/15.6/repo/oss/repodata/` (a proxy for the SLE 15.6 codebase, the same fallback `dev/man-check.md` allows) for the binary-to-package step.
- debian: `https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz` and `Contents-all.gz`.

```
# E11 tools (cards T120 to T124): list proposed 2026-12-22 in dev/logs/MC3-L.md.
# rhel sources are AlmaLinux 10 BaseOS or AppStream primary metadata, which lists
# the files of each package; sles sources are the SCC query plus the Leap 15.6
# filelists (proxy for the SLE 15.6 codebase); debian sources are the trixie
# Contents files. Every `none` carries its reason.

systemctl   rhel:systemd sles:systemd debian:systemd
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/systemctl in systemd.
# sles: https://scc.suse.com/api/package_search/packages?product_id=2609&query=systemd lists systemd in the Basesystem Module; the Leap 15.6 filelists list /usr/bin/systemctl in systemd.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/systemctl in systemd.

systemd-analyze rhel:systemd sles:systemd debian:systemd
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/systemd-analyze in systemd.
# sles: SCC query=systemd; the Leap 15.6 filelists list /usr/bin/systemd-analyze in systemd.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/systemd-analyze in systemd.

journalctl rhel:systemd sles:systemd debian:systemd
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/journalctl in systemd.
# sles: SCC query=systemd; the Leap 15.6 filelists list /usr/bin/journalctl in systemd.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/journalctl in systemd.

timedatectl rhel:systemd sles:systemd debian:systemd
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/timedatectl in systemd.
# sles: SCC query=systemd; the Leap 15.6 filelists list /usr/bin/timedatectl in systemd.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/timedatectl in systemd.

resolvectl rhel:systemd sles:none debian:systemd-resolved
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/resolvectl in systemd (on AlmaLinux 9 the same binary is in systemd-resolved).
# sles: none - no read source shows which SLE 15.6 package carries /usr/bin/resolvectl; the Leap 15.6 filelists put it in systemd-network, which SCC lists only under SUSE Package Hub.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/resolvectl in systemd-resolved.

findmnt rhel:util-linux-core sles:util-linux-systemd debian:util-linux
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/findmnt in util-linux-core.
# sles: SCC query=util-linux-systemd lists it in the Basesystem Module; the Leap 15.6 filelists list /usr/bin/findmnt in util-linux-systemd.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/findmnt in util-linux.

hwclock rhel:util-linux sles:util-linux debian:util-linux-extra
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/hwclock in util-linux.
# sles: SCC query=util-linux; the Leap 15.6 filelists list /usr/sbin/hwclock in util-linux.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/sbin/hwclock in util-linux-extra.

getenforce rhel:libselinux-utils sles:selinux-tools debian:selinux-utils
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/getenforce in libselinux-utils.
# sles: SCC query=selinux-tools lists it in the Basesystem Module; the Leap 15.6 filelists list /usr/sbin/getenforce in selinux-tools.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/sbin/getenforce in selinux-utils.

sestatus rhel:policycoreutils sles:policycoreutils debian:policycoreutils
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/sestatus in policycoreutils (not in libselinux-utils).
# sles: SCC query=policycoreutils; the Leap 15.6 filelists list /usr/sbin/sestatus in policycoreutils.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/sbin/sestatus in policycoreutils.

ausearch rhel:audit sles:audit debian:auditd
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/ausearch in audit.
# sles: SCC query=audit; the Leap 15.6 filelists list /usr/sbin/ausearch in audit.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/sbin/ausearch in auditd.

auditctl rhel:audit-rules sles:audit debian:auditd
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/auditctl in audit-rules (on AlmaLinux 9 the same binary is in audit).
# sles: SCC query=audit; the Leap 15.6 filelists list /usr/sbin/auditctl in audit.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/sbin/auditctl in auditd.

audit2allow rhel:policycoreutils-python-utils sles:policycoreutils-python-utils debian:policycoreutils-python-utils
# rhel: AlmaLinux 10 AppStream primary metadata, /usr/bin/audit2allow in policycoreutils-python-utils.
# sles: SCC query=policycoreutils-python-utils; the Leap 15.6 filelists list /usr/bin/audit2allow in policycoreutils-python-utils.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-all.gz, /usr/bin/audit2allow in policycoreutils-python-utils.

semodule rhel:policycoreutils sles:policycoreutils debian:policycoreutils
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/semodule in policycoreutils.
# sles: SCC query=policycoreutils; the Leap 15.6 filelists list /usr/sbin/semodule in policycoreutils.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/sbin/semodule in policycoreutils.

aa-status rhel:none sles:apparmor-parser debian:apparmor
# rhel: none - AlmaLinux 10 BaseOS and AppStream primary metadata list no package with apparmor in the name, so the tool is not installable there.
# sles: SCC query=apparmor-parser; the Leap 15.6 filelists list /usr/sbin/aa-status in apparmor-parser (not in apparmor-utils).
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/sbin/aa-status in apparmor.

aa-complain rhel:none sles:apparmor-utils debian:apparmor-utils
# rhel: none - no apparmor package in the AlmaLinux 10 repositories.
# sles: SCC query=apparmor-utils; the Leap 15.6 filelists list /usr/sbin/aa-complain in apparmor-utils.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-all.gz, /usr/sbin/aa-complain in apparmor-utils.

aa-enforce rhel:none sles:apparmor-utils debian:apparmor-utils
# rhel: none - no apparmor package in the AlmaLinux 10 repositories.
# sles: SCC query=apparmor-utils; the Leap 15.6 filelists list /usr/sbin/aa-enforce in apparmor-utils.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-all.gz, /usr/sbin/aa-enforce in apparmor-utils.

fuser rhel:psmisc sles:psmisc debian:psmisc
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/fuser in psmisc.
# sles: SCC query=psmisc; the Leap 15.6 filelists list /usr/bin/fuser in psmisc.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/fuser in psmisc.

chronyc rhel:chrony sles:chrony debian:chrony
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/chronyc in chrony.
# sles: SCC query=chrony; the Leap 15.6 filelists list /usr/bin/chronyc in chrony.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/chronyc in chrony.

dig rhel:bind-utils sles:bind-utils debian:bind9-dnsutils
# rhel: AlmaLinux 10 AppStream primary metadata, /usr/bin/dig in bind-utils (AlmaLinux 9 also ships bind9.18-utils).
# sles: SCC query=bind-utils; the Leap 15.6 filelists list /usr/bin/dig in bind-utils.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/dig in bind9-dnsutils.

update-crypto-policies rhel:crypto-policies-scripts sles:crypto-policies-scripts debian:none
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/update-crypto-policies in crypto-policies-scripts.
# sles: SCC query=crypto-policies-scripts; the Leap 15.6 filelists list /usr/bin/update-crypto-policies in crypto-policies-scripts.
# debian: none - https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz and Contents-all.gz list no update-crypto-policies.

openssl rhel:openssl sles:openssl-3 debian:openssl
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/openssl in openssl.
# sles: SCC query=openssl-3 lists it in the Basesystem Module; the Leap 15.6 filelists list /usr/bin/openssl in openssl-3.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/openssl in openssl.

mokutil rhel:mokutil sles:mokutil debian:mokutil
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/bin/mokutil in mokutil.
# sles: SCC query=mokutil; the Leap 15.6 filelists list /usr/bin/mokutil in mokutil.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/mokutil in mokutil.

sssctl rhel:sssd-tools sles:none debian:sssd-tools
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/sssctl in sssd-tools.
# sles: none - SCC lists sssd and sssd-tools in the SLE 15.6 Basesystem Module but no read source shows which one carries /usr/sbin/sssctl, and Leap 15.6 has no sssd package to read.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/sbin/sssctl in sssd-tools.

ss rhel:iproute sles:iproute2 debian:iproute2
# rhel: AlmaLinux 10 BaseOS primary metadata, /usr/sbin/ss in iproute.
# sles: SCC query=iproute2; the Leap 15.6 filelists list /usr/bin/ss in iproute2.
# debian: https://ftp.debian.org/debian/dists/trixie/main/Contents-amd64.gz, /usr/bin/ss in iproute2.

zypper-log sles:zypper-log
# sles: SCC query=zypper-log; the Leap 15.6 filelists list /usr/sbin/zypper-log in zypper-log.
# rhel/debian: not used in any row.
```

### B2. Tools with no proposed row (the `-` group, 23 rows)

The binary is already in every family image (the cache has its man or help text, and the 2026-12-14 report confirmed or left only path, flag and subcommand problems), so an install cannot change the result:

- `getent` (5 rows, 1 already `man`): in glibc-common (rhel), glibc (sles), libc-bin (debian); the four `not-checkable` rows name a database argument, which getent has no per-database help for. A reviewer checks them against `man getent`.
- `printf` (1 row): coreutils; the row was proposed `man` already, and the redirect is dropped by the parser.
- `readlink` (1 row): coreutils; the row names `/etc/resolv.conf`, so it stays `unverified` by the path rule of `dev/man-check.md` step 6 whatever the package is.
- `cp` (2 rows): coreutils; both were proposed `man`.
- `lsmod` (2 rows): kmod; both were proposed `man`.
- `grep` (1 row): grep; proposed `man`, the row names a log file.
- `du` (1 row): coreutils; the row is `flag-missing` on the combined token `-sh`, which a package cannot change.
- `sha256sum` (2), `tar` (1), `xz` (1), `gzip` (1), `split` (1): coreutils, tar, xz-utils, gzip, coreutils; all proposed `man` already.
- `rpmdb` (4 rows): a binary of rpm on rhel and of rpm on sles; the rhel rows were proposed `man`, the sles row 6 fails on `--verifydb`, which the older rpm there does not document. If a later image lacks it, add `rpmdb rhel:rpm sles:rpm`.

## C. Images and the per-image install list for the follow-up run

`tools/check-man` maps a row family to one image (`FAMILY_IMAGES`): `rhel` to `almalinux:10`, `sles` to `registry.suse.com/bci/bci-base:15.6`, `debian` to `debian:13`. `almalinux:9` is used only by a `rhel9` row and no E11 row is release-scoped, so that image is not started by this run and gets no install. Both the report of 2026-12-14 and the N5 run used the same four images, so the run reproduces that set.

almalinux:10 (rhel, proxy):
systemd, util-linux-core, util-linux, libselinux-utils, policycoreutils, audit, audit-rules, policycoreutils-python-utils, psmisc, chrony, bind-utils, crypto-policies-scripts, openssl, mokutil, sssd-tools, iproute (16 packages). No apparmor package exists there.

registry.suse.com/bci/bci-base:15.6 (sles, proxy):
systemd, util-linux-systemd, util-linux, selinux-tools, policycoreutils, audit, policycoreutils-python-utils, apparmor-parser, apparmor-utils, psmisc, chrony, bind-utils, crypto-policies-scripts, openssl-3, mokutil, iproute2, zypper-log (17 packages). Nothing is installed for `sssctl` and `resolvectl`.

debian:13 (debian, no proxy):
systemd, systemd-resolved, util-linux, util-linux-extra, selinux-utils, policycoreutils, auditd, policycoreutils-python-utils, apparmor, apparmor-utils, psmisc, chrony, bind9-dnsutils, openssl, mokutil, sssd-tools, iproute2 (17 packages). Nothing is installed for `update-crypto-policies`.

The script installs `man-db` (or `man`) itself; nothing is added for that.

### C2. Stale cache markers to clear before that run

`tools/check-man` treats a `<tool>.missing` marker as a cached result (`tool_cached`), so the run would skip every tool it has already marked absent and the installs would change nothing. Clear the marker of each tool this list installs, per image, before the run:

- `dev/cache/man-check/almalinux_10/`: hwclock, getenforce, sestatus, ausearch, auditctl, audit2allow, semodule, aa-status, aa-complain, aa-enforce, fuser, chronyc, dig, openssl, mokutil, ss.
- `dev/cache/man-check/registry.suse.com_bci_bci-base_15.6/`: systemctl, systemd-analyze, journalctl, timedatectl, findmnt, getenforce, sestatus, ausearch, auditctl, audit2allow, semodule, aa-status, aa-complain, aa-enforce, fuser, chronyc, dig, update-crypto-policies, mokutil, ss, zypper-log.
- `dev/cache/man-check/debian_13/`: systemctl, systemd-analyze, journalctl, timedatectl, hwclock, getenforce, sestatus, ausearch, auditctl, audit2allow, semodule, aa-status, aa-complain, aa-enforce, fuser, chronyc, dig, update-crypto-policies, mokutil, ss.

`resolvectl` and `sssctl` have no cached entry at all, so they are collected in any case.

## D. Not settled

- `sssctl` on sles: `none` proposed. The missing source is a SLE 15.6 file list, or `rpm -qf /usr/sbin/sssctl` inside the image once `sssd-tools` is installed there (the second is an extra step in the same container as the approved run and would settle it without a guess).
- `resolvectl` on sles: `none` proposed, same missing source. It is likely that SLE 15.6 has no systemd-resolved stub at all, and then the row stays `tool-missing` on sles whatever the package name; the human may prefer to split that row by family.
- `update-crypto-policies` on debian is `none` from a read source (both trixie Contents files), not a gap.

## Notes for the reviewer

- The 43 `tool-missing` rows are the real size of entry 24 (g), not 32. After this list is applied and the run completes, the expected gain is up to 58 rows of the `P` group, less the sles `resolvectl` and `sssctl` rows and the two rows whose only image is the missing apparmor package on rhel.
- Three rows of the `P` group can never become `man` from a package alone: the `aa-*` rows and `journalctl -g` keep a family difference; the fstab `systemctl daemon-reload` row and the crypto `--set` rows are state changes. The run proposes; the reviewer decides.
- The rhel and sles images are proxies (`dev/man-check.md`, Limits); a `man` tag needs the same major version proxy, which these are.
- AlmaLinux 9 differences found while reading the metadata, for a future rhel9 row: `resolvectl` in systemd-resolved, `auditctl` in audit, `dig` in bind-utils or bind9.18-utils.

STATUS: DONE
cost: in=155000 out=9500 (estimate)
