---
id: scsi-command-failure-and-sense-lines
title: Read the SCSI failed-result, sense and timeout lines for a disk
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [FAILED Result: hostbyte=DID_ERROR, Sense Key : Medium Error, Add. Sense, timing out command, waited 180s, rejecting I/O to offline device]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read the SCSI failed-result, sense and timeout lines for a disk

## Summary
A failed SCSI command prints lines that share one head: the result with its host byte, the sense key, the additional sense text and the command. At v5.14 and later the driver byte is constant.

## Details
- the head `[<DEV>] tag#<TAG> ` is built in `drivers/scsi/scsi_logging.c`, the same at all seven tagged bases; the driver name and address before it are not cached.
- the word before `Result:` is the midlayer disposition (`FAILED` in `scsi_lib.c`).
- `<HB>` is a host byte name from `constants.c` (`DID_ERROR`, `DID_NO_CONNECT`, ...); meanings are not cached.
- v4.18: `Result: hostbyte=<HB> driverbyte=<DB>`, with a real driver byte such as `DRIVER_SENSE`.
- v5.14 to v6.12: `Result: hostbyte=<HB> driverbyte=DRIVER_OK cmd_age=<N>s`.
- `Sense Key : <KEY> [current]` or `[deferred]`, plus `[descriptor]` when the response code is 0x72 or higher.
- `Add. Sense: <TEXT>` is a separate line, text looked up by code in `constants.c`; an unlisted code prints `ASC=0x.. ASCQ=0x..` without those words.
- the lines are rate limited; sense lines need sense data.
- `timing out command, waited <N>s` (`scsi_lib.c`, all bases): the command used its retry budget, (retries + 1) times the request timeout, and is failed.
- `rejecting I/O to offline device`: the device was offline; at v5.14 and later it prints once per device.
- if no `Sense Key` line follows the result line -> no sense data existed; read the host byte.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "Result: hostbyte="` | unverified |

## Pitfalls
- A check on `driverbyte=` proves nothing at v5.14 and later: it prints `DRIVER_OK` for a failed command. `cmd_age` is absent at v4.18; the change point between v4.18 and v5.14 is not checked.
- Base tags are evidence only; distros backport.

## Related
- block-io-error-line-fields: the block-layer line
- nvme-timeout-and-reset-lines: the same failure on NVMe
