---
id: nfsv4-grace-period-stale-clientid-and-state-recovery
title: NFSv4 grace, stale client ID and state recovery lines
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [dmesg]
artifacts: [kernel-log]
symptoms: [NFS4ERR_GRACE, stale clientid, lost locks]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# NFSv4 grace, stale client ID and state recovery lines

## Summary
After a restart an NFSv4 server enters a grace period and refuses new work; dropped IDs give stale-ID errors. Client log lines can carry the protocol code.

## Details
- RFC 7530, RFC 8881: `NFS4ERR_GRACE` 10013, `NFS4ERR_STALE_CLIENTID` 10022, `NFS4ERR_STALE_STATEID` 10023.
- RFC 7530: during grace the server must reject READ, WRITE and non-reclaim locking with `NFS4ERR_GRACE`; clients should retry after several seconds (cached client sets `exception->delay`).
- RFC 7530: a stale ID was invalidated by a reboot or restart; the client gets a new ID and re-establishes locks (cached client: a reboot starts reclaim).
- cached `fs/nfs/nfs4state.c`, 7 tags: `NFS: state manager%s%s failed on NFSv4 server %s with error %d` prints -status: an NFS4ERR or errno number (v6.12: -EIO, -EPERM possible).
- `NFS: %s: lost %d locks` is in tag v6.1, not v5.15; `NFSv4: state recovery failed for open file %pd2, error = %d` in v5.14, not v4.18.
- 10013 -> grace, clients retry after a delay; 10022 or 10023 -> server restarted (RFC 7530), expect lock re-establishment.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `dmesg -T` | unverified |

## Pitfalls
- No log excerpt; lines are source strings from upstream tags, not distro kernels.
- `NFS4ERR_BAD_STATEID` is 10025 in RFC 7530, 10026 in RFC 8881.
- RFC 7530: grace lasts the lease period; no local text gives seconds.

## Related
- nfs-hang-d-state-and-killable-waits: the wait on stopped replies
- nfs-client-evidence-nfsstat-ss-and-rpcdebug: counters and rpcdebug
- nfs-estale-stale-file-handle-cause-and-client-evidence: stale handle versus stale client ID
