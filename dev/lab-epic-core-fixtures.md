# Epic plan: core-fixture lab runs (kernel-written cores, PIE specimens, SI_KERNEL)

**DRAFT - not executable. Execution requires the human's approval of this plan and of the `sources.txt` additions in section 6 (ADR 0014 decision 7).** Task N14-E, lane N14-E. Nothing was run; no lab, network, card, scenario or sources file was touched. Source: `dev/decisions.md` entry 7 (answered by ADR 0014: lab runs replace the person's run).

## 1. Scope and scenarios

Every card hedges "kernel-written core: not checked" because all earlier cores were made by gdb `generate-core-file`. Three scenarios close that. Each makes its fixture inside the guest by crashing an own specimen with `kernel.core_pattern` set to a plain file, so the core is written by the family's own kernel (`fixture = "natural"`). The cards are named here only as scenario targets; the expected values are the ones the cards claim, and a run that contradicts one is a `card disagreement`, not a tag.

| Scenario | What it is | Cards exercised (one scenario file per card id) | Expected observable of a correct run |
| - | - | - | - |
| S1 kernel-written core | a specimen dies of SIGSEGV; the kernel writes `/var/tmp/lab.core` | elf-headers-and-notes-with-readelf (`readelf -h`, `readelf -n <CORE>`), siginfo-si-code-names-and-values (`gdb -batch -ex 'p $_siginfo'`) | header Type `CORE`; notes list `NT_PRSTATUS`, `NT_SIGINFO`, `NT_FILE`; `NT_FILE` prints a `Page size:` field (the value is recorded; a gdb-made core said 1); `$_siginfo` prints `si_signo = 11` |
| S2 PIE specimen | the same crash in a position-independent executable, plus a non-PIE twin | pie-address-to-file-offset-in-a-core (all 5 rows), elf-headers-and-notes-with-readelf (`-h`, `-l -W` on `<BIN>`) | PIE: Type `DYN`, first `LOAD` VirtAddr 0; mapping table shows `<BIN>` at a base above the non-PIE address; `addr2line -f -e <BIN> <FADDR>` prints the crashing function; twin: Type `EXEC`, no subtraction needed |
| S3 SI_KERNEL | specimens that fault without a memory address: `hlt`, a non-canonical pointer, `int3` | siginfo-si-code-names-and-values, x86-fault-to-signal-and-si-code, faulting-instruction-to-fault-address (3 gdb rows) | `hlt` and non-canonical: SIGSEGV, `si_code = 128`, `si_addr = 0x0`; `int3`: SIGTRAP, 128; a NULL store as control: `si_code = 1`, `si_addr` = the field offset |

Stretch row (optional, S1): x86-64-syscall-registers-at-a-crash, process blocked in `read`, killed by a core-dumping signal; the card's `rax -512` was seen only in a gdb-made core. It is in only if the human wants it.

Not covered: `gdb>` session rows (v1 has no session rows), the "why 128" question (a lab run shows the value, never the reason), hardware faults.

## 2. Matrix

Releases from `dev/GLOSSARY.md` (Supported release). 8 releases times 3 scenarios is 24 cells; 12 can run on a listed image, 12 are blocked (no image row). One release per family is the minimum for `lab` (`dev/lab.md` 7a), so the 12 runnable cells are enough.

| Release | Image row in sources.txt | S1 | S2 | S3 |
| - | - | - | - | - |
| rhel8 | none | blocked | blocked | blocked |
| rhel9 | alma9-genericcloud (stand-in, recorded in the result) | run | run | run |
| rhel10 | none | blocked | blocked | blocked |
| sles15sp6 | none | blocked | blocked | blocked |
| sles15sp7 | sles15sp7-lg | run | run | run |
| sles16 | sles16-lg | run | run | run |
| debian12 | none | blocked | blocked | blocked |
| debian13 | debian13-genericcloud | run | run | run |

Ubuntu 22.04 and 24.04 (sub-label of `debian`) have no image row: not covered by this epic.

Per-cell notes for the runnable cells (nothing is stated as universal; every value is read from the run):
- S1: the guest kernel writes the core on all four. rhel9 runs on AlmaLinux, so its kernel is the stand-in's; a RHEL-only kernel difference cannot show.
- S2: the `readelf -h` label for a PIE depends on the binutils version (the card says other versions' labels are not checked). The check accepts `Type: +DYN`; the label text is recorded, not asserted. The ASLR base is random, so no check names a base value.
- S3: the cards cite kernel sources only at base tags (v4.18 to v6.12, distros backport). The result records the guest kernel; a different code on one release is a finding to report, not to hide.
- S3 `int3` and the SIGTRAP code are "seen" on one host in the card; they count only if the first run reproduces them.

## 3. Environment (ADR 0014 decision 6, `dev/lab.md` section 1)

| Scenario | Kind | Rule applied |
| - | - | - |
| S1, S2, S3 | VM, all rows, `kernel_dependent = true` | the core is written by the guest kernel and depends on `core_pattern`, signal delivery and ASLR; the fixture step (`sysctl -w`, a crash) changes state, so a VM is mandatory. A container would read a core made by the workstation's kernel, which is the wrong evidence |

- Container rows: none. `debian13-container` and `alma9-container` stay unused.
- Rows are `changes_state = false`, like the cards' `risk: read-only`; the state change lives in `pre`, as in the existing `coredumpctl-find-and-extract-a-core` scenario. The VM is destroyed after the scenario.
- Network: `setup` for packages (phase 1), then `restrict=on` (phase 2). Compiling and crashing the specimens happens in phase 2 inside `pre`; `setup` has no network and is never tagged.
- The tool runs one VM at a time, so the two SLES bases (copies of the registered one) are never up together.

## 4. Fixture and specimens

- `pre` writes a small C file with `printf`, builds it, then `sysctl -w kernel.core_pattern=/var/tmp/lab.core`, `kernel.core_uses_pid=0` (so `<CORE>` is a static path), and `bash -c 'ulimit -c unlimited; <specimen>; true'` (the trailing `true` because the crasher exits non-zero, as in the precedent).
- Specimens, all my own wording: PIE crash (a store through a NULL struct pointer in `set_field`, built `-g -O0` with explicit PIE flags), the same built non-PIE, `hlt`, a non-canonical pointer read through a named register (so `<REG>` is static), `int3`.
- Compile flags are confirmed against `gcc --help` in the guest during the exploration run (section 5), not recalled.
- Placeholders are static (a known gap, see `dev/lab/scenarios/process-core/coredumpctl-find-and-extract-a-core.toml`). So `<FADDR>` of S2 is a per-target value taken from `nm` in the exploration run; if a floating image drifts, the check fails visibly and no tag is written. A dynamic-placeholder feature is out of scope.

## 5. Lab-record flow (the agent types no tag; ADR 0014 decisions 1 to 4)

1. Medium-tier workers author the scenario TOML files (`dev/lab/scenarios/<topic>/<card-id>.toml`, folder = the card's topic) and a reviewer checks them. Commands are copied from the card cells.
2. Exploration (after approval): `tools/lab run SCENARIO...` without `--apply`, rows with `exit_code` checks only. Rows report `no output check`, tags stay, result files record the excerpts. A person or reviewer reads the excerpts and the guest kernel and image digest.
3. Final checks are then written into the TOML, anchored on what the card claims (for example `field` with `si_code = (?P<v>-?[0-9]+)` and `equals = "128"`; `regex` for `NT_SIGINFO`, `Type: +CORE`, `set_field`). Each row needs one positive check or it earns no tag (guard).
4. Real run: `tools/lab doctor`, `tools/lab fetch --all-approved` (https and `podman pull` only for approved rows), then `tools/lab run <scenarios> --apply`. Per row the tool classifies it (kind `vm`), boots the overlay, installs the approved packages, shuts down and reboots with `restrict=on`, runs `setup`, `pre` and the card's own command text, evaluates the checks and the guard, and writes `dev/lab/results/<run-id>.json` (guest kernel, image digest, `stand_in`, firmware, excerpt, fingerprint).
5. `apply` (called by `--apply`, only for rows with a result written in this run) writes `lab` in the Verified cell and the run ids in `lab_record`, recomputes `verified`, and leaves `updated` alone. An `all` row gets `lab` only when rhel, sles and debian each have a passing run; otherwise the row stays and a later reviewed text edit may split it into family rows (ADR amendment 2026-12-05).
6. `tools/lab verify` and `tools/validate.py` re-check offline. A row whose command text later changes drops to `unverified` (`apply --refresh`).
7. A run that contradicts a card claim (a `card disagreement`) is not a tag. It leads to a text fix through the review gate with a `dev/AUDIT.md` entry. Removing a "kernel-written core: not checked" hedge is such a text edit and is not part of tag writing.

## 6. sources.txt additions needed (the human decides; nothing is invented here)

Everything below is absent from `dev/lab/sources.txt` today. Package names are recalled, not checked.

| Item | Family | Needed for | Effect if not added |
| - | - | - | - |
| `package gdb` for sles | sles | every gdb row (S1 `$_siginfo`, S2 mapping table, S3 all) on sles15sp7 and sles16 | gdb rows cannot earn `lab` on sles; readelf rows (binutils is listed) can still run |
| `package elfutils` (provides `eu-unstrip`) for debian, rhel and sles | all three | the S2 row `eu-unstrip -n --core <CORE>` | that one row has no family coverage; the other four S2 rows run |
| `package glibc-devel` for rhel and sles | rhel, sles | only if the `gcc` package does not pull in the C library headers (unchecked) | setup fails on `#include`; first exploration run tells |
| image rows for rhel8, rhel10, sles15sp6, debian12 (and ubuntu2204, ubuntu2404) | all | the 12 blocked cells and release-specific findings | none for tags: one release per family suffices |

Listed and used as they stand: `debian13-genericcloud` with `gcc`, `libc6-dev`, `gdb`, `binutils`; `alma9-genericcloud` with `gcc`, `gdb`, `binutils`; `sles15sp7-lg` and `sles16-lg` with `gcc`, `binutils` (`-lg`, because the gcc toolchain does not fit the small SLES base). Not used: `systemd-coredump` (it would replace the file `core_pattern` the plan sets), `strace`, `valgrind`, `psmisc`, `libasan`.

## 7. Risks and open points

- A check can pass for the wrong reason; the exploration step (section 5) exists to anchor each pattern on seen output.
- Floating images (`latest`) can change the toolchain between runs; the digest is in each result.
- Stand-in: rhel9 results say AlmaLinux; they never count for another release.
- SLES gcc and gdb may sit in an add-on module of the registered base: unknown until the first run.
- Per-scenario cap is 30 minutes; the rows do no snapshot cycles, so boots dominate. Measured in the exploration run.
