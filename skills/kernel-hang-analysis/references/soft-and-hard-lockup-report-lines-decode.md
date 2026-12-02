---
id: soft-and-hard-lockup-report-lines-decode
title: Decode soft and hard CPU lockup report lines
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [BUG soft lockup CPU stuck, Watchdog detected hard LOCKUP, CPU stuck for 22s, lockup taint bit]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Decode soft and hard CPU lockup report lines

## Summary
The kernel watchdog reports a soft lockup when a CPU stays in kernel code without scheduling, and a hard lockup when it also stops serving interrupts. Both lines name the CPU, the seconds counted and the task that ran there.

## Details
- soft line: `BUG: soft lockup - CPU#<N> stuck for <S>s! [<COMM>:<PID>]`, present in the cached `kernel/watchdog.c` at all seven tags. `<N>` is the CPU id, `<S>` the seconds, `<COMM>:<PID>` the task running on it.
- threshold: the code multiplies `watchdog_thresh` by 2; the cached file initialises it to 10, so the first report comes at about 20 s. A family's runtime default is not checked.
- hard line: `Watchdog detected hard LOCKUP on cpu <N>` is cached at all seven tags: in `kernel/watchdog_hld.c` at v4.18 to v6.4, in `kernel/watchdog.c` at v6.8 and v6.12. Family builds: not checked.
- a soft lockup adds a taint bit; resolve it with the taint card named in Related, not from this line.
- the line is followed by a register or stack dump (cached at all seven tags); if the same CPU repeats -> the loop is in those frames (usual first reading, not proof).
- on a virtual machine a vCPU descheduled by the hypervisor can look like a lockup: unverified, no local source.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "lockup"` | unverified |
| all | `cat /proc/sys/kernel/tainted` | unverified |

## Pitfalls
- `softlockup_panic`, `hardlockup_panic`, `watchdog_thresh`, `nmi_watchdog` and `softlockup_all_cpu_backtrace` are real names in the cached file; setting a panic knob is a state change; a vmcore needs kdump armed first.
- Raising `watchdog_thresh` hides the symptom; do not read a silent log as a fixed host.
- Base tags are evidence, not proof; distro kernels backport.

## Related
- kernel-taint-flags-decode: the softlockup taint bit and its letter
- kdump-capture-chain: arm capture before any panic-on-lockup setting
- log-line-triage-by-context: lockup lines next to other faults
