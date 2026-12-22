# MC3-F2: packages.txt row edit for sssctl and scoped re-check

Task: lane 4 of run MC-3 (human-approved 2026-12-22, the follow-up row for `sssctl` on sles settled in-image by lane MC3-R). Role: editor, tier L.

## 1. Edit

`tools/man-check/packages.txt`, exactly two lines changed:

```
sssctl rhel:sssd-tools sles:sssd-tools debian:sssd-tools
# sles: rpm -qf /usr/sbin/sssctl in registry.suse.com/bci/bci-base:15.6 (SLES 15-SP6) returns sssd-tools (settled in-image, dev/logs/MC3-R.md; human-approved 2026-12-22).
```

No other line of the file changed (verified against the MC3-R section 6 mini-proposal; the sles comment wording is the one dispatched to this lane, not MC3-R's draft).

## 2. Scope and cache

Reused lane MC3-R's scoping method: a copy of the one card in a scratch dir via `--cards-dir`. Tree: `/tmp/opencode/MC3-F2/cards/system-log/sssd-read-service-state-domain-status-logs-and-cache-files.md` (2-level layout `*/*.md` as `lib.load_cards` globs). Parse check: 1 card, 8 Commands rows.

Cache invalidation, one file: `dev/cache/man-check/registry.suse.com_bci_bci-base_15.6/sssctl.missing` was removed before the run. It was written by the tool itself during the MC3-R run while the row was `sles:none` (the plain BCI image has no sssctl); the tool's `tool_cached()` treats a `.missing` marker as cached and would have skipped sssctl on sles forever, so the approved install could never happen. No other cache file was touched by hand; everything else in the cache is tool output from this run.

## 3. Run

`python3 -B tools/check-man --cards-dir /tmp/opencode/MC3-F2/cards --out dev/logs/man-check-2026-12-22` (dry run; cards unchanged). The tool installed `sssd-tools` in `registry.suse.com/bci/bci-base:15.6` per the new row (the only approved install of this lane) and cached `sssctl.man`, `sssctl.help`, `sssctl.present` plus the subcommand helps.

Report before/after: copied to `/tmp/opencode/MC3-F2/` before the run, sha256 recorded:

- `abf763411f97cca2fce0249469efc29e4b8d0a9fe1a8c14a2c388697f51ab3e7  man-check-2026-12-22.md`
- `8639a082d3d124e6a3b771bee19e878dbb351630fd7058eee3a678cf68a85d0f  man-check-2026-12-22.json`

The tool overwrote both reports with the single-card run, so both were restored byte-identical from the scratch copies afterwards; `sha256sum -c` on both: OK. The dated E11 report in `dev/logs/` is therefore unchanged.

## 4. sssctl result rows (verbatim from the re-check report)

`## Rows not confirmed` after the run holds only row 1:

```
| sssd-read-service-state-domain-status-logs-and-cache-files | 1 | all | subcommand-missing | sssd | unverified |
```

(sssd row 1: the parser reads the unit name as a `systemctl` subcommand, same as in MC3-R.) The four sssctl rows from the JSON records, verbatim:

```
| sssd-read-service-state-domain-status-logs-and-cache-files | 2 | all | confirmed | sssctl | man |
  check: almalinux:10 (family sssctl, proxy True): docs=help-only result=confirmed missing=[]
  check: registry.suse.com/bci/bci-base:15.6 (family sssctl, proxy True): docs=help-only result=confirmed missing=[]
  check: debian:13 (family sssctl, proxy False): docs=help-only result=confirmed missing=[]
| sssd-read-service-state-domain-status-logs-and-cache-files | 3 | all | confirmed | sssctl | man |
  check: almalinux:10 (family sssctl, proxy True): docs=help-only result=confirmed missing=[]
  check: registry.suse.com/bci/bci-base:15.6 (family sssctl, proxy True): docs=help-only result=confirmed missing=[]
  check: debian:13 (family sssctl, proxy False): docs=help-only result=confirmed missing=[]
| sssd-read-service-state-domain-status-logs-and-cache-files | 4 | all | confirmed | sssctl | man |
  check: almalinux:10 (family sssctl, proxy True): docs=help-only result=confirmed missing=[]
  check: registry.suse.com/bci/bci-base:15.6 (family sssctl, proxy True): docs=help-only result=confirmed missing=[]
  check: debian:13 (family sssctl, proxy False): docs=help-only result=confirmed missing=[]
| sssd-read-service-state-domain-status-logs-and-cache-files | 5 | all | confirmed | sssctl | man |
  check: almalinux:10 (family sssctl, proxy True): docs=help-only result=confirmed missing=[]
  check: registry.suse.com/bci/bci-base:15.6 (family sssctl, proxy True): docs=help-only result=confirmed missing=[]
  check: debian:13 (family sssctl, proxy False): docs=help-only result=confirmed missing=[]
```

Rows 2 to 5 (the sles tool-missing rows of the E11 report) now confirm on all three families, proposed `man`; sles docs are help-only (no sssctl man page in the BCI image), as the report's image table notes.

## 5. Verification

- `python3 -B tools/validate.py`: `216 cards, 24 skills: 0 errors, 0 warnings`.
- `git diff --stat`: `tools/man-check/packages.txt | 130 ++++++... (1 file changed, 130 insertions(+))` - the 130 include MC3-F's uncommitted E11 block; this lane's diff is the one row and its comment.
- `git status --short`: ` M tools/man-check/packages.txt` plus the pre-existing untracked reports and lane logs, unmodified.

No card, skill, tool or doc changed; no tag applied. Evidence only, for lane MC3-R2 (H).

STATUS: DONE
cost: in=110000 out=8000 (estimate)
