---
id: corosync-token-loss-and-node-eviction-evidence
title: Corosync token loss log lines
topic: ha-cluster
type: decode
families: [all]
releases: [all]
arch: [x86_64]
tools: [corosync-cfgtool, corosync-cmapctl]
artifacts: [log]
symptoms: [token not received, FAILED TO RECEIVE, node eviction]
verified: unverified
risk: read-only
updated: 2026-12-03
---

# Corosync token loss log lines

## Summary
A node that misses the Totem token within the token timeout is declared failed and the membership reforms. The log lines separate a real loss from a warning.

## Details
- `token`: ms until a missing token is a loss; upstream main default 3000.
- `token_warning`: percent of `token` between warnings; default 75, 0 off.
- `token_coefficient`: with 3+ nodelist nodes the timeout is `token` + (nodes - 2) * this; default 650.
- `consensus`: default 1.2 * `token`.
- `totem.fail_recv_const` (not in the cached man): default 2500; FAILED TO RECEIVE when the aru count exceeds it.
- `runtime.config.totem.token`: real timeout.
- notice `Token has not been received in N ms`: warning, token late not lost.
- notice `A processor failed, forming new configuration: token timed out (N ms) ...`: token lost.
- notice `A new membership (ring id) was formed. Members ...`: reformed.
- error `FAILED TO RECEIVE`.
- debug `The token was lost in the OPERATIONAL state.`: off by default.
- Logs default to syslog and stderr.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `corosync-cfgtool -s` | unverified |
| all | `corosync-cfgtool -n` | unverified |
| all | `corosync-cmapctl runtime.config.totem.token` | unverified |

## Pitfalls
- Only upstream main text and code are local; family defaults not checked.
- No local journal excerpt; lines come from source strings.
- `corosync-cfgtool -R` reloads every node; applying changes is unchecked.

## Related
- log-sources-journald-and-rsyslog: corosync log sources
- corosync-votequorum-two-node-wait-for-all-and-quorum-status: quorum status after members reform
- log-first-error-versus-cascade: first error before the cascade
