# N13 phase handoff

## State
- Epic N13 (the offline part of B6: sources.txt rows for quoted strings already cached) complete; HEAD before the batch cf5089d (N12-Z); the batch commits follow in git log; nothing pushed (the branch is 20 commits ahead of origin/main after the batch).
- Counts (tools/state): cards 212, topics 13, questions 379, skills 20, test-files 24 (unchanged; no card changes in this batch).
- validate: 212 cards, 20 skills: 0 errors, 2 warnings (both pre-existing CONFIRM WITH HUMAN heuristics).
- Full test suite: 1106 tests OK (1100 from N11, plus 6 from N13-K).
- Done: N13-K - 11 grep-verified rows in tools/kmsg-check/sources.txt (bonding: link status up again after, now running without any active interface!; addrconf: link becomes ready; fault.c: PF: error_code, kernel tried to execute NX-protected page, unable to execute userspace code (SMEP?), IDT:; xfs_fsops.c: Log I/O Error, Corruption of in-memory data, Metadata I/O Error, Block device removal) plus the stale T177 header rewrite; 6 new tests (40 to 46). N13-FX - the one review fix item: PCI_STATUS read failed maps to drivers/nvme/host/pci.c (the B6 prescription's "pci.c" is the NVMe host pci.c, already cached; drivers/pci/pci.c is not cached at any tag); the 12th row, confirmed at all 7 tags. Whole-run delta vs N11: messages 130 to 143 (13 new records through the B2 family-match gate), found 319 to 389, found-words 158 to 164, absent 67 to 82; changed 62, unchecked 19 and message not-checkable 285 all flat; 0 existing records changed (no shadowing); fixture not-checkable 49 to 28 (3 lines newly mapped, absent at every tag).
- Not done: the D3 fetch (v5.1 and v5.2 for B7; the files for TCP: out of memory and the martian line); B7, B8; the COMMAND_STARTS names for stress-ng and valgrind; the <dev-name> marker note; the level C eval; the core-fixture lab epic (entry 7); the push.

## Decisions
- Answered at this gate (2026-12-14): the N13 plan (the offline part of B6).
- Still open: D3 (the fetch approval; now three items: v5.1, v5.2, and the files for TCP: out of memory and the martian line); B7, B8; entry 6 (card-level verified semantics); entry 7 (lab runs / core-fixture epic); the level C eval (named model, runner, grader); the push.

## In flight
- None. All N13 lanes are merged in the batch commits (N13-0, N13-K with N13-FX, N13-R, N13-Z).

## Traps
- The B6 prescription's file list "pci.c" is drivers/nvme/host/pci.c (already cached), not drivers/pci/pci.c (not cached at any tag): N13-R caught N13-K misreading it. The PCI_STATUS read failed row is at line 280 of sources.txt.
- A sources.txt line starting with # is a comment: a quoted string that starts with # (such as #PF: ...) must be matched from the character after the # (the PF: error_code row); the match is then weaker.
- The B2 family-match gate: adding a row makes previously gated spans (3 or more words with a family match) new message records. The N13 delta carries +13 records; message counts between reports move for that reason, not only for class changes.
- The 3 fixture lines newly mapped are absent at every tag: a legitimate verdict (the mapping matches the family, the wording is not there), for a human to read.
- Carried over (N10 to N12): the check-kmsg cache path and the ROOT-relative defaults (a /tmp copy needs --fixtures and --cards-dir plus a dev/cache symlink); the span_is_message redundant guard; taskcommit's check chain and the manifest in /tmp/opencode/N13/manifest.txt (allow-protected for the tools/ paths).

## Next
- Next run: N14-0 - tier L - preflight: git state against this note, then propose the next plan and wait for explicit approval. Candidates, the human's call: (a) the D3 decision plus the fetch batch (three items: v5.1, v5.2, and the files for TCP: out of memory and the martian line; network, needs explicit approval; answers B7 and the two deferred rows); (b) B8 (the crash tool warning label, L); (c) the COMMAND_STARTS noise fix for stress-ng and valgrind (tiny M); (d) the level A items A1 to A5 (questions, the eval fixture mode; the D5 approval for the card-facing parts); (e) the core-fixture lab epic (entry 7; needs its own epic plan with images/packages named per ADR 0014); (f) the level C eval (human steps: named model, runner, grader); (g) the push (20 commits local).
