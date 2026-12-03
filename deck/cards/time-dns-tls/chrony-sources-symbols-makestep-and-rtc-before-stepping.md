---
id: chrony-sources-symbols-makestep-and-rtc-before-stepping
title: chronyc sources symbols before stepping the clock
topic: time-dns-tls
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [chronyc, hwclock, timedatectl]
artifacts: [kernel-log]
symptoms: [chronyc sources shows ?, reach column 0, chronyc makestep]
verified: unverified
risk: intrusive
updated: 2026-12-02
---

# chronyc sources symbols before stepping the clock

## Summary
`chronyc sources -v` names each time source and its state. Record it with `chronyc tracking` before `makestep` or `hwclock --systohc`.

## Details
- Sources: chronyc(1), hwclock(8), timedatectl(1).
- `M`: `^` server, `=` peer, `#` local reference clock.
- `S`: `*` best selected, `+` other selected, `-` selectable, `x` falseticker, `~` too variable, `?` not selectable.
- `Stratum` counts steps from a reference clock (1 = a locally attached one), `Poll` log2 of the poll interval in seconds, `Reach` an octal register shifted each poll (`377` = a reply at all of the last eight polls).
- `chronyc -n` skips reverse lookups and slow DNS.
- Changing commands need the Unix socket; over the network they answer `Not authorised`.
- `makestep` without arguments cancels the slew and jumps at once; the page warns that software can be seriously affected.
- `hwclock --systohc` sets the hardware clock from the system clock and updates the timestamps in `/etc/adjtime`.
- systemd-timesyncd implements SNTP only; `timedatectl timesync-status` shows its status; family not checked.

## Commands

CONFIRM WITH HUMAN: `makestep` jumps the clock and `--systohc` overwrites the hardware clock; record tracking first.

| Family | Command | Verified |
| - | - | - |
| all | `chronyc tracking` | unverified |
| all | `chronyc sources -v` | unverified |
| all | `chronyc makestep` | unverified |
| all | `hwclock --systohc` | unverified |

## Pitfalls
- The margin of error is the number after `+/-` in `Last sample`, not the stratum.
- `hwclock --systohc` copies the system clock into the hardware clock; run it only once the system clock is the one to keep.
- Default time service per family: not checked.

## Related
- log-clock-jumps-and-time-source: the first read of a clock jump
