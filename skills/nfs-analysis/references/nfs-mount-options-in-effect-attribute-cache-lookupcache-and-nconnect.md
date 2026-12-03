---
id: nfs-mount-options-in-effect-attribute-cache-lookupcache-and-nconnect
title: Read the NFS options in effect for attribute cache and nconnect
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [nfsstat]
artifacts: [live]
symptoms: [NFS option not in effect, stale NFS attributes, nconnect connections]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Read the NFS options in effect for attribute cache and nconnect

## Summary
A mount runs with requested options plus values agreed with the server; judge caching from the mount, not fstab.

## Details
- `nfsstat -m` prints each mounted NFS file system; in `/proc/PID/mountinfo` field 6 is per-mount options, field 7 optional `tag[:value]` fields, label 11 per-superblock options: read 6 and 11 (host man pages).
- negotiated `rsize` and `wsize` show in /proc/mounts; nfs(5) also names /etc/mtab, but mount(8) calls classic mtab off by default. Unset, both sides use the largest they support.
- `ac` caches attributes and is the page default; `noac` stops attribute caching and forces synchronous writes; `actimeo=n` sets acregmin, acregmax, acdirmin and acdirmax, defaults 3, 60, 30 and 60 s (host nfs(5)).
- `lookupcache` takes `all`, `none`, `pos` or `positive`; `none` revalidates positive and negative entries before use; `nconnect=n` allows at most 16 connections (host nfs(5)).
- In `/proc/PID/mountstats` only NFS fills the statistics field (host proc_pid_mountstats(5)).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `nfsstat -m` | unverified |
| all | `cat /proc/self/mountinfo` | unverified |
| all | `cat /proc/self/mountstats` | unverified |

## Pitfalls
- `noac` disables metadata caching, not data caching; data cache races remain (host nfs(5)).
- `nconnect` and its limit: this host's nfs(5); older releases not checked.

## Related
- nfs-hang-d-state-and-killable-waits: the mount behind a stuck task
- nfs-timeo-retrans-soft-and-softreval-behaviour: what timeo and retrans do on timeout
- nfs-mountstats-rtt-versus-execution-time-per-operation: per-operation times from the same mountstats
