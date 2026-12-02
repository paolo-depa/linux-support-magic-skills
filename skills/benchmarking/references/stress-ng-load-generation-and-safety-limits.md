---
id: stress-ng-load-generation-and-safety-limits
title: Generate CPU, memory or disk load with stress-ng and stop it safely
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [stress-ng]
artifacts: [kernel-log]
symptoms: [generate CPU load for a test, stress-ng memory test froze the host, stress-ng cannot be killed]
verified: unverified
risk: disruptive
updated: 2026-12-02
---

# Generate CPU, memory or disk load with stress-ng and stop it safely

## Summary
stress-ng starts workers that load one subsystem for a set time. Its page warns that thrashing may be hard to stop, and that root changes out-of-memory settings so stressors become unkillable in low memory.

## Details
- `<N>` workers (0 means the number of processors, page), `<T>` duration (`s` `m` `h` `d` `y`), `<SIZE>` bytes or a memory share, `<DIR>` a path.
- `--timeout <T>` (or `-t`) runs each stressor for at least `<T>`; a swapped-out one may stop later (page).
- `--cpu <N>` CPU workers; `--vm <N> --vm-bytes <SIZE>` memory, default 256 MB; `--hdd <N>` temp files, `--hdd-bytes` default 1 GB, in `--temp-path <DIR>`, default the current directory.
- as root, stress-ng adjusts out-of-memory settings so stressors are unkillable under low memory; thrashing may be difficult to stop (page).
- bogo operations are not a reliable throughput metric and were not designed for benchmarking (page).
- evidence: one host (openSUSE Tumbleweed, stress-ng 0.22.01); other families, releases and versions not checked.

## Commands
CONFIRM WITH HUMAN: `--cpu` keeps workers busy for the whole timeout; the page says some tests can make poorly designed hardware run hot.
CONFIRM WITH HUMAN: `--vm` and `--vm-bytes` write memory and can trip the OOM killer when memory and swap are short (page).
CONFIRM WITH HUMAN: `--hdd` writes files under `--temp-path` (default: current directory) and removes them later.

| Family | Command | Verified |
| - | - | - |
| all | `stress-ng --cpu <N> --timeout <T>` | unverified |
| all | `stress-ng --vm <N> --vm-bytes <SIZE> --timeout <T>` | unverified |
| all | `stress-ng --hdd <N> --temp-path <DIR> --timeout <T>` | unverified |

## Pitfalls
- without `--timeout` a run lasts 24 hours; `--timeout 0` has no limit (page).

## Related
- benchmark-method-baseline-repeat-and-tool-limits: why bogo ops fail
- oom-kill-log-lines-global-versus-cgroup: the kill it can cause
