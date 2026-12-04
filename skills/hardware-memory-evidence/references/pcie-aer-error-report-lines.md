---
id: pcie-aer-error-report-lines
title: Read a PCIe AER error report and its DPC containment lines
topic: kernel-log
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [lspci, journalctl]
artifacts: [kernel-log]
symptoms: [PCIe Bus Error severity, error status/mask, containment event]
verified: unverified
risk: read-only
updated: 2026-12-02
---

# Read a PCIe AER error report and its DPC containment lines

## Summary
An AER report gives severity, layer, agent, status bits, then a line per set bit. Wording changed by release base.

## Details
- Texts in the cached `drivers/pci/pcie/aer.c`, all seven tags. `AER: ` is `pr_fmt` and `dev_fmt` from v5.14 (on every line: not checked); v4.18 has it in the port line only.
- `PCIe Bus Error: severity=<WORD>, type=<LAYER>, (<AGENT>)`: `<LAYER>` is Physical, Data Link or Transaction Layer; `<AGENT>` Receiver, Requester, Completer or Transmitter ID.
- `device [<VID>:<DID>] error status/mask=<STATUS>/<MASK>`, then one line per set bit `[<BIT>] <TEXT>`; an empty status gives `type=Inaccessible`.
- Words: `Corrected`, `Uncorrected (Non-Fatal)`, `Uncorrected (Fatal)` at v4.18 to v6.4; `Correctable`, `Uncorrectable (Non-Fatal)`, `Uncorrectable (Fatal)` at v6.8 and v6.12.
- Bit names: `Receiver Error` and `Bad TLP` at v4.18 against `RxErr` and `BadTLP` at v5.14 to v6.12; bit 5 is `Surprise Down Error` at v4.18 and `SDES` at v5.14 to v6.12.
- Port line: `[Multiple ]<WORD> error received: <PCIADDR>` at v4.18 to v6.4, `error message received from ...` at v6.8, v6.12; `<PCIADDR>` is `domain:bus:device.function`.
- DPC: `containment event, status:<HEX> source:<HEX>`, then `<REASON> detected`; v4.18 says `DPC containment event` and adds `remove downstream devices`; v5.14 to v6.12 use `DPC: ` as `dev_fmt`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `lspci -s <PCIADDR> -vvv` | unverified |
| all | `journalctl -k -g "PCIe Bus Error"` | unverified |

## Pitfalls
- A change lies between v4.18 and v5.14 (names, `AER: `, DPC) or v6.4 and v6.8 (words, port line); neither point is provable; backports not checked. `Uncorrected` misses v6.8 and later, `BadTLP` misses v4.18.
- The line names a bit, not a cause.
- Link resets and device disable change state: outside this card.

## Related
- nvme-timeout-and-reset-lines: the device that went silent after a link error
- mce-and-apei-ghes-hardware-error-lines: firmware that forwards a PCIe record
