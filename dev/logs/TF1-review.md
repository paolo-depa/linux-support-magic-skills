# TF1 review

Scope: uncommitted diff of `tools/kmsg-check/sources.txt` (4 changed rows at lines 145-148, 8 rows added under the TF1 comment block at the end). Evidence: `grep -F -i` of each match in the mapped file at the 7 cached tags (v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12), plus the existing rows and the tool source. Reviewed before reading `dev/logs/TF1.md`.

## Changed rows

- 145 `Memory cgroup out of memory: Kill process` (mm/oom_kill.c): `Kill process` occurs only at v4.18 (line 869, `"%s: Kill process %d (%s) score %u or sacrifice child"`); the %s is `"Memory cgroup out of memory"` via oom_kill_process (line 1081-1082). Note matches. OK.
- 146 `Memory cgroup out of memory: Killed process` (mm/oom_kill.c): `"%s: Killed process"` found at v5.14, v5.15, v6.1, v6.4, v6.8, v6.12; v4.18 line 925 is a bare `"Killed process %d ..."`. Tag list exact. OK.
- 147 `Out of memory: Kill process` (mm/oom_kill.c): same v4.18 line 869, %s is `"Out of memory"` (line 1081). OK.
- 148 `Memory cgroup out of memory` moved memcontrol.c -> oom_kill.c: oom_kill.c has the literal at all 7 tags (1 line each); mm/memcontrol.c is cached at all 7 tags and has 0 hits at every one. Move confirmed (h). Tag list exact.
- Rows 145-147 say "not confirmed in the cache as one literal": true, no tag has the joined literal; the pieces are shown. Honest (g).
- No existing row removed: the diff has exactly 4 `-` lines, each replaced by a changed row at the same position. The old `path not yet confirmed` notes were replaced by cache evidence.

## Added rows (lines 247-254)

- `OOM request ignored. No task eligible` / drivers/tty/sysrq.c: 1 hit at all 7 tags (pr_info, line 398 at v6.12). Note exact.
- `Fatal machine check` / arch/x86/kernel/cpu/mce/core.c: file present and hits at v5.14, v5.15, v6.1, v6.4, v6.8, v6.12; no file at v4.18 (the dir cached there is empty). `mce_panic("Fatal machine check", m, msg)` reaches `panic(msg)` at all six tags. Note exact.
- `Hardware error from APEI` / drivers/acpi/apei/ghes.c: 1 hit at all 7 tags (`"Hardware error from APEI Generic Hardware Error Source: %d"`). Note exact. Nit: it is a prefix of the existing row 218 `Hardware error from APEI Generic Hardware Error Source` (same file). Not an exact duplicate (different match text; the longer one wins when present), so kept; it only adds coverage for a quote without the suffix.
- `Out of memory (oom_kill_allocating_task)` / mm/oom_kill.c: 1 hit at all 7 tags. Note exact.
- `Stall ended before state dump start` / kernel/rcu/tree_stall.h: 1 hit at v5.14, v5.15, v6.1, v6.4, v6.8, v6.12 (`"INFO: Stall ended before state dump start"`); file not cached at v4.18 (only kernel/rcu/tree_exp.h is). Note exact.
- `Possible timer handling issue` / kernel/rcu/tree_stall.h: same tag set; source reads `... issue on cpu=%d timer-softirq=%u`, so "cpu number is a %d" is right. Note exact.
- `error message received from` / drivers/pci/pcie/aer.c: hit only at v6.8 (line 743) and v6.12 (line 742, `"%s%s error message received from ..."`); 0 hits in the cached file at v4.18, v5.14, v5.15, v6.1, v6.4. Note exact; the "%s%s" description is accurate and the match itself is a literal part.
- `DPC:` / drivers/pci/pcie/dpc.c: `#define dev_fmt(fmt) "DPC: " fmt` at v5.14, v5.15, v6.1, v6.4, v6.8, v6.12; no `"DPC: "` at v4.18. Note exact. Short match (4 chars) but literal and in the right file.

## Checks (a)-(h)

- (a) file column: correct for all 12 rows.
- (b) counts and tag lists: exact for all 12 rows.
- (c) no claim about a boundary between tags, none from memory. Rows 145-147 keep the older words `older wording`/`newer wording`, which are existing wording and are backed by the tags listed in the same note.
- (d) format `match | path | note`; 3 columns on every row; no pipe inside a cell; comment block uses `#`; batch section appended at the end like earlier batches, with a blank line before it.
- (e) no exact duplicate match; one prefix overlap (see Hardware error row).
- (f) no placeholder form in any match; `%s`/`%d` appear only in notes describing source.
- (g) `not confirmed in the cache` rows are honest.
- (h) confirmed.
- Header comment: all 8 matches occur in E5 cards (deck/cards/kernel-log) or `dev/e5-fact-survey.md`.

## Tool runs

- `python3 tools/test_kmsg.py`: 8 tests, OK.
- `python3 tools/check-kmsg --offline --out /tmp/opencode/tr/after`: ran, 26 messages from 17 cards, 260 message-tag checks; found 107, changed 74, absent 28, not-checkable 51. Wrote only under /tmp/opencode/tr/; `git status --ignored` identical before and after (nothing written into the repo).
- Before/after comparison of mapped spans: skipped; `tools/check-kmsg` has no option for an alternative sources file (SOURCES is a fixed path), and the task forbids `git stash`.

## Verdict

approved. No row edited.

## Unchecked

- Whether the first message wording at v4.18 for AER/DPC/RCU/MCE exists elsewhere (file not cached or a different file): not checked.
- Releases between cached tags and distro backports: not checked.
- `mce_panic` and the other call paths read only at the lines listed; behavior at runtime: not checked.

STATUS: DONE
cost: in=60000 out=5000 (estimate)
