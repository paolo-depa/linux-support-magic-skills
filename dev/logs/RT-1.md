# RT-1 re-tag of four man rows to unverified (2026-12-02)

Four cards had one man row each naming a path or a session; brief section 4 makes them unverified.

## Lane RT-1

Lint source: `python3 tools/validate.py`, rule `man-tag-evidence` ("row tagged man names a path or a session; the brief says unverified"). Four cards flagged, one row each. Brief: `dev/worker-brief.md` section 4.

## oops-address-to-source-line
- Changed row: `| all | gdb -batch -ex "list *(<FUNC>+<OFF>)" <VMLINUX> | unverified |` — old tag `man`, new tag `unverified` (a `gdb -ex` session row).
- Card-level `verified`: before `unverified`, after `unverified` (lowest row tag unchanged).
- `updated`: `2026-12-01` -> `2026-12-02`.
- Not changed, for the human: none. No remaining `man` row in this card.

## kdump-capture-chain
- Changed row: `| rhel | grep -v "^#" /etc/kdump.conf | unverified |` — old tag `man`, new tag `unverified` (path row).
- Card-level `verified`: before `unverified`, after `unverified` (lowest row tag unchanged).
- `updated`: `2026-12-01` -> `2026-12-02`.
- Not changed, for the human: none for man rows. NOTE: `skills/kernel-crash-analysis/references/kdump-capture-chain.md` is a generated copy and now differs from the card; it needs `tools/build.py`, which this task forbids and which would edit files outside the allowed set. Validate reports it as an ERROR until rebuilt.

## kdump-failure-modes
- Changed row: `| all | df -h /var/crash | unverified |` — old tag `man`, new tag `unverified` (path row).
- Card-level `verified`: before `unverified`, after `unverified` (lowest row tag unchanged).
- `updated`: `2026-12-01` -> `2026-12-02`.
- Not changed, for the human: none for man rows. NOTE: `skills/kernel-crash-analysis/references/kdump-failure-modes.md` is a generated copy and now differs; rebuild with `tools/build.py` (forbidden here). Validate reports it as an ERROR until rebuilt.

## makedumpfile-dump-levels
- Changed row: `| debian | grep -i makedumpfile /etc/default/kdump-tools | unverified |` — old tag `man`, new tag `unverified` (path row).
- Card-level `verified`: before `unverified`, after `unverified` (lowest row tag unchanged).
- `updated`: `2026-12-01` -> `2026-12-02`.
- Not changed, for the human: none for man rows. NOTE: `skills/kernel-crash-analysis/references/makedumpfile-dump-levels.md` is a generated copy and now differs; rebuild with `tools/build.py` (forbidden here). Validate reports it as an ERROR until rebuilt.

STATUS: DONE
cost: in=11200 out=2400 (estimate)
