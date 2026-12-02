---
id: package-manager-lock-holder-before-any-delete
title: Find the package manager lock holder before any delete
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [fuser, ls]
artifacts: [kernel-log]
symptoms: [Could not get lock, another process is holding, zypp lock, dpkg frontend lock]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Find the package manager lock holder before any delete

## Summary
A package tool takes a lock around a transaction. A lock file that exists is not proof that the lock is held, so find the holder, as root, before calling it stale.

## Details
- `<LOCKFILE>` is the lock file of a package manager; the path differs per tool and release and is not checked here.
- `fuser -v <LOCKFILE>` shows the processes using the file in a ps-like style, with PID, USER, COMMAND and ACCESS (man fuser).
- `fuser` may not list files opened by other users' processes (man fuser): a non-root `fuser -v /usr/lib/systemd/systemd` printed nothing (exit 1) though PID 1 runs it (one host).
- A file that exists is not a held lock: on one host `/run/zypp.pid` was present, 0 bytes, and a non-root `fuser -v` printed nothing (exit 1). That run names no holder; use root.
- zypper(8) on that host does not name `zypp.pid`; the path stays unverified.
- if `fuser` lists a PID -> that process has the file open; read its command line and state before deciding.
- if `fuser` as root lists nothing -> no process has the file open now; whether a tool holds its lock another way is not checked, so leave the file in place.

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `fuser -v <LOCKFILE>` | unverified |
| all | `ls -l <LOCKFILE>` | unverified |

## Pitfalls
- Deleting a lock file or killing the holder is not a step here; the effect of either is not checked, so a human decides.
- One host only (openSUSE Tumbleweed); other lock file names and paths are not checked.
- `fuser` prints nothing and exits non-zero when no process accesses the file or on a fatal error (man fuser).

## Related
- lsof-and-fuser-find-holders-of-a-file-or-mount: the general file and mount reading
- package-history-sources-rpm-zypp-dnf-and-dpkg: which transaction ran last
