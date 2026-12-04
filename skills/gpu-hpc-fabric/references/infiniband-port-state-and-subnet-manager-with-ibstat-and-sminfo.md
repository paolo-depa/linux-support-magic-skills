---
id: infiniband-port-state-and-subnet-manager-with-ibstat-and-sminfo
title: InfiniBand port state and Subnet Manager with ibstat and sminfo
topic: hardware
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [ibstat, sminfo]
artifacts: [live]
symptoms: [ibstat Armed, sminfo LID]
verified: unverified
risk: read-only
updated: 2026-12-04
---

# InfiniBand port state and Subnet Manager with ibstat and sminfo

## Summary
`ibstat` shows a port's state, physical state and Subnet Manager LID; `sminfo` queries that Subnet Manager. Host pages cover both.

## Details
- `<CA>` (adapter from `ibstat -l`), `<PORT>` (port number), `<LID>` (lid of the Subnet Manager to query, a number; `sm_lid` in the sminfo synopsis).
- `ibstat -l` lists devices, `-p` the port list, `<CA> <PORT>` one port, `-s` header only (master; version not checked).
- Port labels (master; Effective speed only if the speed query works): Port, State, Physical state, Rate, Effective speed, Base lid, LMC, SM lid, Capability mask, Port GUID, Link layer, no width. Host page adds LID, SMLID, link width; version not checked.
- State words (master): Down, Initializing, Armed, Active.
- Physical words (master): No state change, Sleep, Polling, Disabled, PortConfigurationTraining, LinkUp, LinkErrorRecovery, PhyTest.
- `sminfo` queries the SM in the local port info or at `<LID>`; with no `-C` or `-P` the library picks the first ACTIVE port, else the first UP port; `-C`, `-P` choose device, port.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `ibstat -l` | unverified |
| all | `ibstat -p` | unverified |
| all | `ibstat <CA> <PORT>` | unverified |
| all | `ibstat -s <CA>` | unverified |
| all | `sminfo` | unverified |
| all | `sminfo <LID>` | unverified |

## Pitfalls
- `sminfo -s`, `-p`, `-a` set a Subnet Manager's state, priority and activity count; the page says any use beyond a query may malfunction it.
- Upstream master `ibstat.c`; no page calls the tools non-invasive; tools absent here; per-family packages and kernels not checked.

## Related
- pcie-aer-error-report-lines: a link that does not come up can have a PCIe side
- infiniband-port-counters-with-perfquery-and-ibqueryerrors: counters of the same ports
