---
id: nfs-mountstats-rtt-versus-execution-time-per-operation
title: nfsiostat RTT versus execution time per NFS operation
topic: performance
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [nfsiostat, mountstats]
artifacts: [live]
symptoms: [nfsiostat avg RTT vs avg exe, high NFS execution time low RTT]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# nfsiostat RTT versus execution time per NFS operation

## Summary
nfsiostat reads `/proc/self/mountstats` and shows avg RTT, avg exe and avg queue per NFS operation. Read them together: an exe value well above RTT means time is spent outside the send-to-reply span. The averages do not split network time from server time, so do not blame the filer from them alone.

## Details
- avg RTT: send RPC until reply; avg exe: hand to kernel until completion, includes RTT; avg queue: task created until transmitted (nfsiostat man, HEAD).
- So an exe-over-RTT gap is time outside send-to-reply.
- The default nfsiostat report shows per-operation sections for READ, WRITE and READ_PLUS; `mountstats` with no sub-command prints per-op backlog wait, RTT and execute time (mountstats man, mountstats.py HEAD).
- First interval report covers since mount; `mountstats -f` reads a file, `-S` diffs a since-file.
- Per-op line: queue 5, RTT 6, exe 7, errors 8 (nfs-iostat.py).
- To verify (unverified): whether `/proc/PID/mountstats` is readable only by its owner; the same file is expected to list all mounts, with only NFS adding stats.
- if exe far above RTT -> look before send or after reply, not the filer alone.

## Commands

`<INTERVAL>`: seconds between reports, `<COUNT>`: reports (omit=continuous), `<MOUNTPOINT>`: the mount.

| Family | Command | Verified |
| - | - | - |
| all | `nfsiostat <INTERVAL> <COUNT> <MOUNTPOINT>` | unverified |
| all | `mountstats <MOUNTPOINT>` | unverified |

## Pitfalls
- Whether exe contains queue time is not stated; `net/sunrpc` is not cached.
- nfs-utils versions, family packaging and counter units are not checked; pages are HEAD.
- Do not read low RTT with high exe as a filer fault.

## Related
- nfs-client-evidence-nfsstat-ss-and-rpcdebug: nfsstat on mount
- iostat-extended-columns-and-first-report: iostat first report
- nfs-mount-options-in-effect-attribute-cache-lookupcache-and-nconnect: the mount whose stats these are
