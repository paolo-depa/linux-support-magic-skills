---
id: log-initramfs-and-early-boot
title: Reading initramfs and early-boot lines when the real root is not reached
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [journalctl, dracut]
artifacts: [kernel-log, sosreport, supportconfig]
symptoms: [dracut emergency shell, no root device found, switch-root failed, initramfs did not find root, early boot messages missing from journal]
verified: unverified
risk: read-only
updated: 2026-12-01
---

# Reading initramfs and early-boot lines when the real root is not reached

## Summary
When the initramfs cannot find or mount the real root, the boot never reaches the persistent journal on that root, so the journal may hold little or nothing of it. Read the earliest entries that survive and, after a dracut emergency shell, the report dracut writes. A failed `switch_root` means the real root was not handed over.

## Details
- The initramfs runs before the real root is mounted, so its messages may be only on the console and in the kernel ring buffer.
- if a dracut initramfs drops you to its emergency shell -> `/run/initramfs/rdsosreport.txt` is created and holds logs and tool output; save it before rebooting and read it instead of the persistent journal (dracut(8), host man page).
- `switch_root` makes the new root the root filesystem and starts init; it exits 1 on failure and never returns on success, and fails when the new root is not a mount point (switch_root(8)).
- `<BOOT>` is a boot offset; `-1` after a reboot from the failed boot. if the journal has entries from it -> read the earliest ones; earlier messages may be absent.
- Output wording of dracut, and the log path of initramfs-tools, are not checked.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `journalctl --boot=<BOOT> -o short-monotonic --no-pager` | unverified |
| all | `journalctl --boot=<BOOT> -k --no-pager` | unverified |

## Pitfalls
- journald logs to memory first and is flushed to disk later in boot (systemd-journald.service(8)), so a boot that stops earlier may leave nothing on disk; capture the console or the dracut report. Whether journald ran inside a given initramfs: not checked.

## Related
- log-emergency-and-rescue-entry: failure after the real root is mounted
- log-boot-ids-and-merging-timelines: naming the right boot
