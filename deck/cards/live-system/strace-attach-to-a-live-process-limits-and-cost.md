---
id: strace-attach-to-a-live-process-limits-and-cost
title: Attach strace to a live process: what it costs and what refuses
topic: live-system
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [strace]
artifacts: [kernel-log]
symptoms: [strace attach operation not permitted, is strace -p safe on a live service]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Attach strace to a live process: what it costs and what refuses

## Summary
`strace -p` shows the calls of a running process and slows that process (host strace(1) BUGS). Read state and `/proc/<PID>/syscall` first; an attach is a late step on a service.

## Details
- `<PID>` a process ID, `<FILE>` the output, `<SET>` a syscall set.
- `strace -p <PID>` attaches to that process ID; Ctrl-C detaches and leaves it running (host strace(1)).
- `strace -f -p <PID>` on a multi-threaded process attaches to all its threads, not only thread `<PID>` (host strace(1)).
- a traced process runs more slowly than a non-traced one (strace(1) BUGS).
- BUGS names `--seccomp-bpf` as the mitigation, but it does not apply to `-p`; no mitigation is documented for a live attach. `--kill-on-exit` is not compatible with `-p` (host strace(1)).
- `-o <FILE>` writes to a file, `-tt` timestamps, `-T` per-call duration, `-e trace=<SET>` limits calls (host strace(1)).
- a non-descendant attach can be refused; on one host (openSUSE Tumbleweed, strace 7.3): `strace: attach: ptrace(PTRACE_SEIZE, <PID>): Operation not permitted` and `strace: sysctl kernel.yama.ptrace_scope = 1 may be restricting this attach`. `ptrace_scope` is the Yama file (host ptrace(2)); this host read 1, other families and releases not checked.

## Commands
CONFIRM WITH HUMAN: a traced process runs more slowly (strace(1)); on a service this changes its timing; agree with the owner.

| Family | Command | Verified |
| - | - | - |
| all | `strace -p <PID> -o <FILE>` | unverified |
| all | `strace -f -p <PID> -o <FILE>` | unverified |
| all | `strace -tt -T -e trace=<SET> -p <PID> -o <FILE>` | unverified |

## Pitfalls
- no slowdown figure is printed locally; do not invent one.

## Related
- stuck-process-first-split-by-state-letter-and-syscall: the cheaper state read first
- strace-last-syscalls-before-a-crash: reading a saved trace
- strace-output-line-formats: line shapes
- d-state-storage-wait-causes-and-first-evidence: a D-state task
