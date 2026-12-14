# N5-FX: apply the N5-R fix list (8 rows, packages.txt comment, N3-1 close-out)

Files changed: deck/cards/debug-artifacts/build-id-links-binary-core-and-debug-file.md, deck/cards/debug-artifacts/debuginfod-urls-make-analysis-tools-contact-servers.md, deck/cards/debug-artifacts/kernel-module-identity-vermagic-modinfo-and-module-symvers.md, deck/cards/debug-artifacts/symbols-must-match-the-dump.md, tools/man-check/packages.txt, dev/logs/N3-1.md, deck/index.jsonl, skills/kernel-crash-analysis/references/symbols-must-match-the-dump.md (this log: dev/logs/N5-FX.md).

## Fix 1
Retagged 8 rows `man` -> `unverified` in the `## Commands` tables and set the card-level `verified:` line to `unverified` in the three all-`man` cards (symbols-must-match-the-dump was already `unverified`, so its front matter was left as is).

- build-id-links-binary-core-and-debug-file.md row 4: `gdb -nx -batch -ex "show debug-file-directory"`; `verified:` -> unverified
- debuginfod-urls-make-analysis-tools-contact-servers.md row 2: `gdb -nx -batch -iex "set debuginfod enabled off" -ex "info sharedlibrary" <BIN> <CORE>`; `verified:` -> unverified
- kernel-module-identity-vermagic-modinfo-and-module-symvers.md rows 4/5/6: `less /lib/modules/<KVER>/build/Module.symvers`, `zcat /boot/symvers-<KVER>.gz`, `less /usr/src/linux-headers-<KVER>/Module.symvers`; `verified:` -> unverified
- symbols-must-match-the-dump.md rows 4/5/6: `ls -l /usr/lib/debug/lib/modules/<KVER>/vmlinux`, `ls -l /usr/lib/debug/boot/vmlinux-<KVER>.debug`, `ls -l /usr/lib/debug/boot/vmlinux-<KVER>`; `verified:` already unverified

Total: 8 row cells + 3 `verified:` lines changed (the 4th card's `verified:` was already `unverified`, matching N5-R item 1). `| man |` row count in deck/cards/debug-artifacts/: 34 -> 26.

## Fix 2
Rewrote the `debuginfod-find` comment block in tools/man-check/packages.txt to the real N5-F outcome (binary ships in the AlmaLinux 10 base image; libdebuginfod1 / libdebuginfod1t64 do not provide debuginfod-find); the mapping line was left unchanged.

## Fix 3
Closed out dev/logs/N3-1.md: appended a `## Completion` note (blocker cleared by N3-1b, retag accepted by N5-R) and changed the final `STATUS: BLOCKED` to `STATUS: DONE`.

## Checks

build.py:

    20 skills, 183 references: 1 written, 0 removed

export.py:

    wrote 212 records to deck/index.jsonl

validate.py (tail, verbatim):

    WARN  deck/cards/debug-artifacts/kernel-module-identity-vermagic-modinfo-and-module-symvers.md: command may change state; no CONFIRM WITH HUMAN line before it (heuristic, check)
    WARN  deck/cards/live-system/stuck-process-first-split-by-state-letter-and-syscall.md: command may change state; no CONFIRM WITH HUMAN line before it (heuristic, check)
    212 cards, 20 skills: 0 errors, 2 warnings

git diff --stat (verbatim, scope deck/cards/debug-artifacts/ tools/man-check/packages.txt deck/index.jsonl skills/):

     .../build-id-links-binary-core-and-debug-file.md   |  6 ++--
     ...g-kernel-flavor-is-not-the-debuginfo-package.md |  4 +--
     ...fod-urls-make-analysis-tools-contact-servers.md |  4 +--
     ...-strip-dbgsym-packages-and-deb-build-options.md | 10 +++---
     ...fo-package-contents-vmlinux-and-module-files.md |  2 +-
     ...uffix-and-debuginfo-package-names-per-family.md |  4 +--
     ...identity-vermagic-modinfo-and-module-symvers.md |  6 ++--
     ...-build-environment-for-an-out-of-tree-module.md |  6 ++--
     ...gsource-subpackages-and-build-id-link-macros.md |  2 +-
     .../debug-artifacts/symbols-must-match-the-dump.md |  2 +-
     ...r-debug-info-optimization-and-frame-pointers.md |  6 ++--
     deck/index.jsonl                                   | 22 ++++++-------
     .../references/symbols-must-match-the-dump.md      |  2 +-
     tools/man-check/packages.txt                       | 38 ++++++++++++++++++++++
     14 files changed, 76 insertions(+), 38 deletions(-)

(The other debug-artifacts cards in the diff are the pre-existing N3-1 working-tree edits, not touched by this lane. packages.txt shows +38 because the diff also carries the pre-existing N5-F additions above the debuginfod-find block.)

`| man |` row count: 26 (was 34). `verified:` line count: 18 (unchanged).

Result: fix list applied; validate 0 errors, 2 warnings.
STATUS: DONE
cost: in=42000 out=4000 (estimate)
