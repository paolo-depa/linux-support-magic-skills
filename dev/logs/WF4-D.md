# WF4-D workflow v4 design page (`dev/workflow-v4.md`)

Lane: WF4-D. Role: survey (design). Tier: H. Wrote `dev/workflow-v4.md` only; no tool, template or other document was edited. Sources read: the fact sources of the task (lane-brief page, taskcommit page, templates, worker brief, `--help` and source of the six tools, AUDIT headings, E12-Z, T133 and T074b logs, the fetch sections of the E12 survey, `FETCHED.txt` and the first lines of the cached files, EXECUTION.md, AGENTS.md), plus `grep` for the names that point at the old check-man default and `dev/card-spec.md` for card sections.

## Decisions made

1. lanecheck never runs git: the git facts come as files made by the caller: `--tracked FILE` (from `git ls-files`) for the stray check and `--base DIR` (HEAD copies of the cards, from `git show` or from `tools/snapshot` before the lane) for `--related-only`. The stray check is fail-closed: `--tracked` or `--no-stray` is required.
2. lanecheck exits 1 on any failed check, including size (the lane line wins over the common "3 = size budget"); the size limit defaults to 560, and to 700 under `--related-only` so old 642-699 token cards stay checkable. The Related-only proof demands identical front matter (so `updated` may not change), identical preamble and sections other than `Related`, `Related` last, the line grammar `- <id>: <why>`, ids that exist, no self link, no duplicate.
3. ledger: row figures come from the `cost:` line; lane-cost sums are compared in a note line only (as taskcommit does); two `cost:` lines exit 1; no cost line exits 1 unless `--allow-missing`; malformed `cost:` exits 2. Table columns are a proposal (the hand-typed E12 table was not in the sources).
4. snapshot keeps repository-relative paths, writes `SHA256SUMS` compatible with `sha256sum -c`, checks and compares in-process, never deletes or overwrites; `--into-existing` appends to an existing sums file only; `--max-files` gives exit 3.
5. fetch-sources: dry run is the default and `--fetch` is the opt-in; destinations and index only under `dev/cache/` or `/tmp/opencode/`; retry only on 429 and 5xx with doubling delay (cap 60 s); 404 and other errors no retry; a `no` row named by `--item` is a refusal before any request, a `no` row merely in a named group is skipped with a reason; `file://` only with `--allow-file-urls`; body must be UTF-8 text; `--max-bytes` gives exit 3. Manifest `dev/fetch/e12.txt`: 58 `yes` rows (G5 items 1 and 2, G6 items 1 to 6, mapping table in the page) and 20 `no` rows with url `-` for the not approved items; no rows for G5 items 3 and 4 (no file under `e12-sources/`).
6. mkprompt: fixed text taken by structure (the lines under `## Fixed text` up to the next `## `), prompt skeleton taken from the lines under `## Prompt` up to the `[the fixed text` line; one-pass substitution of the nine placeholder words; the "Rules that apply to one lane only" paragraph is not printed; roles are the template file names other than `dispatch` and must also appear in the dispatch ROLE line; missing fields are exit 1 (all named); seven line checks including "writer facts name tools/lane-brief"; `--budget` gives exit 3.
7. mkmanifest `allow-protected` key (verdict and task entries, must equal one of the entry's own paths, emitted after `log:` and `verdict-log:` and before `merge-logs`) and three refusal messages that say how to fix, each keeping the words the existing tests look for. check-man default moves to `/tmp/opencode/man-check/man-check-<date>`; `--out` kept; the `--out` help text must use `display()` because `relative_to` would crash; tracked `dev/logs/man-check-2026-11-30.*` stay; documents naming the old default: `dev/man-check.md` line 47, the check-man docstring and help, and history logs.
8. hedgelint: word list in three classes (universal, default, version), hedge phrases mark a sentence `HEDGED`, code spans blanked for words but not for versions, report only, exit 0 with flags, exit 2 on bad input; `--calibrate AUDIT` mode with the card ids passed on the command line; rows are classed `card`, `related` (T074c) or `other` (skill blocks of T076) and only `card` rows enter the ratio; a flagged sentence is "in an audit row" on a run of five shared words.
9. Documents: exact edits for `dispatch.md`, `writer.md`, `check.md`, the Lane rules of `EXECUTION.md` and a new `dev/orchestrator-checklist.md`; nothing for `runner.md`, `reviewer.md`, `reviewer2.md` or `PROTOCOL.md`.
10. Build order: WF4-5 first (the `allow-protected` key is needed by every other `tools/` commit), WF4-7 last.

## Conflicts found (all listed in section 9 of the page)

- "Never runs git" against the stray and HEAD checks (solved by caller-made input files).
- Common exit 3 for size against "exit 1 on any failure" for lanecheck (page follows the lane line).
- D2 (M reviewer for link-only batches) collides with the `AGENTS.md` sentence that the strongest tier logs `approved` or `fixed`; the human must approve an exception first.
- `tools/check-man` builds the `--out` help with `relative_to(lib.ROOT)`, which would crash for a default outside the repository.
- `dev/backlog/EXECUTION.md` is also edited by a registration lane; WF4-7 touches only Lane rules and Start prompt, and runs after that commit.
- G5 items 3 and 4 have no file under `dev/cache/e12-sources/`; the `availability/*.txt` files are text conversions with no recorded method, so a re-fetch gives different bytes.
- T076 blocks hold skills and T074c rows hold Related lines, neither in the linted sections; `dev/logs/T074.md` was not in the sources, so the 15 + 10 card count is taken from the task text.
- `check-kmsg` has the same default into `dev/logs/`; not in scope, recommended as a later task.
- The hand-typed E12 cost table is not in the sources; the ledger columns are a proposal.

Open points for the human (D1 to D4, with context, options and a recommendation) are in section 9 of the page.

Result: design page written with sections 1 to 8, conflicts and open points, build tasks WF4-1 to WF4-7 with disjoint files, and a self-check list.

STATUS: DONE
cost: in=135000 out=30000 (estimate)
