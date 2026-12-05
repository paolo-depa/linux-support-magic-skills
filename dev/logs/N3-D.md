# N3-D: package map entries for the D4 tools

Task N3-D (editor tier M). Goal: add one mapping line per D4 tool to
`tools/man-check/packages.txt`, taking each package name from a public package
page. Only `tools/man-check/packages.txt` and this log were changed.

## Sources read

- A: AlmaLinux 10 `BaseOS`/`AppStream` `primary.xml.gz` under
  `https://repo.almalinux.org/almalinux/10/<repo>/x86_64/os/repodata/`
  (file-to-package entries below; package names read there).
- S: SUSE Customer Center package search for SLES 15.6 x86_64,
  `https://scc.suse.com/api/package_search/packages?product_id=2609&query=<name>`
  (exact package name filtered from the JSON); product id 2609 is
  `SLES/15.6/x86_64`.
- PH: `https://packagehub.suse.com/packages/dwarves/` for the pahole/dwarves
  association only.
- D64: Debian trixie `Contents-amd64.gz` and
  `https://ftp.debian.org/debian/dists/trixie/main/Contents-all.gz` (arch:all
  packages) under `https://ftp.debian.org/debian/dists/trixie/main/`.

No container was run and nothing was installed. The AlmaLinux page at
`pkgs.almalinux.org` and `packages.debian.org` were not usable (connect error /
proof-of-work challenge), so the repository metadata and Contents files above
were used.

## Lines added

- `uname`: rhel coreutils (A BaseOS, `/usr/bin/uname`); sles coreutils (S); debian coreutils (D64, `/usr/bin/uname`).
- `zgrep`: rhel gzip (A BaseOS, `/usr/bin/zgrep`); sles gzip (S); debian gzip (D64; gzip and zutils both list it, gzip is the standard provider).
- `zcat`: rhel gzip (A BaseOS, `/usr/bin/zcat`); sles gzip (S); debian gzip (D64; same two providers, gzip chosen).
- `less`: rhel less (A BaseOS, `/usr/bin/less`); sles less (S); debian less (D64).
- `file`: rhel file (A BaseOS, `/usr/bin/file`); sles file (S); debian file (D64).
- `modinfo`: rhel kmod (A BaseOS, `/usr/sbin/modinfo`); sles kmod (S); debian kmod (D64).
- `modprobe`: rhel kmod (A BaseOS, `/usr/sbin/modprobe`); sles kmod (S); debian kmod (D64).
- `pahole`: rhel dwarves (A AppStream, `/usr/bin/pahole`); sles dwarves (S lists dwarves; PH says the dwarves suite includes pahole); debian pahole (D64, `/usr/bin/pahole`).
- `make`: rhel make (A BaseOS, `/usr/bin/make`); sles make (S); debian make (D64).
- `gcc`: rhel gcc (A AppStream, `/usr/bin/gcc`); sles gcc (S); debian gcc (D64).
- `rpmbuild`: rhel rpm-build (A AppStream, `/usr/bin/rpmbuild`); sles rpm-build (S); debian rpm (D64 shows `/usr/bin/rpmbuild` in package rpm; the D4 card marks debian n/a but the mapping is factual).
- `debugedit`: rhel debugedit (A AppStream, `/usr/bin/debugedit`); debian debugedit (D64); sles not checked (S returns no debugedit package and no page read shows which SLE 15.6 package carries the binary).
- `find-debuginfo`: `*:none` with reason; the D4 card names rpm's script `find-debuginfo.sh` (rpm 4.14.3) under the rpm library directory, not a command on PATH. Debian's debugedit also ships a `/usr/bin/find-debuginfo`, but the card means the rpm script, so the line follows the task rule for a script not on PATH.
- `dnf`: rhel dnf (A BaseOS, `/usr/bin/dnf`); debian dnf (D64-all, `/usr/bin/dnf`); sles not checked (S lists dnf only under Package Hub 15.6, not a SLES 15.6 module).
- `debuild`: debian devscripts (D64-all, `/usr/bin/debuild`); rhel and sles not checked (no package name read on an AlmaLinux 10 page or in S).
- `dh_strip`: debian debhelper (D64-all, `/usr/bin/dh_strip`); rhel and sles not checked (no package name read).
- `dpkg-buildflags`: debian dpkg-dev (D64-all, `/usr/bin/dpkg-buildflags`); rhel and sles not checked (no package name read).
- `perf`: rhel perf (A AppStream, `/usr/bin/perf`); sles perf (S); debian linux-perf (D64, `/usr/bin/perf`).
- `trace-cmd`: rhel trace-cmd (A BaseOS, `/usr/bin/trace-cmd`); sles trace-cmd (S); debian trace-cmd (D64).

## Checks

- `git diff --numstat -- tools/man-check/packages.txt` -> `93 0`, so no
  existing line was deleted.
- `git status --short` -> only ` M tools/man-check/packages.txt` before the log
  was written; no other path is mine.
- `python3 -B tools/test_man.py` -> 8 tests, OK, exit 0.
- `tools/check-man --offline --cards-dir /tmp/opencode/D4-cards/deck/cards
  --out /tmp/opencode/N3-D/after` -> exit 0, wrote
  `/tmp/opencode/N3-D/after.json` and `.md`; dry run, cards unchanged.
- `python3 -B tools/validate.py` -> `210 cards, 19 skills: 0 errors, 185
  warnings` (warnings pre-existing, not from this change).

Result: 19 mapping lines added, follow-up comments name the page per family or
say not checked with a reason.
STATUS: DONE
cost: in=52000 out=9500 (estimate)
