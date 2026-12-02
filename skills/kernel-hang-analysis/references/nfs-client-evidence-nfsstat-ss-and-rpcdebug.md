---
id: nfs-client-evidence-nfsstat-ss-and-rpcdebug
title: Collect NFS client evidence with nfsstat, ss and rpcdebug
topic: kernel-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [nfsstat, ss, rpcdebug, ps]
artifacts: [kernel-log]
symptoms: [nfs client hung, nfsstat retransmissions, sockets on port 2049, enable sunrpc debug]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Collect NFS client evidence with nfsstat, ss and rpcdebug

## Summary
`nfsstat` gives client counters, `ss` the sockets. Debug flags make the kernel log NFS messages; set them only with the human's agreement, then clear them.

## Details
- `nfsstat -c` prints client statistics, `-r` RPC statistics, `-m` the NFS mounts (host nfsstat(8)); that page does not name the retry counter, and no threshold is checked.
- `ss -t -a '( dport = :2049 or sport = :2049 )'` lists TCP sockets with port 2049 on either side (host ss(8)); whether that port is NFS everywhere is not checked.
- `ps -eo pid,stat,wchan:32,comm` finds blocked tasks; `/proc/<PID>/stack` (`<PID>` is a task ID; CONFIG_STACKTRACE, ptrace-mode check) and `/proc/<PID>/wchan` show the wait (host ps(1), proc_pid_stack(5), proc_pid_wchan(5)).
- `rpcdebug -m <MODULE> -s all` sets all SunRPC or NFS client flags; `-c` clears them; `<MODULE>` is `rpc` or `nfs` (host rpcdebug(8)).
- The flags live in `/proc/sys/sunrpc/<MODULE>_debug`; log volume is not checked, so expect a possible flood (host rpcdebug(8)).

## Commands
CONFIRM WITH HUMAN: debug flags make the kernel log RPC events and can flood the log.
CONFIRM WITH HUMAN: `-c all` clears every flag of the module, also ones set by others; run it after capture.

| Family | Command | Verified |
| - | - | - |
| all | `nfsstat -c` | unverified |
| all | `nfsstat -r` | unverified |
| all | `nfsstat -m` | unverified |
| all | `ss -t -a '( dport = :2049 or sport = :2049 )'` | unverified |
| all | `ps -eo pid,stat,wchan:32,comm` | unverified |
| all | `cat /proc/<PID>/stack` | unverified |
| all | `rpcdebug -m <MODULE> -s all` | unverified |
| all | `rpcdebug -m <MODULE> -c all` | unverified |

## Pitfalls
- `nfsstat -m` ignores other options (host nfsstat(8)). The host has man pages but no binary for `nfsstat` and `rpcdebug`; per-family nfs-utils is not checked.

## Related
- nfs-hang-d-state-and-killable-waits: D state and mount options
- log-gaps-from-rate-limits-and-ring-wrap: what a flooded log hides
