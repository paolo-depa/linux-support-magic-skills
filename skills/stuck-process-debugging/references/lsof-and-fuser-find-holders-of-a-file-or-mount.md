---
id: lsof-and-fuser-find-holders-of-a-file-or-mount
title: Find what holds a file or mount with lsof and fuser
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [lsof, fuser]
artifacts: [kernel-log]
symptoms: [which process keeps a mount busy, device or resource busy, lsof hangs on NFS]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Find what holds a file or mount with lsof and fuser

## Summary
`lsof` maps open files to processes; `fuser` lists processes on a file or mount.

## Details
- `<PID>` a process ID, `<FILE>` a path, `<MOUNTPOINT>` a mount point.
- `lsof -p <PID>` lists one process's files; `lsof <FILE>` lists its holders; `-t` prints PIDs only; `-N` selects NFS files; `+L1` selects deleted-but-open files (host lsof(8)).
- `lsof +D <DIR>` descends the whole tree, calls `stat(2)` on every entry and can take a long time (host lsof(8)). lsof can block in `stat(2)`, `lstat(2)` or `readlink(2)` when an NFS server is inaccessible, and its break techniques are "not wholly reliable".
- `-b` avoids those calls, `-S [t]` sets a timeout, `-O` removes the protection (host lsof(8)). But `-b` cannot locate a named file (AVOIDING KERNEL BLOCKS): `lsof -b -t <FILE>` printed `status error ... Resource temporarily unavailable` here. On a suspect mount use `-b -p <PID>`; never `+D` on a network mount.
- `fuser -vm <MOUNTPOINT>` and `fuser -v <FILE>` list processes in ps-like form with ACCESS; `-m` names a mount, `-u` adds the user (host fuser(1), psmisc 23.7).
- ACCESS letters include `c` current directory, `F` open for writing and `m` mmap'ed; verbose mode prints `kernel` for a mount point, knfs export or swap file (host fuser(1)).

## Commands
| Family | Command | Verified |
| - | - | - |
| all | `lsof -p <PID>` | unverified |
| all | `lsof <FILE>` | unverified |
| all | `lsof -b -p <PID>` | unverified |
| all | `fuser -vm <MOUNTPOINT>` | unverified |
| all | `fuser -v <FILE>` | unverified |

## Pitfalls
- one host (openSUSE Tumbleweed, lsof 4.99.7): tracefs stat failed; other families/releases not checked.
- `-O` can hang lsof and is not a speed fix; whether `fuser -m` blocks on an unreachable server is not checked.

## Related
- nfs-hang-d-state-and-killable-waits: a dead NFS server and D-state waits
- d-state-storage-wait-causes-and-first-evidence: a holder in D state
- stuck-process-first-split-by-state-letter-and-syscall: the state read first
