---
id: kernel-taint-flags-decode
title: Decode the kernel taint mask and the Tainted letters in an oops
topic: kernel-evidence
kind: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [kernel-chktaint]
artifacts: [kernel-log, vmcore]
signals: [Tainted P W O, cat /proc/sys/kernel/tainted, kernel is tainted, taint bit 12]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/tainted-kernels.html]
---

# Decode the kernel taint mask and the Tainted letters in an oops

## Summary
The kernel records events that make later problems harder to trust as a bitmask. An oops shows it as `Tainted:` followed by letters and blanks; a running system shows it as a number in `/proc/sys/kernel/tainted`. Bit n has the value 2 to the power n, and 0 means untainted. The flag stays set until reboot, even after the cause is gone.

## Details
- A letter appears in the log at the position of its bit; a blank means the bit is clear.
- Bits that matter most in a support case: 0 `P` proprietary module, 1 `F` module force loaded, 3 `R` module force unloaded, 12 `O` out-of-tree module, 13 `E` unsigned module.
- Bits that point at the machine or kernel state: 4 `M` machine check seen, 5 `B` bad page, 7 `D` earlier oops or BUG, 9 `W` earlier warning, 14 `L` soft lockup seen, 15 `K` live patch applied, 16 `X` set by the distributor.
- if `M` or `B` is set -> look for hardware errors before blaming software.
- if `D` is set -> an earlier oops exists; the crash in front of you may not be the first fault.
- if the mask holds a bit not listed here -> decode it with the kernel tool or the kernel's table.
- Support terms for `P`, `O` and `E` are set by each vendor; this card does not decide them.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/sys/kernel/tainted` | unverified |
| all | `t=$(cat /proc/sys/kernel/tainted); for i in $(seq 0 19); do [ $((t>>i&1)) = 1 ] && echo "bit $i"; done` | unverified |
| all | `sh kernel-chktaint` | unverified |

## Pitfalls
- The number of defined bits grows with the kernel. Enterprise kernels know fewer bits than the newest upstream; an unknown bit is not an error.
- Bit 16 `X` has a distributor-specific meaning; read that vendor's documentation.
- `kernel-chktaint` lives in the kernel tree under `tools/debugging`; some distros ship it in their kernel tools package.
