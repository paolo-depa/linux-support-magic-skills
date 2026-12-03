---
id: nvme-timeout-and-reset-lines
title: Read NVMe command-timeout, abort and controller-reset lines
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl]
artifacts: [kernel-log]
symptoms: [nvme timeout aborting, nvme timeout reset controller, controller is down; will reset, Abort status, completion polled]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Read NVMe command-timeout, abort and controller-reset lines

## Summary
When a command does not complete, the NVMe PCIe driver logs a line naming the request, its queue and the action: abort, reset or disable. The fields changed twice between the release bases.

## Details
- the controller name prefixes each line; texts are in `drivers/nvme/host/pci.c`.
- v4.18, v5.14, v5.15: `I/O <REQ> QID <QID> timeout, aborting`; the same head with `reset controller` or `disable controller`.
- v6.1 and v6.4: the aborting line adds `(<OPNAME>)` after `<REQ>`; reset and disable stay short.
- v6.8 and v6.12: `I/O tag <T> (<CID>) opcode 0x<OP> (<OPNAME>) QID <QID> timeout, aborting req_op:<NAME>(<N>) size:<N>`; reset has the same head up to `QID`; disable has no opcode words.
- `timeout, completion polled`: a poll found the command already done.
- `Abort status: 0x<STATUS>`: how an abort ended.
- `controller is down; will reset: CSTS=0x<CSTS>, PCI_STATUS=0x<STATUS>` (all bases) is printed before any abort when CSTS shows a fatal status or a subsystem reset (v6.12 code); a failed config read prints `PCI_STATUS read failed`.
- at v6.1 and later, `Does your device have a faulty power saving mode enabled?` follows when the CSTS read gave all ones.
- if the line says `aborting` -> an abort command was sent for that request.
- if the line says `reset controller` -> that request was already aborted once and not returned, or it is on queue 0.
- if the line says `disable controller` -> the controller was connecting or being deleted.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl -k -g "timeout, aborting"` | unverified |
| all | `journalctl -k -g "controller is down; will reset"` | unverified |

## Pitfalls
- A filter on `I/O <N> QID` misses v6.8 and later, which read `I/O tag`.
- Base tags are evidence only; distros backport. NVMe fabrics text is not covered.

## Related
- block-io-error-line-fields: the block-layer line
- scsi-command-failure-and-sense-lines: the SCSI lines
