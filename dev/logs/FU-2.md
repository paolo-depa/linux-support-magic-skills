# FU-2: T068 fixes (nfs-mountstats, sosreport)

## Changes

### nfs-mountstats-rtt-versus-execution-time-per-operation
- Summary: expanded from one sentence to three, same facts (nfsiostat shows avg RTT, avg exe, avg queue; no network/server split). Added the reading advice (exe above RTT means time outside send-to-reply; do not blame the filer alone) because the spec wants 2 to 3 standalone sentences.
- Details, nfsiostat line: "shows READ, WRITE and READ_PLUS only" changed to "the default nfsiostat report shows per-operation sections for READ, WRITE and READ_PLUS", because those are the default report's sections, not everything nfsiostat shows.
- Details, `/proc/PID/mountstats` line: the owner-only claim was unchecked, so it is reworded as "To verify (unverified)" and no longer stated as fact. The file-listing and only-NFS-stats parts are also marked as expected, not checked.
- Field indexes (queue 5, RTT 6, exe 7, errors 8) and definitions: unchanged.
- Commands table, tags, risk: unchanged.

### sosreport-collect-low-impact-archive
- Families choice: the sles row was `n/a: not checked`, not a supportconfig pointer, and the card has no sles content (Details l.26 says sles-shipping status is not checked). Chose to DELETE the sles row and keep `families: [rhel, debian]`. The Related link to the supportconfig card stays.
- Details: the line recommending `--estimate-only`, a profile and `-n` was reworded to describe only the existing `sos report` row (`--low-priority --threads=1`), and the "plugin skip -n" line became "plugin options and output paths are not covered here". Chose rewording over new rows, because sos is not installed here and those flags cannot be checked.
- Details: `--list-profiles` mention removed from the placeholder line (`<CASE>` and `<ARCHIVE>` definitions kept); no row uses it.
- CONFIRM WITH HUMAN line in Commands: removed the `--estimate-only` mention; the impact statement and CONFIRM prefix remain above the table.
- All `man` tags and checked claims (rpm, dpkg rows) unchanged; no tag upgraded.

## Checks
- tools/room before/after:
  - nfs-mountstats-rtt-versus-execution-time-per-operation.md: 586 before, 673 after (within 120 to 700).
  - sosreport-collect-low-impact-archive.md: 689 before, 680 after (within 120 to 700).
- `python3 -B tools/validate.py 2>&1 | tail -1`: `212 cards, 20 skills: 4 errors, 2 warnings`. The errors are the three generated skill reference copies of these two cards (`skills/nfs-analysis/references/nfs-mountstats-...`, `skills/support-archive-reading/references/sosreport-...`, `skills/vendor-escalation-package/references/sosreport-...`), which differ from the edited source until `tools/build.py` runs; build/export was not run here, per the lane rules. The fourth error is `deck/index.jsonl: out of date; run tools/export.py`, also expected until the later build/export lane. The two warnings concern other cards. No validation error names either edited card's source file.

STATUS: DONE
cost: in=45000 out=6000 (estimate)
