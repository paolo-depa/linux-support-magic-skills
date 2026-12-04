---
status: accepted
approved: 2026-12-04 (human decision at the E13 survey gate)
amends: 0005
---
# Topic `hardware`

The topic list is fixed by ADR 0005 and extended by ADR 0007, 0009, 0011 and 0012. A new topic needs a human decision recorded here. The E13 surveys (`dev/e13a-fact-survey.md` decision D1, `dev/e13b-fact-survey.md` decision D2) found that no topic names hardware state and device telemetry read on a live host, and that `live-system` and `performance` fit such cards only loosely. The human decided on 2026-12-04 to add one topic and keep `live-system` as it is.

## Decisions

1. **Topic `hardware`.** Add it to the topics of ADR 0005. Folder `deck/cards/hardware/`. Card spec wording: "hardware state and telemetry on a live host: storage device health, PCI and fabric device state, GPU, BMC and enclosure evidence".
2. **Ten cards are planned in it:**
   - PCI class lookup for GPU, CXL and InfiniBand adapters with `lspci`;
   - InfiniBand port state with `ibstat` and `sminfo`;
   - InfiniBand port counters with `perfquery` and `ibqueryerrors`;
   - RoCE pause and PFC counters with `dcb`, `ethtool` and `rdma`;
   - `smartctl` ATA attribute table columns;
   - `smartctl` first-pass health flags and exit status bits;
   - `smartctl` SCSI and SAS health source and defect log;
   - `nvme` SMART log, critical warning and command names;
   - `sg_ses` read pages for enclosure state;
   - `sg_ses` ident and fault LED requests.
   The topic of the cards that the surveys postponed (NVIDIA Xid, GPU ECC and page retirement, DCGM health, IOMMU groups and VFIO, BMC and SEL) is decided at their own survey gate.
3. **Nothing else moves.** No existing card moves and no card id changes. The line-decode cards for MCE, EDAC, PCIe AER, IOMMU faults and NVMe timeouts stay in `kernel-log`. `live-system` keeps its original meaning and wording.
4. **Where the change is made, by separate tasks:** the topic list in `tools/_lib.py`, the artifact default of the topic in `tools/convert`, the topic row of `dev/card-spec.md`, the tests that list topics (`tools/test_validate.py`) and the topic list in `README.md`. This record changes none of them.

## Considered options

- **Use `live-system` for the telemetry cards and `performance` for the counter cards.** Rejected by the human: the wording of `live-system` is live `/proc` state and stuck-process evidence, and ADR 0011 and 0012 kept it unchanged.
- **Write no hardware telemetry cards.** Rejected by the human.
- **Name the topic `hardware-telemetry`.** Not chosen; the shorter name was approved.

## Consequences

- One more topic, and ten more cards when the E13 card tasks finish. No card exists in the folder yet.
- No existing card changes, so no per-topic recall of an existing topic changes.
- No card id, tag, section or skill changes, so nothing is deprecated.

## Note 2026-12-04

tools/convert was removed (T082); where this record names it, read the mention as history. The topic list now lives in tools/_lib.py, dev/card-spec.md and README.md.
