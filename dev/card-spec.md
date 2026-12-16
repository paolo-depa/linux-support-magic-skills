# Card specification (T010, vocabulary from ADR 0005)

A card is one self-contained topic for retrieval. It must make sense when returned alone, without its neighbours. Decisions behind it: `adr/0004-rag-corpus-of-cards.md` and `adr/0005-deck-vocabulary.md`.

## Location and identity

`deck/cards/<topic>/<id>.md`. `id` is a slug, equals the file name, and is permanent (deprecate, never rename or reuse). Topics (folder names) say what data the card works on:

| Topic | The card works on |
| - | - |
| `vmcore` | kernel crash dumps, vmcoreinfo, crash and drgn sessions |
| `kernel-log` | oops, panic, taint, hung-task and lockup evidence in logs |
| `system-log` | log sources, timestamps, filtering, service, boot and auth lines, noise |
| `process-core` | user-space core files and the process that died |
| `binary-analysis` | ELF, DWARF, disassembly, reverse engineering of binaries |
| `debug-artifacts` | building or fetching vmlinux, debuginfo, debug kernels |
| `support-bundles` | sosreport, supportconfig and other collected evidence |
| `performance` | performance counters, sysstat archives, tracing and benchmark output |
| `live-system` | live /proc state and stuck-process evidence |
| `packages` | package manager state, RPM database, solver conflicts, locks and livepatch state |
| `time-dns-tls` | clock sync, name resolution, TLS and crypto-policy probes |
| `ha-cluster` | high-availability cluster state: corosync membership and quorum, Pacemaker fencing, SBD and DLM evidence |
| `hardware` | hardware state and telemetry on a live host: storage device health, PCI and fabric device state, GPU, BMC and enclosure evidence |

## Front matter

Restricted YAML: `key: value`, inline lists `[a, b]`, no nesting, no commas inside a list item.

| Key | Rule |
| - | - |
| `id` | slug, equals file name |
| `title` | one line, up to 80 characters, names the topic precisely |
| `topic` | one of the folder names above, equals the folder |
| `type` | `concept`, `howto`, `reference`, `pitfall` or `decode` |
| `families` | subset of `[rhel, sles, debian]`, or `[all]` when the content is family-neutral |
| `releases` | subset of `rhel8 rhel9 rhel10 sles15sp6 sles15sp7 sles16 debian12 debian13 ubuntu2204 ubuntu2404`, or `[all]` |
| `arch` | `[x86_64]` for now |
| `tools` | lowercase tool names used or explained, for filtering |
| `tool` | optional; one lowercase tool name that must be one of the card's `tools`; declares the subject tool the card teaches |
| `artifacts` | what the card works on: `vmcore`, `core`, `vmlinux`, `debuginfo`, `kernel-log` (kernel ring buffer text such as dmesg), `log` (journals, rsyslog output and other plain-text log files), `live` (output of commands run on a live host), `binary`, `sosreport`, `supportconfig`, `source`, `build` |
| `symptoms` | 2 to 6 short phrases: the words a user would type or paste (error strings, log lines, a question in shorthand) |
| `verified` | lowest command tag over the card's subject rows (the rows not led by a different tool), or all rows when no `tool` is declared; `none` when no command rows |
| `risk` | highest risk of any command: `read-only`, `intrusive`, `disruptive` |
| `updated` | `YYYY-MM-DD` |
| `sources` | optional list of URLs |
| `lab_record` | optional; written only by `tools/lab` (or by a person with a recorded run); holds the run id(s) of the lab run(s) whose result file is under `dev/lab/results/`; required when any command is tagged `lab`; the encoding for several rows is defined in `dev/lab.md` |

## Body

H1 equal to the title, then these H2 sections in this order. `Summary` and `Details` are required; the others only when they have content.

1. `## Summary`: 2 to 3 sentences that stand alone: what it is and when it matters.
2. `## Details`: facts and reasoning as short lines. Interpretation uses `- if <observation> -> <meaning or action>`.
3. `## Commands`: one table `| Family | Command | Verified |`. Family is `all`, `rhel`, `sles`, `debian`, `ubuntu`, or a release such as `rhel9`. Use one `all` row when identical everywhere; otherwise cover rhel, sles and debian, or write `n/a: <reason>` in the Command cell. A step that changes state is preceded by a line `CONFIRM WITH HUMAN: <impact>`.
4. `## Pitfalls`: version and family traps, one bullet each (the card's rulings).
5. `## Related`: lines `- <card-id>: <why>`; ids must exist.

## Rules

- Size: 120 to 700 tokens (about 420 to 2,450 characters), measured on the whole file including front matter, so a long `sources` list counts. Over 700 is an error; there is no size warning. Split instead of trimming meaning.
- Self-contained: no "above", "below" or "as before". Define each `<PLACEHOLDER>` where first used. State the release or family wherever it matters.
- No pipe character inside a table cell; use several rows. No ASCII art. Plain Markdown.
- Original wording; vendor catalogs paraphrased, never copied as tables.
- Commands are real and complete. A tag `man` is set only by `tools/check-man` or a reviewer who checked the man page; never guessed.
- Facts that differ by kernel version or family go in `Pitfalls` or as per-release rows, never stated as universal.

## The index (T012)

`deck/index.jsonl` holds one **record** per card, never split (cards are under 700 tokens), sorted by `id`, LF endings, no timestamps. Fields: `id`, `text`, `meta`, `tokens`, `hash`.
- `text` is a context header line, a `Symptoms:` line, then the body: `[<topic> | <type> | <families> | <releases> | <tools>] <title>`, a newline, `Symptoms: <phrase>, <phrase>, ...` and a newline, then the body without front matter. The symptoms are in the text on purpose: a user pastes a log line, and the symptoms are the closest match to it. A card without symptoms has no `Symptoms:` line.
- `meta` is the full front matter as a JSON object.
- `tokens` uses the same estimate as the validator (characters divided by 3.5, rounded up).
- `hash` is the SHA-256 of `text`. Rerunning without card changes must give byte-identical output.

## Eval set (T013)

`deck/eval/questions.jsonl`, one object per line: `q` (question as an engineer would ask, or a raw log excerpt), `expect` (card ids that must be retrieved), `k` (default 3), `topic`, and an optional `class` (`prose` by default, `log` for a pasted excerpt). Metric: recall@k over `expect`, reported per topic and per class. Baseline retriever: BM25 over `text` using only the standard library.

Log excerpts are normalised before scoring: timestamps, monotonic stamps, syslog and ISO dates, host prefixes, `kernel:` and numbers or addresses are removed. A pasted line and a card therefore meet on words, not on a host name or an address.

## Validator rules (T011)

Errors: missing or unknown front matter keys; `id` not equal to file name or not a slug; `topic` not equal to folder; bad enum values; tokens outside 120 to 700; missing `Summary` or `Details`; sections out of order; Commands table malformed, a pipe inside a cell, unknown family, missing or unknown tag; `tool` not in `tools` or present with no command rows; `verified` not equal to the lowest tag over the subject rows (all rows when no `tool` is declared; `unverified` when `tool: T` and no row is led by `T`; `none` when no command rows); `risk` lower than the commands imply (a `CONFIRM WITH HUMAN:` line means not `read-only`); `lab` tag without `lab_record`; a `lab` row whose run id has no result file, or whose command fingerprint no longer matches (added by ADR 0014, implemented in task LB2-1); Related id that does not exist; duplicate ids.
Warnings: no `symptoms`; a family row repeats the command of an `all` row; a placeholder used in `Commands` before it is defined; a row tagged `man` that names a path or a session; a state-changing command with no `CONFIRM WITH HUMAN:` line above it.

## Seeded defects for the T011 test (each must fail)

Token count over 700; pipe in a table cell; `verified: man` while a row is `unverified`; `tool` not in `tools`; Related link to a missing card; `topic` not matching the folder.

## Worked cards

### 1. Pitfall

```markdown
---
id: dump-file-name-by-family
title: The crash dump file has a different name on Debian and Ubuntu
topic: vmcore
type: pitfall
families: [rhel, sles, debian]
releases: [all]
arch: [x86_64]
tools: [kdump-tools, kexec-tools]
artifacts: [vmcore]
symptoms: [no vmcore file in /var/crash, dump.202, vmcore not found]
verified: none
risk: read-only
updated: 2026-11-30
---

# The crash dump file has a different name on Debian and Ubuntu

## Summary
After a kernel panic captured by kdump, the dump file is not always called `vmcore`. Searching for that name on Debian or Ubuntu finds nothing and suggests, wrongly, that no dump was written.

## Details
- if the host is RHEL or SLES -> the dump is a file named `vmcore` inside a timestamped folder under `/var/crash`.
- if the host is Debian or Ubuntu (package kdump-tools) -> the dump is `dump.<TS>` next to `dmesg.<TS>` inside `/var/crash/<TS>`; the name of an incomplete-save marker file is not checked.
- if SLES -> the folder also holds `dmesg` and a `README.txt` (checked on SLES 15 SP6; SLES 16 not checked).

## Pitfalls
- Tools that expect the name `vmcore` still accept a `dump.<TS>` file when given its path.
```

### 2. How-to with commands

```markdown
---
id: read-kernel-release-from-vmcore
title: Read the kernel release and build-id from a vmcore
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash]
artifacts: [vmcore, vmlinux, debuginfo]
symptoms: [which kernel produced this vmcore, crash says namelist mismatch]
verified: man
risk: read-only
updated: 2026-11-30
---

# Read the kernel release and build-id from a vmcore

## Summary
Before opening a vmcore, find which kernel produced it. The debug symbols must match that exact kernel, and crash can print the release and build-id from the dump header without opening a session.

## Details
- `<VMCORE>` is the path of the dump file.
- if the release string differs from `<KVER>` of the debug package -> the symbols do not match; an equal release alone does not prove the same build, so compare the build-id too.
- if `--build-id` fails -> the crash build is older than 9.0.2 or the kernel is older than 5.9; compare release strings.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash --osrelease <VMCORE>` | man |
| all | `crash --build-id <VMCORE>` | man |

## Related
- dump-file-name-by-family: finding the dump file
```

### 3. Decode

```markdown
---
id: hung-task-report-fields
title: Reading a kernel hung-task report
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [dmesg, journalctl]
artifacts: [kernel-log]
symptoms: [blocked for more than 120 seconds, INFO task blocked, khungtaskd]
verified: man
risk: read-only
updated: 2026-11-30
---

# Reading a kernel hung-task report

## Summary
The kernel's hung-task detector logs `INFO: task <comm>:<pid> blocked for more than <N> seconds` for a task stuck in uninterruptible sleep. The report names the task, the wait time and the kernel stack where it sleeps.

## Details
- if several reports show the same top stack frames -> the tasks wait on one shared resource; name it from those frames.
- if reports stop while tasks stay in D state -> the warning budget is spent (`kernel.hung_task_warnings`).
- if a `sysctl` key under `kernel.hung_task_` is unknown -> that knob is not in this kernel.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "blocked for more than"` | man |

## Pitfalls
- Newer hung-task knobs documented upstream may be absent on older distro kernels; test each on the host.
```
