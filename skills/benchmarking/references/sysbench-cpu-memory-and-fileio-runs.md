---
id: sysbench-cpu-memory-and-fileio-runs
title: Run sysbench CPU, memory and file I/O tests
topic: performance
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [sysbench]
artifacts: [kernel-log]
symptoms: [run a short sysbench cpu test, what does sysbench fileio prepare write, sysbench default threads and time]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# Run sysbench CPU, memory and file I/O tests

## Summary
sysbench runs a test with `run`; the cpu test prints `events per second` and `total time`. On this host the tests are fileio, cpu, memory, threads and mutex.

## Details
- `<N>` threads or seconds, `<SIZE>` a size.
- this host (sysbench 1.0.20) has no man page: defaults come from `sysbench --help` and each test's `help` command; other versions not checked.
- general `--threads=1`, `--time=10` s, `--events=0`.
- cpu `--cpu-max-prime=10000`; memory `--memory-block-size=1K`, `--memory-total-size=100G`, `--memory-oper=write`, `--memory-access-mode=seq`.
- fileio `--file-num=128`, `--file-block-size=16384`, `--file-total-size=2G`, `--file-test-mode` from `seqwr` `seqrewr` `seqrd` `rndrd` `rndwr` `rndrw`.
- help lists the commands `prepare`, `run`, `cleanup`, `help` and describes none; fileio help calls `--file-num` the number of files to create and `--file-total-size` their total size. What `prepare` writes, what `cleanup` removes and in which directory: not checked.
- evidence: one host (openSUSE Tumbleweed); other families, releases and versions not checked.

## Commands
CONFIRM WITH HUMAN: `fileio prepare` creates files (help: default 128 files, total 2G), a fileio `run` may write to disk, and `cleanup` may delete them; the directory is not checked.

| Family | Command | Verified |
| - | - | - |
| all | `sysbench cpu --threads=<N> --time=<N> run` | unverified |
| all | `sysbench memory --threads=<N> --time=<N> run` | unverified |
| all | `sysbench fileio --file-total-size=<SIZE> prepare` | unverified |
| all | `sysbench fileio --file-test-mode=rndrw --time=<N> run` | unverified |
| all | `sysbench fileio cleanup` | unverified |

## Pitfalls
- `--time` limits total run time in seconds and `--events` limits total events; help does not say what `--events=0` does.

## Related
- benchmark-method-baseline-repeat-and-tool-limits: one change at a time
- iostat-extended-columns-and-first-report: during a fileio run
