---
status: accepted
approved: 2026-12-03 (human decision after E11)
amends: 0005
---
# Topics `packages` and `time-dns-tls`

The topic list is fixed by ADR 0005 and extended by ADR 0007 and 0009. A new topic needs a human decision recorded here. E11 wrote package, DNS, TLS and clock cards in `live-system`, `system-log` and `kernel-log`; for six of them the `live-system` wording covers only live `/proc` state and stuck-process evidence (entry 23 of `dev/decisions.md`). The human decided on 2026-12-03 to add two topics and keep `live-system` as it is.

## Decisions

1. **Topic `packages`.** Add it to the topics of ADR 0005. Card spec wording: "package manager state, RPM database, solver conflicts, locks and livepatch state". Folder `deck/cards/packages/`.
2. **Topic `time-dns-tls`.** Add it next to `packages`. Card spec wording: "clock sync, name resolution, TLS and crypto-policy probes". Folder `deck/cards/time-dns-tls/`.
3. **`live-system` keeps its original meaning and wording:** "live /proc state and stuck-process evidence".
4. **Nine cards move, IDs unchanged;** only the `topic` line and the folder change:
   - to `packages` from `live-system`: `rpm-database-check-on-a-copy-before-rebuild`, `solver-conflict-evidence-zypper-verify-dry-run-and-debug-solver`, `package-manager-lock-holder-before-any-delete`;
   - to `packages` from `system-log`: `package-history-sources-rpm-zypp-dnf-and-dpkg`;
   - to `packages` from `kernel-log`: `livepatch-state-sysfs-directory-modules-and-taint`;
   - to `time-dns-tls` from `live-system`: `glibc-dns-timeouts-resolv-conf-options-and-res-options`, `dns-lookup-path-nsswitch-hosts-getent-versus-dig`, `crypto-policy-show-check-and-openssl-handshake-probe`;
   - to `time-dns-tls` from `system-log`: `chrony-sources-symbols-makestep-and-rtc-before-stepping`.
   So `packages` holds 5 cards and `time-dns-tls` 4.
5. **Where the change is made, by separate tasks:** the topic list in `tools/_lib.py`, `tools/convert` (the artifact default of each topic), the topic rows of `dev/card-spec.md`, the tests that list topics (`tools/test_validate.py`), the topic list in `README.md`, the card moves, the `topic` fields of the eval questions of the moved cards, and the `topics` header lines of the `references.txt` of the affected skills.
6. **A re-check follows.** The topics of the other cards are re-checked later; any further move needs its own approval.
7. **Recall tolerance.** The human accepted a recall tolerance of 0.02 on `live-system` for the eval baseline gate, since six cards leave it.

## Considered options

- **Keep the six cards in `live-system` and reword it.** Rejected: the human decided that `live-system` keeps its original meaning and wording.
- **Move only the six `live-system` cards.** Rejected: the human decided that nine cards move.

## Consequences

- Nine card files move; per-topic recall changes and is gated by the eval baseline, with the tolerance of decision 7 on `live-system`.
- No card ID, tag, section or skill changes, so nothing is deprecated.

## Note 2026-12-04

tools/convert was removed (T082); where this record names it, read the mention as history. The topic list now lives in tools/_lib.py, dev/card-spec.md and README.md.
