---
id: nfs-estale-stale-file-handle-cause-and-client-evidence
title: Why an NFS mount returns ESTALE and what the client shows
topic: live-system
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [findmnt, nfsstat]
artifacts: [live]
symptoms: [Stale file handle, ESTALE on one NFS path]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Why an NFS mount returns ESTALE and what the client shows

## Summary
ESTALE, errno `Stale file handle`, means the server reported a handle's object gone, or the client marked its own inode stale after a GETATTR failed with ESTALE.

## Details
- NFSv4 code 70 is NFS4ERR_STALE (RFC 7530, 8881): object gone, access revoked, or its file system left the server.
- A volatile handle gets FHEXPIRED when the server cannot tell the object was removed (RFC 7530).
- v6.12 source, no observed log: GETATTR failing with -ESTALE marks a non-directory inode stale and drops caches, a directory only drops caches; a stale inode with valid cached attributes returns -ESTALE with no server call (7 tags; marking call absent at v4.18).
- if one path fails -> its handle is stale, not a lost network; if the whole mount fails -> a human checks the export server-side.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `findmnt -t nfs,nfs4 -o TARGET,SOURCE,OPTIONS` | unverified |
| all | `nfsstat -m` | unverified |

## Pitfalls
- No local text proves a cure: `drop_caches` 2 frees dentries and inodes but names no stale handle; a remount is not checked.
- `umount -l` detaches now, cleans later; this host's umount(8): remounts will not be possible, a reboot is expected; `lsof +D` can take long (lsof(8)).
- Only NFSv4 RFC text is local; the NFSv3 error, distro backports and family differences are not checked.

## Related
- nfs-hang-d-state-and-killable-waits: same mount when requests hang, not fail
- nfs-client-evidence-nfsstat-ss-and-rpcdebug: nfsstat and rpcdebug
- nfs-mount-options-in-effect-attribute-cache-lookupcache-and-nconnect: attribute cache and lookupcache on the mount
