---
id: kernel-taint-flags-decode
title: Decode the kernel taint mask and the Tainted letters in an oops
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [kernel-chktaint]
artifacts: [kernel-log, vmcore]
symptoms: [Tainted P W O, cat /proc/sys/kernel/tainted, kernel is tainted, taint bit 12]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/tainted-kernels.html]
---

# Decode the kernel taint mask and the Tainted letters in an oops

## Summary
The kernel records events that make later problems harder to trust. An oops header shows it as `Tainted:` plus one character per bit, or `Not tainted` when the mask is 0; a running system shows a number in `/proc/sys/kernel/tainted`. Bit n has the value 2 to the power n.

## Details
- The header has one character per bit, in order: a set bit shows its letter, a clear bit a blank, except bit 0, which shows `G` when clear.
- Most relevant to support: 0 `P` proprietary module, 1 `F` module force loaded, 3 `R` module force unloaded, 12 `O` out-of-tree module, 13 `E` unsigned module.
- State bits: 4 `M` machine check, 5 `B` bad page, 7 `D` oops, 9 `W` warning, 14 `L` soft lockup, 15 `K` live patch, 16 `X` auxiliary.
- Other letters: 2 `S`, 6 `U`, 8 `A`, 10 `C`, 11 `I`, 17 `T`; 18 `N` (not at v5.15). Upstream `kernel/panic.c` read at v4.18, v5.14, v5.15 (bits 0 to 17) and v6.1 to v6.12 (0 to 18); numbers follow table order.
- if `M` or `B` is set -> hardware is a candidate cause.
- if `D` is in the header at the start of an oops -> an earlier oops happened. x86 sets `D` late in the oops path, after a possible `crash_kexec`, so a vmcore mask may lack `D` for the crashing oops.
- if a letter is not listed here -> read the table in `kernel/panic.c` of that release.
- Vendors set their own support terms for `P`, `O` and `E`.
- `<CHKTAINT>` is the path of the script `kernel-chktaint`; name and path unverified.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `cat /proc/sys/kernel/tainted` | unverified |
| all | `t=$(cat /proc/sys/kernel/tainted); for i in $(seq 0 19); do [ $((t>>i&1)) = 1 ] && echo "bit $i"; done` | unverified |
| all | `sh <CHKTAINT>` | unverified |

## Pitfalls
- Distro kernels may add or drop flags; no supported release was checked.
- Bit 16 `X` has a distributor-specific meaning; see that vendor's documentation.
- The loop prints bit numbers.
