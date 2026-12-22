# RB-6: entry 26 triage (E12 completion open items)

Read-only triage of entry 26 of `dev/decisions.md` ("E12 completion and open items", Status "recorded 2026-12-03; the open items are left open"). Tree state read on 2026-12-22: 216 cards in 13 topic folders, 25 skill folders. Nothing was edited except this log; no network, no git write command. The DH batch files (`dev/skill-map.md`, `dev/worker-brief.md`, `dev/decisions.md`, `dev/logs/DH-4.md`) were not touched.

Context that explains why the entry is stale as a whole: entry 26 was written by E12-Z (`dev/logs/E12-Z.md`) at the end of the FIRST E12 wave. Its Result line (15 cards, "T133 0", 168 cards) was true then. The SECOND wave the same day (2026-12-03) is recorded in entries 27 and 28 and `dev/logs/E12-Z2.md`: ten more cards, two skills, 178 cards. Entry 26 was never marked superseded.

## Items

### (a) the eight postponed cards (NFS ESTALE, NFSv4 grace, mountstats, five HA cluster cards)

- Item text: the eight need the approved fetch and a new survey. Origin: `dev/logs/E12-S0.md` line 48 (8 POSTPONE: T132 3, T133 5).
- Tree evidence: all eight exist and are committed.
  - NFS (T132b, commit 22a4a73): `nfs-estale-stale-file-handle-cause-and-client-evidence` (live-system), `nfsv4-grace-period-stale-clientid-and-state-recovery` (kernel-log), `nfs-mountstats-rtt-versus-execution-time-per-operation` (performance).
  - HA (T133, commit 18810d6): seven cards in `deck/cards/ha-cluster/`, which is more than the five postponed (list under "Card counts").
  - The new survey ran (`dev/e12b-fact-survey.md`, `dev/logs/E12-S2.md`), the gate answered it (entry 27), the fetch landed (see (c)), and the pass-2 review T074b/T074c covered the cards (9 fixed, 1 approved, per entry 28).
  - Entry 26's "T133 0" is stale: `dev/backlog/INDEX.md` T133 row now says "7 cards validate (written in T133 after the second survey)".
- Missing of the eight: none.
- Verdict: **closed**: the eight cards are in the deck (commit 22a4a73 for the three NFS cards, 18810d6 for the seven HA cards); entry 26's result line is stale (entry 28 holds the true second-wave counts).

### (b) T137 and T141 blocked (T137 for lack of cards, T141 belongs to E13)

- Item text: T137 blocked for lack of cards; T141 belongs to E13.
- Tree evidence:
  - T137: `skills/ha-cluster-analysis/` exists, built over the 7 dealt cards (commit 368bbec; `dev/logs/T137.md` ends `STATUS: DONE`); INDEX row T137: "built over 7 cards; `tools/validate.py` passes; review logged in T074, T074b and T076-e12, T076-e12b". The "lack of cards" premise is gone because of (a).
  - T141: `skills/gpu-hpc-fabric/` exists, built over 10 E13 cards (commit 48e639c; `dev/logs/T141.md` ends `STATUS: DONE`); INDEX row T141: "validates, `skills-ref` ok". E13 ran and closed on 2026-12-04 (entry 31).
  - `dev/logs/E12-Z2.md` already noted "T141 belongs to E13".
- Verdict: **closed**: T137 done in commit 368bbec, T141 done in commit 48e639c; neither is blocked.

### (c) the six NFS/cluster fetch groups approved for a networking session but not landed

- Item text: six groups approved but not landed.
- What the tree shows:
  - The "six groups approved" wording was an error corrected the same day: `dev/logs/E12-S0.md` line 78 says the human approved ONLY G5 items 1 to 4 and G6 items 1 to 6; G1 to G4 and G5 item 5 were never approved. The fetch manifest `dev/fetch/e12.txt` (commit eb77c86) carries that: G1 to G4 rows are `no`.
  - The approved fetch landed: `dev/cache/e12-sources/FETCHED.txt` is dated 2026-12-03 and lists 6 G5 files (mountstats, nfsiostat man pages and scripts, RFC 7530, RFC 8881) and about 52 G6 files (corosync, votequorum, pacemaker, pcs, crm, sbd, dlm man pages and sources, per-family availability pages); 58 files under `dev/cache/e12-sources/` in total (dev/cache is git-ignored by `.gitignore` line 5, so absence from git is expected). Entry 27 (archived text) says "the fetch approved for the NFS and cluster items has landed"; entry 28 (a) repeats it.
  - Exceptions recorded: the approved sanitised corosync journal excerpt (G6 item 2) never arrived, so log text is decoded from source strings (entry 27, entry 28 (a), `dev/logs/E12-S2.md` line 32). G5 items 3 and 4 have no manifest row on purpose: their kernel files live in the kernel cache (`dev/cache/kmsg-check/<tag>/`), see the header of `dev/fetch/e12.txt` (the "G5 items 3 and 4 have no manifest row" bullet in entry 29 is answered by that header).
  - The networking session therefore happened on 2026-12-03, after entry 26 was written.
- Verdict: **stale**: the fetch landed on 2026-12-03 (`dev/cache/e12-sources/FETCHED.txt`, entry 27/28 (a)); only the corosync journal excerpt is permanently missing, and the not-approved groups (G1 to G4, G5 item 5) stay not approved under entry 28 (d). Nothing is open under this wording.

### (d) the man-check cache list "proposed, NOT APPROVED"

- Item text: the man-check cache list is proposed, NOT APPROVED.
- Which list: the E10/E11/E12 tool list of the FIRST E12 survey ("Man-check cache fetch list (proposed, NOT APPROVED)", decision D6; text in git history, `99c49e9^:dev/e12-fact-survey.md` lines 399-405 and 470-500). It names E12 tools (ip, ss, ethtool, conntrack, perf, blktrace, btt, multipath, nvme, xfs_metadump, btrfs, snapper, nfsstat, nfsiostat, mountstats, wdctl; after the G6 fetch corosync-*, crm_mon, pcs, crm, sbd, dlm_tool, stonith_admin) plus E10 and E11 tools.
- It is NOT the TM-1 list. `dev/logs/TM-1.md` is "E11 man-check list proposal": ten E11 cards (time-dns-tls, system-log, support-bundles; 40 tool-missing rows), a different tool set. The human approved the TM-1 list on 2026-12-22 for its two settled entries only (rhel `sos` / debian `sosreport`; sles `supportutils`, covering 8 of 40 rows); the 15 unsettled entries stay logged. That approval was acted on: commits 24ce7d5 (MC-1) and c8e17b6 (MC-2, 8 rows man-tagged). It does not cover any E12 tool.
- Other approval that might cover it: D4 (entry 29), approved 2026-12-14 at the N5 gate. Its install list was the E4 / debug-artifacts one (`dev/logs/N5-D4.md`: file, kmod, make, rpm-build, gcc, coreutils, less, dnf and similar; `tools/man-check/packages.txt` rows for eu-unstrip and the E4 tools). No E12 tool has a `packages.txt` row today (grep of ethtool, nfsstat, corosync, multipath, btrfs, xfs_metadump, blktrace, nvme, conntrack, sbd, pcs, crm, dlm found none; `nvme` is a deliberate no-entry, line 185).
- Effect now: over the 25 E12 cards (15 first wave: T130 6, T131 6, T132 3; second wave: 3 NFS and 7 cluster), the N7 whole-deck report `dev/logs/man-check-n7-2026-12-14.json` gives 73 `tool-missing`, 10 `not-checkable`, 1 `confirmed`. Card tag counts show every E12 row `unverified` except one `man` row in `nfsv4-grace-period-stale-clientid-and-state-recovery`.
- Verdict: **still open**: the E12 tool list was never approved or run; neither the 2026-12-14 D4 approval (E4 list) nor the 2026-12-22 TM-1 approval (E11 settled entries) covers it. It needs a list-proposal lane for the E12 tools (same method as TM-1, package names from the image's own package manager) and then a human approval; see Human questions 1.

### (e) the survey decisions D2 to D8 (topic mapping, thin rp_filter card, six storage cards, wdctl card, index counts)

Source: the first E12 survey, decisions D2 to D8 (deleted by N1-B, text in `99c49e9^:dev/e12-fact-survey.md` lines 399-414). They were recorded "not answered" on 2026-12-03 (`dev/logs/E12-S0.md` line 59). The later second survey has its own D1 to D11 (answered 2026-12-03, entry 27); do not mix the two numberings. No explicit human answer to D2 to D8 is recorded; the tree shows each was implemented at its stated default.

| Decision | What the tree shows | State |
| - | - | - |
| D2 topic mapping (performance for NIC, softnet, conntrack, PMTU, perf, btt; live-system for rp_filter, multipath, NVMe, Btrfs, NFS options; support-bundles for XFS metadump; system-log for NFS mount at boot) | The 12 network and storage cards (and the three T132 NFS cards) sit exactly there (commits bceba73, 5f6f50b, e1e2c76): e.g. `deck/cards/performance/nic-drops-...`, `live-system/rp-filter-...`, `support-bundles/xfs-metadump-...`, `system-log/nfs-mount-at-boot-...`. No topic was added for them. `ha-cluster` was added separately by ADR 0012 for the cluster cards. The `dev/topic-recheck.md` follow-up (entry 28 (f)) was deleted by N1-C2 after the relabel (commit ce700a8, entry 36). | settled by implementation |
| D3 thin `rp-filter-values-and-reverse-path-counter-live-read` card | Written as proposed, kept as its own card (`deck/cards/live-system/rp-filter-values-and-reverse-path-counter-live-read.md`), pass-2 verdict "fixed" in `dev/logs/T074.md` line 33. Not merged into the PMTU card. | settled by implementation |
| D4 six storage cards instead of five | Six cards exist (T131: blktrace-btt, multipath, nvme-of, xfs-metadump, two Btrfs); the INDEX row T131 reads "6 cards validate" (changed by E12-D). | settled by implementation |
| D5 `btt` page contradicts itself (keep both quotes) | The blktrace card was written and reviewed (T074); no separate decision recorded. | settled by implementation (not listed in entry 26) |
| D6 man-check images for E12 tools | See (d). | still open (carried by (d)) |
| D7 host-run caveat for `ethtool -S` and `blktrace` | A note, not a decision; rows rest on host man pages and are `unverified`. | no action |
| D8 optional thin `wdctl` card | Not written as a card (default "not written"). `wdctl` appears as a command row in `deck/cards/ha-cluster/sbd-watchdog-and-storage-based-fencing-evidence.md` (tools line 9, row line 25). | settled by default (not written) |
| Index counts | `dev/backlog/INDEX.md` rows T130 to T137 carry the real counts (6, 6, 6, 7 cards; skills 10, 11, 8, 7 cards), set by E12-D (`dev/logs/E12-D.md`); the "T133 0" count is stale. | settled by implementation |

- Verdict: **stale**: D2, D3, D4, D8 and the index counts are all implemented in the tree and nothing waits on them (cards: listed above; `dev/backlog/INDEX.md` T130-T137 rows; ADR 0012 for `ha-cluster`); D6 is the only live remainder and is item (d). No recorded human sign-off exists for D2 to D8, so a one-line acceptance is the only thing missing; see Human questions 2.

## Card counts

Deck now: 216 cards (`find deck/cards -name '*.md'`, `deck/index.jsonl` 216 lines), 13 topic folders, 25 skill folders (entry 26 said 168 cards / 16 skills; entry 28 said 178 cards / 17 skills).

NFS (8 cards, all in `skills/nfs-analysis/references/`; the topic is not `nfs`, there is no nfs folder):
- kernel-log: `nfs-client-evidence-nfsstat-ss-and-rpcdebug`, `nfs-hang-d-state-and-killable-waits`, `nfsv4-grace-period-stale-clientid-and-state-recovery`
- live-system: `nfs-estale-stale-file-handle-cause-and-client-evidence`, `nfs-mount-options-in-effect-attribute-cache-lookupcache-and-nconnect`, `nfs-timeo-retrans-soft-and-softreval-behaviour`
- performance: `nfs-mountstats-rtt-versus-execution-time-per-operation`
- system-log: `nfs-mount-at-boot-bg-fg-netdev-and-remote-fs-ordering`

Cluster (7 cards, topic `ha-cluster`, all from T133 commit 18810d6, all command rows `unverified`):
- `corosync-token-loss-and-node-eviction-evidence`
- `corosync-votequorum-two-node-wait-for-all-and-quorum-status`
- `pacemaker-quorum-loss-and-split-brain-evidence`
- `stonith-fencing-loop-evidence-and-delay-options`
- `sbd-watchdog-and-storage-based-fencing-evidence`
- `sbd-timeouts-watchdog-msgwait-and-stonith-timeout-relations`
- `dlm-lock-stall-and-cluster-filesystem-recovery-evidence`

Other first-wave E12 cards named in (e): network (T130, 6): `nic-drops-ip-link-ethtool-statistics-and-ring-size`, `softnet-stat-per-cpu-drops-and-time-squeeze`, `conntrack-count-max-and-stat-counters-live-read`, `tcp-retransmit-counters-and-path-mtu-black-hole-checks`, `perf-kfree-skb-tracing-drop-reasons-and-dropwatch` (performance), `rp-filter-values-and-reverse-path-counter-live-read` (live-system); storage (T131, 6): `blktrace-blkparse-btt-queue-versus-device-latency` (performance), `multipath-state-marginal-path-settings-and-multipathd-show`, `nvme-of-subsystem-paths-ana-state-and-reconnect-options`, `btrfs-space-evidence-df-show-usage-and-snapper-list`, `btrfs-space-recovery-balance-usage-quota-disable-and-snapshot-delete` (live-system), `xfs-metadump-before-repair-flags-dirty-log-and-limits` (support-bundles).

Eight postponed minus delivered: 8 of 8 delivered; still missing: none.

## Human questions

1. Man-check list for the E12 tools (item (d)): the E12 tools (ethtool, ip, ss, conntrack, blktrace/btt, multipath, nvme, xfs_metadump, btrfs, nfsstat, nfsiostat, mountstats, corosync-*, crm_mon, pcs, crm, sbd, dlm_tool, stonith_admin and others) have no `packages.txt` row, and 73 rows of the E12 cards are `tool-missing`. Options: (a) schedule a list-proposal lane like TM-1 (settled entries first, unresolved package names logged), then an approved networked `tools/check-man` run; (b) leave the E12 rows `unverified` and drop the item; (c) fold it into the next man-check run together with the TM-1 unsettled 15 entries.
2. D2 to D8 of the first survey (item (e)): were never answered explicitly; the tree already implements the defaults. Options: (a) record them as accepted by default and close the item (recommended: the cards were reviewed and nothing depends on them); (b) re-open any one of them (for example merge the thin rp_filter card, or write the optional `wdctl` card).
3. Entry 26 as a whole: it still says "open" for items the tree has closed. Options: (a) mark entry 26 answered by entries 27, 28 and this triage, keeping (d) as the only open line (moved to entry 28 (e), which holds the same list item); (b) leave the text as dated history and rely on this log. (Not applied here: `dev/decisions.md` belongs to the DH batch.)

STATUS: DONE
cost: in=190000 out=9000 (estimate)
