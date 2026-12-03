---
id: nfs-timeo-retrans-soft-and-softreval-behaviour
title: What soft, softerr and softreval do when an NFS request times out
topic: live-system
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [nfsstat]
artifacts: [live]
symptoms: [NFS soft mount returns EIO, NFS request times out with ETIMEDOUT, softreval NFS server down]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# What soft, softerr and softreval do when an NFS request times out

## Summary
A timed-out NFS request follows its mount option: `hard` retries forever, `soft` returns `EIO`, `softerr` returns `ETIMEDOUT` after `retrans` attempts. `softreval` only changes what cached data is served while the server is down.

## Details
- The page warns a "soft" timeout can silently corrupt data in some cases; use `soft` or `softerr` only when responsiveness outweighs integrity; TCP or a larger `retrans` may reduce the risk (host nfs(5)).
- `retrans` is the retry count before further recovery; after it the client logs "server not responding" and then follows hard or soft (host nfs(5)).
- `timeo` is in deciseconds. For TCP the wait grows by `timeo` per retransmission up to 600 s (linear backoff); for UDP an adaptive estimate covers frequent request types and doubles up to 60 s (host nfs(5)).
- `nosoftreval` is the default: a failed revalidation follows hard or soft. `softreval` serves cached paths and attributes while the server is down; under `soft`, uncached work times out after `retrans` (host nfs(5)).

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `nfsstat -m` | unverified |

## Pitfalls
- A `timeo` above the default is set to the default; this host's page calls 600 the TCP default and another nfs-utils version may differ (host nfs(5)).
- `softerr`, `softreval`: this host's nfs(5); older releases not checked.

## Related
- nfs-hang-d-state-and-killable-waits: hard, soft and killable waits on the same mount
- nfs-mount-options-in-effect-attribute-cache-lookupcache-and-nconnect: confirm timeo and retrans on the live mount
- nfs-client-evidence-nfsstat-ss-and-rpcdebug: counters and sockets for timed-out requests
