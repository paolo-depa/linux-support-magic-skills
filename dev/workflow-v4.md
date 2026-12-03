# Workflow v4: lane check, ledger, snapshot, fetch, prompt builder, tool fixes, hedge lint (WF4-D)

Design for six new tools, two fixes to existing tools and the document edits that go with them. Nothing here is built; each of sections 1 to 8 is one task for an M worker (see section 11). Evidence from the E12 run: the orchestrator typed by hand the lane checks (size, log lines, claimcheck exit, stray `dev/logs/man-check-*` files), the cost table, the snapshot, the dispatch prompts and the taskcommit manifest keys, and each of those was a source of slips; the sources for the second NFS and cluster wave had to be fetched by a human-run session without a record of what was approved; the reviewers found broader-than-quote claims that a word list can point at before review (`dev/logs/T074b.md`). The tools below replace the hand-typed steps. The review policy is not touched (section 9, D1 and D2 wait for the human).

Common to every new tool: Python 3, standard library only; no install; runs without root; never runs git (a tool that needs a git fact reads a file the caller made, see section 1); writes nothing except where its section says so; no bytecode written by the tests (`PYTHONDONTWRITEBYTECODE=1` or `-B`). No network, with one exception: `tools/fetch-sources` (section 4) uses the network only when a human or a network-enabled orchestrator starts it with `--fetch`; it never runs in a worker, and its tests use `file://` URLs and a recording stub, never the internet. New tools live in `tools/` without an extension like `tools/lane-brief`; each has `tools/test_<name>.py` (name with `_` for `-`), which the `tools/taskcommit` check chain finds by glob. A tool imports `_lib` the way `tools/check-man` does (`sys.path.insert` of its own folder) and uses `_lib.tokens` (characters divided by 3.5) for every token estimate. Exit codes: 0 done, 1 a refusal or a failed check (the data is wrong), 2 usage or input-format error (the call or the file is wrong), 3 a size budget exceeded; a tool says in its section which of these it uses. `tools/` is a protected path for `taskcommit`: the commit of each build task carries `allow-protected` for every file it changes, which is why section 6 (the `mkmanifest` key) is built first.

Conventions for this page: "the lane log" is the log a lane writes under `/tmp/opencode/<LANE>/` or `dev/logs/<TASK>.md`; "a cost line" is `cost: in=<integer> out=<integer> (estimate)` as in `dev/worker-brief.md` section 7; "a lane-cost line" is the `lane-cost: <value>` line that `merge-logs` writes (`dev/taskcommit.md` section 3). A token limit is on the whole file, front matter included.

## 1. `tools/lanecheck`

### Purpose

After a writer or reviewer lane the orchestrator runs the same checks by hand: every card at or under the lane size limit, the log with an H1, one `STATUS: DONE`, one well-formed cost line, a clean `tools/claimcheck`, and no untracked `dev/logs/man-check-*` file left by `tools/check-man`. For link-only lanes it also needs proof that nothing but the `## Related` section of a card changed. This tool runs all of them in one call and prints one line per check. It proves the listed conditions only; it does not judge meaning, tags or sources.

### Command line

```
tools/lanecheck [CARD ...] [--log FILE] [--claimcheck] [--limit N]
                [--tracked FILE | --no-stray]
                [--related-only --base DIR] [--root DIR]
                [--claimcheck-cmd PATH] [--claimcheck-timeout SEC]
```

- `CARD`: a card id (`^[a-z0-9]+(-[a-z0-9]+)*$`, found as `deck/cards/*/<id>.md` under the root; no match or two matches is a FAIL line) or a path to a card file. A path is accepted only when, resolved, it is `<root>/deck/cards/<topic>/<id>.md` (one folder level); any other path is exit 2. A card named twice is exit 2.
- `--log FILE`: the lane log. A missing or unreadable file, or one that is not UTF-8, is exit 2.
- `--claimcheck`: run `tools/claimcheck FILE` on the log (needs `--log`, else exit 2).
- `--limit N`: integer 1 to 700, the token limit per card. Default 560 (the writer limit of `dev/backlog/templates/writer.md`); with `--related-only` the default is 700 (the validator's hard limit), because the cards that were already written at 600 to 699 tokens must stay checkable. A value outside 1 to 700 is exit 2.
- `--tracked FILE`: a text file with the repository paths tracked by git, one per line, made by the caller (`git ls-files dev/logs > FILE`). `--no-stray`: skip the stray check explicitly. The stray check is on in every run, so one of the two options is required (neither: exit 2 with "pass --tracked FILE or --no-stray"); this fails closed, so nobody skips it by forgetting. Both together is exit 2.
- `--related-only`: add the Related-only proof (below). `--base DIR` is required with it: the directory that holds the cards as they were at HEAD, laid out as `<DIR>/deck/cards/<topic>/<id>.md`. The tool never runs git, so the caller fills `DIR`: with `git show HEAD:<path>` per card, or with `tools/snapshot` run before the lane started (section 3; the tree equals HEAD then, if `git status` was clean). `--base` without `--related-only`, or a missing directory, is exit 2.
- `--root DIR`: repository root (default: the parent of the tools directory).
- `--claimcheck-cmd PATH`: the claimcheck program (default: `claimcheck` in the folder of this tool); for tests. `--claimcheck-timeout SEC`: finite number above 0 (default 300), else exit 2.

At least one `CARD` or `--log` is required, else exit 2.

### Input format

- Card: a Markdown file with front matter as in `dev/card-spec.md`. Size is `_lib.tokens` of the whole file text.
- Log checks read the file line by line, LF only; a CR byte in the log is a FAIL on `log-h1` (the same input `taskcommit` refuses).
  - `log-h1`: the first non-blank line starts with `# ` followed by at least one non-blank character.
  - `log-status`: exactly one line starting `STATUS: ` (counted literally, also inside code fences, as `taskcommit` counts) and that line equals `STATUS: DONE` with no trailing text. Zero lines, two lines, or another status value is a FAIL naming the line numbers and the value.
  - `log-cost`: exactly one line starting `cost: ` and it matches `^cost: in=[0-9]+ out=[0-9]+ \(estimate\)$`. A line starting `lane-cost: ` in a lane log is also a FAIL (a merged log is not a lane log); the detail says so.
- `--tracked` file: UTF-8, one repository-relative POSIX path per line, blank lines and lines starting `#` ignored.
- Related-only proof, per card (all of it on text with LF only; a CR in either version is a FAIL):
  1. The base copy `<DIR>/deck/cards/<topic>/<id>.md` exists. A card that is not in the base is a FAIL ("new card: not a Related-only change").
  2. The front matter text (`_lib.split_front_matter`) is byte-identical in both versions. A changed `updated` or `symptoms` line is therefore a FAIL; a link-only lane must not touch the front matter.
  3. Split each body into the preamble (everything before the first `## ` line, the H1 included) and sections (a line starting `## ` opens one; lines inside a fenced block do not; heading and the lines up to the next heading). The preambles are byte-identical.
  4. The list of section headings, with a final `Related` removed from each list, is identical in both versions (same names, same order). So no section is added, removed or moved, except that the whole `Related` section may appear or vanish at the end. In any version that has `Related` it must be the last section.
  5. Every section other than `Related` is byte-identical.
  6. In the after version every non-blank line of `Related` matches `^- ([a-z0-9]+(-[a-z0-9]+)*): (.+)$`; the id exists as a card file under `<root>/deck/cards/*/`; it is not the card's own id; no id is listed twice. A line that does not match is a FAIL naming the line.
  7. Size of the after version is at most `--limit`.
  8. Detail line: Related lines added and removed, counted as a multiset difference of the two `Related` bodies, and tokens before and after. A card with no difference at all passes with the note `unchanged` (the summary counts such cards).
- Stray check: the files directly in `<root>/dev/logs/` whose names match `man-check-*` (shell-style, case-sensitive, regular files, no directory walk). Each must be a line of the tracked list; a file that is not listed is untracked and a FAIL. A `--tracked` entry that is not a repository path (absolute or with `..`) is exit 2.

### Output

One line per check on standard output, then the summary:

```
PASS  size          corosync-token-loss-and-node-eviction-evidence  549 tokens, limit 560
FAIL  size          nfs-example-card                                571 tokens, limit 560
PASS  related-only  nic-drops-example                               +2 -1 lines, 561 -> 569 tokens
PASS  log-h1        /tmp/opencode/W1/log.md                         line 1
PASS  log-status    /tmp/opencode/W1/log.md                         STATUS: DONE (line 40)
FAIL  log-cost      /tmp/opencode/W1/log.md                         line 41 is not `cost: in=<n> out=<n> (estimate)`
PASS  claimcheck    /tmp/opencode/W1/log.md                         exit 0
FAIL  stray         dev/logs/man-check-2026-12-03.json              untracked
--- lanecheck: 8 checks: pass 5, fail 3
```

Line order: all `size` lines in the order the cards were named, then `related-only` lines in the same order, then `log-h1`, `log-status`, `log-cost`, `claimcheck`, then `stray` (one line per stray file; one `PASS stray dev/logs none untracked` line when there is none). The line is `RESULT  CHECK  SUBJECT  DETAIL` with a run of two or more spaces between the first three fields; the subject is a card id, the log path as given, or a repository-relative path. The summary line is fixed: `--- lanecheck: <n> checks: pass <p>, fail <f>` (plus `, unchanged <u>` when a Related-only card was unchanged). The `claimcheck` line carries the exit code of the program and, on failure, its summary line (`--- claimcheck: ...`) and nothing else of its output; exit 2 of claimcheck is a FAIL whose detail is the first line of its standard error. A timeout or a missing program is a FAIL with the reason. Control and format characters in any printed text are shown as a space.

### Exit codes

- 0: every check passed.
- 1: at least one FAIL line (also a size over the limit; this lane keeps exit 1 for every failed check, so exit 3 is unused here, see section 9).
- 2: usage error; a card path outside `deck/cards/<topic>/`; a card named twice; `--log` missing or not UTF-8; `--claimcheck` without `--log`; neither `--tracked` nor `--no-stray` (or both); `--related-only` without `--base`; a bad `--limit`; a `--tracked` file missing or with a bad entry.

### Safety rules

Standard library only. Reads the named cards, the base copies, the card folder names (to prove an id exists), `dev/logs/` file names, the log and the tracked list. Never runs git. The only subprocess is the claimcheck program (`sys.executable` and its path as an argument list, `PYTHONDONTWRITEBYTECODE=1` in its environment, a timeout, no shell); that program may call `man` and `col` as its own design states. No network. Writes nothing, not even a temporary file. A card path never reads outside `deck/cards/<topic>/`.

### Acceptance tests (M worker)

Tests build a temporary tree (a `--root`) with stub cards, a stub `claimcheck` (a small script exiting 0, 1 or 2), a base directory and tracked lists. They never run git.
1. All good: a card of 549 tokens, a log with H1, one `STATUS: DONE`, one well-formed cost line, a stub claimcheck exiting 0, a tracked list that holds the only `man-check-*` file: exit 0, one PASS line per check, the summary counts.
2. Size: a card of 560 tokens passes and 561 fails with `--limit` default; `--limit 700` passes the 561-token card; `--limit 701` and `--limit 0` are exit 2; a card id with no file and an id with two files are FAIL lines with exit 1.
3. Log: no H1 (first non-blank line is text), two `STATUS:` lines, `STATUS: BLOCKED_TOO_COMPLEX: x`, `STATUS: DONE.`, no cost line, two cost lines, `cost: in=1k out=2 (estimate)`, `cost: in=1 out=2`, and a `lane-cost:` line each give a FAIL on the right check with exit 1; a CR byte fails `log-h1`.
4. Claimcheck: a stub exiting 0 is PASS; exit 1 is FAIL with its summary line in the detail; exit 2 is FAIL with the first stderr line; a stub that sleeps past `--claimcheck-timeout` and a missing `--claimcheck-cmd` are FAIL with a reason; without `--claimcheck` the stub is never run (a marker file stays absent).
5. Stray: an untracked `dev/logs/man-check-x.json` is FAIL and named; the same name in the tracked list passes; a file `dev/logs/other.md` is ignored; no flag is exit 2; both flags is exit 2; `--no-stray` prints no `stray` line.
6. Related-only pass: base and work copies differ by two added and one removed `- id: why` lines, ids exist: PASS with `+2 -1`; an identical copy passes with `unchanged` and the summary shows it.
7. Related-only fail, one case per run: a changed Details line; a changed `updated`; a section added or moved; a Related line that does not match the grammar; a missing id; the card's own id; a repeated id; a card absent from the base; Related not last; after-size over the limit. Each is a FAIL on `related-only` or `size` with exit 1.
8. Read-only and git-free: a directory snapshot of the temporary tree before and after a run is identical; a `git` stub first on `PATH` is never called; `--base` without `--related-only` is exit 2; a card path outside `deck/cards/<topic>/` is exit 2.

## 2. `tools/ledger`

### Purpose

The orchestrator typed the cost table of an epic by hand from the cost lines of many logs. This tool reads the logs and prints the table, and refuses a log that carries two cost lines (the sum would be wrong). Costs are estimates written by the workers; the tool adds them up and proves nothing about their accuracy.

### Command line

```
tools/ledger LOG [LOG ...] [--lanes] [--cards N] [--cards-of TASK=N ...] [--allow-missing]
```

- `LOG`: one or more files: task logs (`dev/logs/<TASK>.md`, merged logs with `lane-cost:` lines) or lane logs (one `cost:` line, not yet merged). No directory is walked; the shell expands a glob.
- `--lanes`: also print one row per `lane-cost:` line.
- `--cards N`: integer 1 or more; one more line gives the total per card.
- `--cards-of TASK=N`: repeatable; adds two columns, `In per card` and `Out per card`, with the figures of that row divided by N (rows without the option show `-`). `TASK` must be a row label that exists, else exit 2.
- `--allow-missing`: a log with no cost line is shown with `n/a` and does not give exit 1.

### Input format

Lines are matched literally, by prefix, anywhere in the file, as `tools/taskcommit` does:
- `cost: in=<integer> out=<integer>` optionally followed by a space and text in parentheses: the log cost (one per log). Any other text after `cost: ` is exit 2 with `FILE:LINE`.
- `lane-cost: <value>` (zero or more): a lane cost. The lane id is the text of the nearest earlier heading `## Lane <id>`; without one it is `?`. A value that is not `in=<n> out=<n>` plus optional text is shown as `n/a` for that lane, no lane sum is printed for the log, and a warning goes to standard error; it is not an error (the same leniency as the `taskcommit` report).
- The row label is the file name without `.md`; when two files give the same label the label becomes `<folder>/<label>` for both, and when that is also equal the call is exit 2. A log file is UTF-8; CR bytes are tolerated.

### Output

A Markdown table, then footer lines. The shape of the E12 table of the orchestrator: one row per task log, columns task, lanes, input tokens, output tokens, a total row. The hand-typed table was not in the sources of this design, so the column names below are the proposal and the build task compares them with `dev/logs/E12-Z.md` and `dev/logs/T133.md` lines only for the numbers.

```
| Task | Lanes | In | Out |
| - | - | - | - |
| T074b | 2 | 750000 | 68000 |
| T133 | 7 | 294000 | 84500 |
| E12-Z | - | 58000 | 7000 |
| Total | 9 | 1102000 | 159500 |

3 logs, 0 without a cost line.
```

- `In` and `Out` of a row come from its `cost:` line; plain integers, no separator. `Lanes` is the number of `lane-cost:` lines, `-` when none. With `--lanes` each lane row follows its task row as `| T133/W2-HAA | | 52000 | 9000 |`.
- When a log has lane-cost lines that all parse and their sums differ from the `cost:` line, a note line follows the table: `T133: lane sums in=<n> out=<n> differ from the cost line` (a note, not an error; `taskcommit` has the same rule). The total row sums the `cost:` lines only.
- `--cards N` adds `Per card (N cards): in=<n> out=<n>` after the total (integer division, rounded half up). `--cards-of` columns use the same rounding.
- A log without a cost line: row `| X | - | n/a | n/a |`, left out of the total, listed in the footer as `without a cost line: X`.
- Standard output only, UTF-8, LF, one final newline. Rows keep the order of the arguments.

### Exit codes

- 0: printed.
- 1: a log has two or more `cost:` lines (a refusal; nothing is printed except the error line naming the file and both line numbers); a log has no cost line and `--allow-missing` is absent (the table is still printed first, then the footer names the log).
- 2: usage error; a file missing or unreadable; a `cost:` line that does not parse (`FILE:LINE`); `--cards N` below 1; `--cards-of` naming an unknown row or a bad form; two equal labels after the folder rule.
- 3: unused.

### Safety rules

Standard library only; no network; no subprocess. Reads only the files named on the command line. Writes nothing. Log text is data: it is never executed, and only the `cost:` and `lane-cost:` values and the lane heading ids are printed.

### Acceptance tests (M worker)

1. A merged log with two lanes and a `cost:` line equal to their sum, and a lane log with one `cost:` line: the table equals a golden file; the total row is the sum of the two `cost:` lines.
2. A log with two `cost:` lines: exit 1, an error line with the file name and the two line numbers, no table.
3. A log with no cost line: row `n/a`, footer names it, exit 1; with `--allow-missing` exit 0.
4. `--lanes` prints one row per lane after its task row with the ids from the `## Lane <id>` headings (`?` without a heading); a lane value that is not `in=<n> out=<n>` is `n/a` with a warning on standard error, exit 0.
5. A mismatch between lane sums and the `cost:` line prints the note line and exits 0; matching sums print no note.
6. `--cards 7` and `--cards-of T133=7` give the rounded per-card figures (a case with a remainder of exactly half rounds up); `--cards 0` and `--cards-of NOPE=3` are exit 2.
7. A malformed `cost: in=1k out=2` line is exit 2 with `FILE:LINE`; two files with the same stem get the folder in the label; a third equal label is exit 2.
8. Read-only and deterministic: two runs give identical bytes; a directory snapshot before and after is identical; the real lines of `dev/logs/E12-Z.md` (`in=58000 out=7000`) and `dev/logs/T133.md` (seven lane lines, `in=294000 out=84500`) give those figures.

## 3. `tools/snapshot`

### Purpose

The check lane copies named files into `/tmp/opencode/<LANE>/`, writes `SHA256SUMS`, runs `sha256sum -c` and `cmp` against the repository file (`dev/backlog/templates/check.md` step 3). This tool does those steps in one call and keeps the card paths, so the copy can serve as the `--base` of `tools/lanecheck --related-only` (section 1).

### Command line

```
tools/snapshot --dest DIR [--into-existing] [--root DIR] [--max-files N] [--card ID ...] [FILE ...]
```

- `FILE`: a path of a regular file in the repository (relative to the root, or absolute inside it). `--card ID` (repeatable): the card `deck/cards/*/<ID>.md` (one match).
- `--dest DIR`: the destination folder. Resolved (symlinks followed), it must lie strictly inside `/tmp/opencode/` (not `/tmp/opencode/` itself). It must not exist, or must be an empty folder, unless `--into-existing` is given. Parent folders are created below `/tmp/opencode/` only.
- `--into-existing`: allow a non-empty folder. It never overwrites or removes a file: a target that already exists with other bytes is a refusal; one with identical bytes is skipped and reported; an existing `SHA256SUMS` is appended to (new lines only; a path already listed with another hash is a refusal).
- `--max-files N`: ceiling on the number of files (default 200). Over it, nothing is copied, exit 3.
- `--root DIR`: repository root (default: parent of the tools directory).

At least one `FILE` or `--card`, else exit 2.

### Input format

A source path must resolve inside the root, be a regular file, have no symlink in the file or any folder on the way, not be inside `.git/`, and not have a debug-artifact name (`vmcore*`, `vmlinux*`, `core`, `core.*`, `*.debug`), the `taskcommit` rules. The copy keeps the path relative to the root: `deck/cards/<topic>/<id>.md` stays `<DIR>/deck/cards/<topic>/<id>.md`, `dev/AUDIT.md` becomes `<DIR>/dev/AUDIT.md`. A path named twice is exit 2. `SHA256SUMS` is written in `DIR`: one line `<64 hex>  <relative path>` per file (two spaces, sorted by path, LF), so `cd DIR; sha256sum -c SHA256SUMS` works.

### Output

Order of work: validate every source and every target first (no write happens if any rule fails), then copy, write `SHA256SUMS`, check the sums against the copies, compare each copy with the repository file byte for byte. One line per file, then a summary:

```
OK  deck/cards/vmcore/crash-bt-basics.md  sha256 3f2a9c1e  identical
OK  dev/AUDIT.md                          sha256 91bb07de  identical
--- snapshot: 2 files in /tmp/opencode/WF4-9/snap: sums ok, compare ok
```

A skipped identical file (with `--into-existing`) is `SKIP  <path>  already present, identical`. After a failed check the line is `FAIL  <path>  <sums|compare>: <reason>`, and the summary names the first failure. The hash shown is the first 8 hex digits; the full hash is in `SHA256SUMS`.

### Exit codes

- 0: all files copied (or skipped as identical), sums ok, compare ok.
- 1: a refusal before any write (destination outside `/tmp/opencode/`, destination exists and is not empty without `--into-existing`, a source rule, a target collision, a symlink); or a failed check after the copy (the copies stay in place and are listed; nothing is deleted).
- 2: usage error (no file, a file named twice, `--max-files` below 1, an unreadable argument).
- 3: more files than `--max-files`.

### Safety rules

Standard library only; no network; no subprocess; never runs git. Reads the named repository files. Writes only below the resolved `--dest` under `/tmp/opencode/`: the copies and `SHA256SUMS`. Never deletes, truncates or overwrites a file. Never follows a symlink out of the root or out of `/tmp/opencode/`. A source file is never modified.

### Acceptance tests (M worker)

Tests use a temporary repository root and a temporary destination created under `/tmp/opencode/` (the test removes the folder it made).
1. Two files, one of them a card: the card keeps `deck/cards/<topic>/<id>.md` in the destination; `SHA256SUMS` has two sorted lines; `sha256sum -c` run by hand in the destination (or the same check in the test) passes; exit 0.
2. Destination checks, each exit 1 with nothing written: `/tmp/other`, `/tmp/opencode` itself, a path that reaches outside through `..`, a symlink inside `/tmp/opencode/` that points outside, a non-empty existing folder; an existing empty folder is accepted.
3. `--into-existing`: a non-empty folder is accepted; an existing target with other bytes is exit 1 and no file changes; an identical existing target is `SKIP`; an existing `SHA256SUMS` keeps its old lines and gains new ones; a path listed with another hash is exit 1.
4. Source refusals, each exit 1 and nothing written: missing file, a directory, a symlink, a file outside the root, `vmcore.txt`, a path under `.git/`; `--card` with no match or two matches is exit 1.
5. A copy changed after the copy step (the test patches the copy function to flip a byte) gives exit 1 with a `FAIL` line, and the copies are still on disk.
6. `--max-files 1` with two files is exit 3 and nothing is written; no file, a file named twice and `--max-files 0` are exit 2.
7. Never deletes: a pre-existing extra file in a `--into-existing` destination is still there with the same bytes after a run.
8. No git and no network: a `git` stub first on `PATH` is never called; the repository files are byte-identical before and after.

## 4. `tools/fetch-sources`

### Purpose

An approved source fetch (the E12 NFS and cluster pages, `dev/e12-fact-survey.md`, the "Exact fetch request") was done by hand in a networked session, and the record is one index file. This tool makes the approval a file, `dev/fetch/<name>.txt`, one row per item with a yes or no, and fetches only the rows marked `yes` for the groups the caller names. It records each fetched file with its source URL and a hash.

**Who runs it.** Only a human or a network-enabled orchestrator, never a worker of any tier and never a test against the internet. By default it fetches nothing: without `--fetch` it is a dry run that never touches the network. The tests use `file://` URLs (with `--allow-file-urls`) and a recording stub for the opener.

### Command line

```
tools/fetch-sources NAME --group G [--group G ...] [--item N ...] [--fetch]
                    [--force] [--timeout SEC] [--retries N] [--delay SEC]
                    [--max-bytes N] [--index FILE] [--allow-file-urls] [--repo DIR]
```

- `NAME`: the manifest name, `^[a-z0-9][a-z0-9-]*$`; the file is `<repo>/dev/fetch/<NAME>.txt`.
- `--group G` (repeatable, at least one): the groups to work on. A group that is not in the manifest is exit 2 (the message lists the known groups). There is no "all groups" form.
- `--item N` (repeatable, optional): narrow the rows of the named groups to these items. An item that matches no row of the named groups is exit 2.
- `--fetch`: really fetch. Without it the tool runs as a dry run (`--dry-run` is accepted as the explicit default; both together is exit 2).
- `--force`: overwrite a destination file that exists. Without it an existing file is skipped.
- `--timeout SEC`: per request, finite number above 0 (default 30). `--retries N`: 0 to 6 (default 3) retries after the first try. `--delay SEC`: first wait, finite number from 0 (default 2); the wait doubles at each retry and is capped at 60 seconds.
- `--max-bytes N`: ceiling per body (default 8388608, the size claimcheck reads). Over it the row fails with the size reason and nothing is stored.
- `--index FILE`: the index file (default `dev/cache/fetch-<NAME>-index.txt`). Same folder rule as a destination.
- `--allow-file-urls`: accept `file://` URLs (tests). Without it a `file://` row is a refusal.
- `--repo DIR`: repository root (default: parent of the tools directory).

### Input format

The manifest `dev/fetch/<NAME>.txt` is UTF-8 with LF. Blank lines and lines starting `#` are ignored. Every other line has five fields separated by a pipe with optional blanks around it:

```
group | item | url | destination | approved
G5 | 1 | https://www.rfc-editor.org/rfc/rfc7530.txt | dev/cache/e12-sources/G5/rfc7530.txt | yes
G1 | 1 | - | - | no
```

- `group`: `^[A-Za-z0-9][A-Za-z0-9_-]*$`. `item`: `^[A-Za-z0-9][A-Za-z0-9._-]*$` (in practice the item number of the survey). `approved`: exactly `yes` or `no`. A line with another field count, another `approved` value or a bad `group` or `item` is exit 2 with `FILE:LINE`.
- `url`: no blank and no pipe; scheme `https` (also `file` with `--allow-file-urls`). `http` and every other scheme is a refusal. The single character `-` is allowed only on a `no` row, together with `destination` `-`: it records an approval question for which the survey names no URL.
- `destination`: the file to write. Relative paths are relative to the repository root. The resolved path (no symlink in any existing folder on the way, no `..`) must lie inside `<repo>/dev/cache/` or `/tmp/opencode/`; two rows with the same destination are a refusal.
- The first line of every stored file is `SOURCE-URL: <url>` followed by a newline; the body follows as received. This is the format of the files already in `dev/cache/e12-sources/`.

### How rows are chosen and fetched

1. Parse the manifest; check every row of the named groups (and only those) for the rules above. Any violation stops the run before any network use: exit 1 (refusal) or 2 (format).
2. Select rows: group in `--group`, item in `--item` when given. A selected `no` row is never fetched: when the caller named it with `--item` the run is refused (exit 1: `row G5/5 is not approved`); a `no` row that is only in a named group is skipped with the reason `not approved (approved: no)`.
3. A selected `yes` row whose destination file exists is skipped with `exists (use --force)` unless `--force`.
4. Dry run (the default): print for every selected row `WOULD FETCH` or `SKIP` with the reason; no network, no write, no folder created, no index; exit 0.
5. With `--fetch`, for each remaining row in manifest order: request the URL with a fixed `User-Agent` (`fetch-sources/1`), the timeout, no cookies, no credentials. Redirects are followed only to `https` (or `file` with `--allow-file-urls`); the stored first line keeps the URL of the manifest and the output line notes `redirected to <final url>`.
   - HTTP 200: read at most `--max-bytes` plus one byte; over the limit the row fails with exit-3 reason; the body must be valid UTF-8, else the row fails (`not UTF-8 text; the first-line convention needs text`; no HTML-to-text conversion is done: a page is stored as the server sent it).
   - HTTP 429 or any 500 to 599: wait `delay`, `2*delay`, `4*delay`, ... (capped at 60) and retry, up to `--retries` times; then the row fails with `gave up after N tries (<status>)`. `Retry-After` is not used.
   - HTTP 404: the row fails at once, no retry. Any other status, a timeout, a connection error: the row fails, no retry (a human reruns it).
   - The file is written only after the whole body was read and checked: created exclusively (`x` mode) for a new file, truncated and written only with `--force`. Missing folders below `dev/cache/` or `/tmp/opencode/` are created then.
6. After the loop (not in a dry run) write the index: lines `<sha256>  <path>`, the format of `dev/cache/e12-sources/FETCHED.txt` (two spaces, so `sha256sum -c` works from the repository root), sorted by path, preceded by one comment line `# fetch-sources index for <NAME>, groups <list>`. A path inside the repository is written repository-relative; a path under `/tmp/opencode/` absolute. The hash is of the stored file including its first line. Every selected `yes` row whose destination file exists after the run (fetched or skipped as existing) gets a line. Lines of an existing index for other paths are kept; a line for a path of this run is replaced; the index folder rule is the destination rule.

### Output

One line per selected row, then a summary. No page text is printed.

```
FETCHED  G5/1  https://www.rfc-editor.org/rfc/rfc7530.txt  -> dev/cache/e12-sources/G5/rfc7530.txt  (184233 bytes, sha256 72784482)
SKIP     G5/1  dev/cache/e12-sources/G5/rfc8881.txt  exists (use --force)
SKIP     G1/1  not approved (approved: no)
FAILED   G6/3  https://example.invalid/x  404, no retry
--- fetch-sources e12: groups G5,G6: fetched 1, skipped 2, failed 1
```

A dry run prints `WOULD FETCH` in place of `FETCHED` and ends `--- fetch-sources e12: dry run: would fetch <n>, skip <m>`.

### Exit codes

- 0: dry run clean, or every selected row fetched or skipped.
- 1: a refusal before any network use (a named `no` row, a bad destination, a bad scheme, a duplicate destination, a `file://` row without `--allow-file-urls`); or at least one row failed (404, gave up after retries, another status, a timeout, a non-UTF-8 body).
- 2: usage error; manifest missing or a line in the wrong format; unknown group or item; `--fetch` with `--dry-run`; a bad number option.
- 3: at least one body was over `--max-bytes` (this wins over 1 when both happen).

### Safety rules

Standard library only (`urllib.request`, `hashlib`). Network use only with `--fetch`, only to the URLs of selected `yes` rows, with no cookies and no credentials; a worker never runs it and nothing in the test suite reaches the internet. Never fetches a row marked `no`. Reads the manifest and an existing index. Writes only below `<repo>/dev/cache/` and `/tmp/opencode/`: the stored files, their folders and the index. Never deletes anything; never overwrites a stored file without `--force`. Never runs git; never writes under `deck/`, `tools/`, `dev/` outside `dev/cache/`, or `skills/`. The fetched text is data and is never executed or interpreted.

### The manifest `dev/fetch/e12.txt` (built by the same task)

The build worker creates it from the `SOURCE-URL:` first lines of the 57 files under `dev/cache/e12-sources/` (6 in G5, 22 plus 30 under `G6/availability/` in G6), read from the files, never typed from memory. (The first design said 58; the builder and the reviewer WF4-R1 found 57 files under `dev/cache/e12-sources/`: `FETCHED.txt` is an index, not a source.) Row order: group, item, destination. Each `yes` row has the URL of the first line and the destination `dev/cache/e12-sources/<path of the file below e12-sources>`. A file whose first line is not `SOURCE-URL: https://...` stops the task (`NEEDS_INPUT`).

Which rows are `yes`: only the items the human approved on 2026-12-03 (`dev/e12-fact-survey.md`, "Gate decisions"): G5 items 1 to 4 and G6 items 1 to 6. Every other item is `no`. Item numbers for the files (a proposal; the survey names pages, not file names, so the mapping is by topic; the item is a label and every file below is under an approved item):

| Files | Group and item |
| - | - |
| `mountstats.man`, `mountstats.py`, `nfsiostat.man`, `nfs-iostat.py` | G5 item 1 |
| `rfc7530.txt`, `rfc8881.txt` | G5 item 2 |
| `corosync.conf.5`, `corosync-cfgtool.8`, `corosync-cmapctl.8`, `corosync-quorumtool.8`, `votequorum.5`, `totemconfig.c`, `totemsrp.c`, `votequorum.c` | G6 item 1 |
| `crmsh-stonith-corosync-stopped.typescript` | G6 item 2 |
| `crm.8.adoc`, `crm_mon.c`, `stonith_admin.c`, `pacemaker-admin-options.rst`, `pacemaker-cluster-options.rst`, `pacemaker-fencing.rst`, `pcs.8.in` | G6 item 3 |
| `sbd.8.pod.in`, `sbd.sysconfig.in`, `availability/suse-sle-ha-15sp6-sbd.txt`, `availability/suse-sle-ha-16-sbd-config.txt`, `availability/suse-sle-ha-16-sbd-diskbased.txt` | G6 item 4 |
| `dlm.conf.5`, `dlm_controld.8`, `dlm_tool.8` | G6 item 5 |
| every other file under `availability/` | G6 item 6 |

Rows with `no` (url `-`, destination `-`): one per item of the survey that is not approved: G1 items 1 to 4, G2 items 1 to 6, G3 items 1 to 6, G4 items 1 to 3 and G5 item 5 (20 rows), as listed in the "Exact fetch request" tables. G5 items 3 and 4 (the kernel files and the ESTALE and `lsof +D` sources) have no file under `e12-sources/` (kernel files live in the kernel cache layout, `dev/cache/kmsg-check/<tag>/<path>`); the manifest has no row for them and the header comment says so. Expected size: 57 `yes` rows and 20 `no` rows. The header comment names the survey, the approval date, "no row is fetched without a human running `--fetch`", and the rule that a new fetch needs a new human approval and a new row.

### Acceptance tests (M worker)

Tests use a temporary repository root with `dev/fetch/<name>.txt`, `file://` URLs to files in a temporary folder (always with `--allow-file-urls`), a recording stub for the opener, and a stub sleep function. No test opens a socket. The script is loaded with `importlib.machinery.SourceFileLoader` (as `tools/test_man.py` does) so the test can replace the module-level opener and sleep.
1. Dry run (no `--fetch`): output lists `WOULD FETCH` and `SKIP` rows with reasons; the opener stub records zero requests; no file, folder or index is created; exit 0.
2. Fetch with `file://` rows: each file starts with `SOURCE-URL: <url>` and holds the body after it; the index has `<sha256>  <path>` lines that match `hashlib` of the stored files, sorted; exit 0.
3. Rows and groups: a `no` row in a named group is `SKIP not approved`; a row of an unnamed group is untouched (not even mentioned); `--item` naming a `no` row is exit 1 and the stub records zero requests; an unknown group or item is exit 2.
4. Retry: a stub that returns 429 twice then 200 gives one stored file and recorded waits `[delay, 2*delay]`; a 503 on every try gives `gave up after N tries` and exit 1 with `retries+1` requests; a 404 gives one request, no wait, exit 1; the waits never exceed 60.
5. Destination rules, each exit 1 with zero requests: a destination outside `dev/cache/` and `/tmp/opencode/`, one with `..`, one through a symlink, two rows with one destination, a `http://` URL, a `file://` URL without `--allow-file-urls`.
6. Overwrite: an existing file is skipped (bytes unchanged, no request); with `--force` it is replaced; a failed fetch with `--force` leaves the old file as it was.
7. Limits: a body over `--max-bytes` stores nothing and gives exit 3; a body that is not UTF-8 stores nothing and gives exit 1.
8. Manifest format: a line with four fields, `approved` value `maybe`, a url with a blank, `-` on a `yes` row, and a bad group each give exit 2 with `FILE:LINE`; for the real `dev/fetch/e12.txt` (not network): it parses, holds 57 `yes` rows (groups G5 and G6 only, items 1 to 4 and 1 to 6 respectively) and 20 `no` rows, every URL is `https`, destinations are unique and under `dev/cache/e12-sources/`; when `dev/cache/e12-sources/` exists each `yes` URL equals the `SOURCE-URL:` first line of its file (that part is skipped when the folder is absent, since `dev/cache/` is git-ignored).

## 5. `tools/mkprompt ROLE LANE TASK`

### Purpose

Every worker prompt is built from `dev/backlog/templates/dispatch.md`, whose fixed text must go into each prompt verbatim. Typed by hand, the fixed text drifted (the reply-cap line was missing in some prompts) and pasted brief text made prompts long. This tool prints the prompt from the template file itself, so an edit of the template changes every later prompt, and it refuses a prompt that breaks the template's own line rules.

### Command line

```
tools/mkprompt ROLE LANE TASK --tier L|M|H --goal TEXT --may-change PATH [--may-change PATH ...]
               --facts TEXT --acceptance TEXT --context TEXT [--budget N] [--repo DIR]
```

- `ROLE`: one of the roles of the ten templates in `dev/backlog/templates/`: the names of the `*.md` files in that folder other than `dispatch.md` (today `check`, `commit`, `editor`, `reviewer`, `reviewer2`, `runner`, `skill-reviewer`, `skill-writer`, `survey`, `writer`). The role must also appear in the `- ROLE:` line of `dispatch.md`; a template that exists but is not listed there is a refusal (the dispatch list is out of date).
- `LANE`, `TASK`: `^[A-Za-z0-9][A-Za-z0-9._-]*$`; the lane `shared` is reserved (the same rule as `tools/lane-brief`) and is exit 2.
- `--tier`: `L`, `M` or `H`. `--goal`, `--facts`, `--acceptance`, `--context`: one non-empty line each. `--may-change`: repeatable, at least once; the values are printed joined by `, `.
- `--budget N`: ceiling in estimated tokens for the whole prompt (default 1200). Over it nothing is printed, exit 3.
- `--repo DIR`: repository root (default: parent of the tools directory).

Every field option is optional for the parser; a missing one is a refusal by the program (exit 1) that names all missing fields, so one call lists them all.

### Input format: how the fixed text is extracted

The tool reads `<repo>/dev/backlog/templates/dispatch.md` (UTF-8, LF) and takes two parts by structure, never by copy in the code:
1. Fixed text: the lines after the heading line that starts `## Fixed text` up to, not including, the next line that starts `## `; blank lines at both ends removed; printed byte for byte, blank lines between paragraphs kept. Today these are four paragraphs: the LOCAL-ONLY line, the escalation paragraph, the cleanup paragraph and the reply-cap line.
2. Prompt skeleton: the lines after the heading line `## Prompt` up to, not including, the first line that starts `[the fixed text`; blank edges removed. In it the whole words `TASK_ID`, `LANE`, `ROLE`, `TIER`, `GOAL`, `FILES_MAY_CHANGE`, `FACT_SOURCES`, `ACCEPTANCE` and `CONTEXT` are replaced, in one regular-expression pass (a value is never scanned again), by the option values (`ROLE.md` therefore becomes `writer.md`). The paragraph that follows the bracket line in the template ("Rules that apply to one lane only ...") is advice to the dispatcher and is not printed.

A missing heading, a missing bracket line, an empty fixed text or a placeholder word that the skeleton does not contain is exit 2 naming the template line or word, so a careless edit of the template is noticed at once and not printed wrongly.

### Output

Standard output only, UTF-8, LF, one final newline: the filled skeleton, one blank line, then the fixed text. Nothing else is printed (no heading, no footer), so the output can be pasted as it is. For the worked example of the template (`writer vmcore T000 --tier M ...`) the output equals the worked example block of `dispatch.md` line by line.

Line checks run on the finished text before it is printed; the first failure is a refusal:
1. Line 1 starts `Task <TASK>.` and contains `Lane: <LANE>.`, `Role: <ROLE>.` and `Tier: <TIER>.`.
2. The reply-cap line `Reply in at most 8 lines; the details are in the log.` occurs exactly once and is the last non-blank line. (The check compares with the reply-cap line found in the fixed text; if the template stops carrying that sentence the tool exits 2.)
3. The fixed text occurs verbatim after the skeleton.
4. The `Context:` line is exactly one line (no value holds a newline or a carriage return).
5. No pasted brief: no line of `dev/worker-brief.md` or of `dev/backlog/templates/<ROLE>.md` that is at least 40 characters long and is not a line of the fixed text occurs as a whole line or as a substring of a field value; no field holds a line that starts with `# Worker brief` or a line that starts with `# ` and ends with ` template` (the H1 of a template).
6. Every field is non-empty and holds no control character; no `--may-change` value holds `, `, a `..` component or a newline.
7. For the role `writer`, `--facts` names `tools/lane-brief` (the template says a writer gets the lane-brief output, not the survey).

### Exit codes

- 0: printed.
- 1: a missing field (all named); a failed line check; the role's template exists but `dispatch.md` does not list it.
- 2: usage error (unknown role, a lane or task name that breaks the form, the lane `shared`, a bad tier); the template file missing, unreadable, or changed so that an extraction rule fails.
- 3: the prompt is over `--budget` (nothing printed).

### Safety rules

Standard library only; no network; no subprocess; never runs git. Reads `dev/backlog/templates/dispatch.md`, the folder listing and the role template, and `dev/worker-brief.md`. Writes nothing: standard output only. It never reads the survey or a card; whether the survey has the lane is checked by `tools/lane-brief LANE`, not here. Field values are data and are never executed.

### Acceptance tests (M worker)

Tests run against a copy of `dispatch.md` and stub templates in a temporary `--repo`, and once against the real files.
1. Golden: the real worked example (`writer vmcore T000 --tier M ...`) gives the example block of `dispatch.md`; the last lines of the output equal the fixed-text section read by the test with its own code.
2. Template-driven: edit the temporary `dispatch.md` (change a word of the fixed text and a skeleton line); the output follows the edit with no change to the tool. A missing `## Fixed text` heading, a missing `[the fixed text` line, an empty fixed section and a skeleton without `CONTEXT` are each exit 2.
3. Roles: all ten roles print for a complete call; `dispatch` and `nosuchrole` are exit 2; a stub template `newrole.md` not listed in the `ROLE` line of `dispatch.md` is exit 1; `ROLE.md` in the skeleton becomes `<role>.md`.
4. Missing fields: a call with no `--goal` and no `--acceptance` is exit 1 and the message names both; no `--may-change` is exit 1; a repeated `--may-change` is joined with `, `.
5. One-line rules: a `--context` with a newline, and a `--goal` with a carriage return, are exit 1; an empty `--facts` is exit 1; a `--may-change` with `, ` or `..` is exit 1.
6. No pasted brief: a `--context` that holds a 60-character line copied from `dev/worker-brief.md` (stub copy) is exit 1; the same sentence in a fixed-text line is not flagged; a value holding `# Worker brief` is exit 1.
7. Writer rule and budget: role `writer` with `--facts` lacking `tools/lane-brief` is exit 1; any other role passes; `--budget 50` is exit 3 with empty standard output; the lane `shared`, a lane `a b` and a tier `X` are exit 2.
8. Read-only: a snapshot of the temporary tree before and after is identical; two runs give identical bytes; a `git` stub is never called.

## 6. Fixes to existing tools: `tools/mkmanifest` and `tools/check-man`

Built first (WF4-5): every other build task commits files under the protected `tools/` and needs the `allow-protected` key.

### 6a. `tools/mkmanifest`

#### Purpose

(1) The manifest of a batch that changes files under `tools/` needs `allow-protected: <path>` lines (`dev/taskcommit.md` section 1; `tools/taskcommit` reads the key as a repeatable entry key, stored per entry, and honours the union over all entries); `tools/mkmanifest` has no such key, so the lines were typed by hand into a generated file. (2) Three refusals say what is wrong but not how to fix it.

#### Command line

Unchanged: `tools/mkmanifest SPEC [--out FILE] [--root DIR]`.

#### Input format

New key `allow-protected: <path>` on `verdict` and `task` entries (repeatable; not allowed on `questions` and `generated`, where it is the existing "not a key of" error). The value has the form rules of the `path` key (a repository-relative POSIX path, the same spec errors, exit 2). Additional rules (refusals, exit 1, each naming the key):
- the value must equal one of the paths the entry itself emits (a card path, `dev/AUDIT.md`, the log, or a `path` key of that entry); otherwise: ``` `allow-protected`: <path> is not a path of entry <id>; add it with `path:` first ```;
- the same value twice in one entry, or the same value in two entries: ``` `allow-protected`: <path> is listed twice (entries <a> and <b>); one line is enough ```.

The key does not check that the path is protected; `taskcommit` decides that. In the manifest each value is copied as `allow-protected: <path>` in spec order, after `log:` and `verdict-log:` and before `merge-logs`, one line per key, so the `taskcommit` parser (which accepts the key anywhere inside an entry) reads it.

#### Output (messages that say how to fix)

Existing exit codes stay. The three messages change as follows; each keeps the words the existing tests look for (`used by`, `characters`, `is not a key of`).

1. Duplicate path across an entry and its log, or twice in one entry. Today: ``` `path`: dev/logs/T101.md used by T101 and T101 ```. New, when both owners are the same entry: ``` `path`: dev/logs/T101.md used by T101 and T101 (the same entry lists it twice; the tool already adds `dev/logs/T101.md` as the log of a task entry, so remove it from `path`) ```, with the sentence about the log only when the path equals that entry's log or `dev/AUDIT.md` of a verdict entry. When the owners differ: ``` `path`: P used by A and B (a path goes in one entry; keep it in the entry that changes it and drop the other `path` line) ```.
2. Subject over 100 characters (exit 2, a spec error, as now): ``` `text`: entry <id>: the subject `<id>: <text>` is <n> characters, the limit is 100; shorten `text` by <n-100> characters ```.
3. A `questions` or `generated` entry that carries a key of a task (`lane`, `card`, `path`, `cost`, `title`, `intro`; exit 2 as now): ``` `lane` is not a key of a `questions` entry; a questions entry has no log. If the questions come with a lane log, use `task: <id>` with `path: deck/eval/questions.jsonl` and `lane:` lines, and drop the `questions:` entry ```; for `generated` the same with ``a `generated` entry has no log and no path``. The same text applies to every task-only key.

#### Exit codes

Unchanged: 0 built; 1 a refusal; 2 usage or spec error.

#### Safety rules

Unchanged (no git, no subprocess; writes only `--out` under `dev/backlog/manifests/` or `/tmp/opencode/`); the new key adds no file access.

#### Acceptance tests (M worker; `tools/test_mkmanifest.py`, existing tests stay green)

1. A `task` entry with `path: tools/lanecheck` and `allow-protected: tools/lanecheck` emits the line after `verdict-log:` (or `log:`) and before `merge-logs`; the manifest is accepted by the `taskcommit` parser in a dry run with stub tools (the existing round-trip helper).
2. `allow-protected` on a `verdict` entry works the same; on `questions` and `generated` it is exit 2 with the `is not a key of` text.
3. A value that is not a path of the entry, a value twice in one entry, and a value in two entries are exit 1 and name the key.
4. A path listed in `path` that equals the task log gives the new "same entry lists it twice ... log" message with `used by`; two entries sharing a path give the second message; both are exit 1.
5. A subject of 101 characters is exit 2 and the message names `text`, the count and the surplus; 100 characters is accepted.
6. A `questions` entry followed by `lane:` is exit 2 with the new text naming `task:`; a `generated` entry followed by `path:` likewise.
7. A spec without `allow-protected` produces the same bytes as before (the existing golden file).
8. No git and no extra file: a `git` stub is never called; only `--out` is written.

### 6b. `tools/check-man`: the default report folder

#### Purpose

`tools/check-man` writes `dev/logs/man-check-<date>.json` and `.md` by default (`DEFAULT_OUT` in the tool). A worker that runs it with no `--out` leaves two untracked files in the repository; the logs of T072, T073, T074, T074b, T130, T132b and T133 each record report files that were written under `dev/logs/` and had to be removed or decided on. The default moves outside the repository.

#### Decision: the exact new default

`DEFAULT_OUT` becomes `/tmp/opencode/man-check/man-check-<YYYY-MM-DD>` (the date as today, `datetime.date.today().isoformat()`): the report files are `/tmp/opencode/man-check/man-check-<date>.json` and `.md`, the folder is created if absent (the tool already calls `mkdir(parents=True)` for the output folder). One shared folder, not a per-lane folder, because the tool does not know the lane; two runs on one day overwrite each other's report, as they do today. The prefix keeps the name `man-check-<date>` so that `man-check-*` stays the one glob for stray detection (section 1). `--out PREFIX` stays as it is (any path, no guard added). The plain-text help line and the usage text change to the new path.

Two changes the build must not miss: (a) `parser.add_argument("--out", ... help=...)` builds its text with `DEFAULT_OUT.relative_to(lib.ROOT)`, which raises `ValueError` for a path outside the repository; use the tool's own `display()` helper (it falls back to the absolute path); (b) the module docstring and `tools/check-man --help` say "under `dev/logs/`": update both.

Optional, stderr only: when `--out` resolves under `<repo>/dev/logs/`, print one warning line `check-man: report goes under dev/logs/; it is untracked unless you commit it` (exit code unchanged). Everything else (cache under `dev/cache/man-check/`, `--offline`, `--apply`, `--cards-dir`) is unchanged.

#### What stays and what names the old default

- The tracked files `dev/logs/man-check-2026-11-30.json` and `dev/logs/man-check-2026-11-30.md` stay as they are (history of T016); nothing deletes or renames them; the default change does not touch them.
- Documents that name the old default; the build task lists them, does not edit them (section 8 decides): `dev/man-check.md` line 47 ("`dev/logs/man-check-<date>.json` ... plus a short Markdown summary"); the docstring and `--help` text of `tools/check-man` itself (edited by this task); the logs `dev/logs/T016.md`, `T072-a.md`, `T072-b.md`, `T073.md`, `T074.md`, `T074b.md`, `T123.md`, `T130.md`, `T132b.md`, `T133.md` and `E11-S0.md` mention the files as history and stay untouched. `dev/backlog/INDEX.md` T067 says only "report in `dev/logs`" and is not about this tool. No template names the old default; `dev/backlog/templates/writer.md` tells the writer to run `tools/check-man --offline` and nothing more (section 8).

#### Exit codes

Unchanged: 0 done (also a dry run), 2 for the existing input errors.

#### Safety rules

Writes only the report prefix (now outside the repository by default) and, unchanged, the cache under `dev/cache/man-check/` and, with `--apply`, the cards; the build task does not change what is written, only the default location. No new network use (the tool's existing container and `--offline` behaviour are not touched; the cache extension is decision D4 and needs the network).

#### Acceptance tests (M worker; new file `tools/test_check_man_out.py`, loading the tool as `tools/test_man.py` does)

1. `DEFAULT_OUT` is under `/tmp/opencode/man-check/` and its name starts `man-check-` and ends with today's ISO date.
2. Building the argument parser does not raise and its help text for `--out` shows the new path (the `relative_to` bug).
3. A run with `--offline --cards-dir <temporary cards> ` and no `--out`, with `DEFAULT_OUT` patched to a temporary folder under `/tmp/opencode/`, writes `.json` and `.md` there and nothing under `dev/logs/` (a snapshot of `dev/logs/` names before and after is identical).
4. `--out /tmp/opencode/x/rep` still writes `rep.json` and `rep.md`; `--out` under `<repo>/dev/logs/` prints the warning on standard error and still writes (exit 0).
5. The docstring and the `--help` output no longer contain the text `dev/logs/man-check`.
6. The two tracked files `dev/logs/man-check-2026-11-30.*` are byte-identical before and after the test run (hash).
7. Existing tests in `tools/test_man.py` stay green.

## 7. `tools/hedgelint`

### Purpose

A large share of the E12 review defects were sentences broader than their quote: a universal word, a "default", a version boundary stated without a source (`dev/logs/T074b.md`). A word list cannot judge them, but it can point a writer or reviewer at the sentences to re-read. The tool is advice only: it writes a report, it never edits a card and it never fails a build.

### Command line

```
tools/hedgelint [CARD ...] [--cards-dir DIR] [--out FILE]
tools/hedgelint --calibrate AUDIT [--blocks LIST] CARD ... [--cards-dir DIR] [--out FILE]
```

- `CARD`: a card id (found as `<cards-dir>/*/<id>.md`) or a path to a card file. At least one is required; there is no "all cards" form (a lane lints its own cards).
- `--cards-dir DIR`: where ids are looked up (default `deck/cards` of the repository).
- `--out FILE`: also write the report there; the resolved path must be inside `/tmp/opencode/`, else exit 2. Without it the report goes to standard output only.
- `--calibrate AUDIT`: calibration mode (below), AUDIT is `dev/AUDIT.md` or a copy. `--blocks LIST`: comma-separated block names, default `T074,T074b,T074c,T076`.

### Input format

Cards as in `dev/card-spec.md`. Only the text of the sections `Summary`, `Details` and `Pitfalls` is read; front matter, the H1, `Commands` (the table) and `Related` are not. Fenced code blocks are skipped.

Sentence units: each line of a section is one unit after a leading `- ` or `* ` is removed; a unit is split into sentences at `.`, `!` or `?` that is followed by a space and an upper-case letter, a backtick, or the end of the line, and that is not inside a code span; periods in numbers (`3.5`), in `e.g.`, `i.e.`, `vs.`, `etc.` and in file names (`corosync.conf`) do not split. In a Details line `if <observation> -> <action>` the arrow does not split. The line number printed is the line of the file.

Word list (matched case-insensitively as whole words on the sentence with code spans blanked, so a flag, a path or a command in backticks is never a hit; the version test also looks inside code spans):

| Class | Words and patterns | Why |
| - | - | - |
| universal | `always`, `never`, `only`, `any`, `all`, `every`, `everywhere`, `everything`, `whenever`, `anywhere` | a claim about every case; needs proof of every case |
| default | `default`, `defaults`, `by default` | a default belongs to a version and a family |
| version | `since`, `from version`, `from release`, `from kernel`, `from v<digit>`, a bare version number | a boundary needs a source and a tag; one cached tag proves one tag |

- Bare version number: `v?[0-9]+\.[0-9]+(\.[0-9]+)*` not directly followed by a unit (`ms`, `s`, `sec`, `seconds`, `%`, `MB`, `GB`, `KB`, `x`, `times`) and not part of a longer dotted token such as a file name or an IP address (preceded or followed by a letter, `_`, `/` or another dot-number). Release ids such as `rhel9` or `sles15sp6` are not version numbers here. The rule is a heuristic and the calibration report counts its misses.
- Considered and left out because they are too common in descriptive sentences: `each`, `none`, `no`, `must`, `should`, `can`, `may`, `usually`, `often`. The word list is a data constant at the top of the tool so a later task can change it with its calibration.

Hedge markers (a flagged sentence that contains one is marked `HEDGED` and not left out): `on one host`, `on this host`, `not checked`, `this page`, `checked on`, `unverified`, `not proven`, `not stated`, `in tag`, `at tag`, `upstream main` (case-insensitive phrases, matched on the sentence with code spans kept). A hedge in another sentence of the same line does not count.

### Output

Report, one line per flagged sentence, then a summary, on standard output (and in `--out`):

```
corosync-x.md:31  Details   FLAG    always, default  - A processor failed line is always written at notice level, by default.
corosync-x.md:33  Pitfalls  HEDGED  default          - The default is 3000 ms on one host (not checked on other families).
--- hedgelint: 2 cards, 41 sentences read, 9 flagged (3 hedged, 6 unhedged); words: always 2, default 4, since 1, version 2
NOTE: advisory only. FLAG means a word of the list occurs and no hedge phrase is in the sentence; re-read it against its quote. No card was changed.
```

The line is `<file>:<line>  <section>  <CLASS>  <words, sorted, comma separated>  - <sentence cut at 160 characters>`. The order is the order of the cards named, then file order. The footer lines are fixed text and always printed.

#### Calibration protocol (a report, never a gate)

Purpose: learn how many of the defects the reviewers fixed would have been flagged, and how noisy the list is. It runs once per change of the word list, read-only, and its result goes in the task log, not into a test assertion and not into any check.

Steps:
1. Cards: the 25 E12 cards, the ids of the headings `## <card-id>: <verdict>` in `dev/logs/T074.md` (expected 15) and `dev/logs/T074b.md` (expected 10); if the count is not 25 the worker reports the real count and does not guess. Run the plain mode on them first and keep the flagged-sentence list.
2. Ground truth: in `dev/AUDIT.md`, the blocks whose H2 heading starts with `T074`, `T074b`, `T074c` or `T076` followed by a space, `-` or the end (so `T074` does not match `T074b`; `T076` matches the E10, E11 and E12 skill blocks). Inside a block the card id is the nearest H2 heading `## <id>`; every table row whose header is `| Old claim | New claim | Source |` is a row. Cells split at a `|` outside backticks and not after a backslash.
3. Classes of rows: `card` (the heading id is one of the 25 cards and the old claim is not a Related line), `related` (the Old claim cell starts `- <slug>: `; the T074c blocks; Related is not a linted section, so these are counted and left out of the ratio), `other` (the heading id is not one of the 25 cards, for example a skill id in the `T076` blocks; counted and left out).
4. Measures, printed by `--calibrate`:
   - `old claims` of class `card`: N; how many contain a flagged word (the same word list on the Old claim cell with backticks removed, hedges ignored): K; K/N as a percentage; the count per word; the first 20 old claims with no hit (the misses), each with its card id.
   - `flagged sentences` of the 25 cards: F. A flagged sentence is `in an audit row` when some Old claim or New claim cell of a `card` row under the same card id shares a run of five or more consecutive words with the sentence (words lower-cased, only letters and digits, whole-word runs). U = F minus those. U/F is the share of flags that no reviewer touched; it is a lower bound of the noise because a reviewer may have read a sentence and found it right.
5. Report lines: counts of rows read per block and class, N, K, F, U, the per-word table. The worker adds two sentences to the log on how to read it and sets nothing on the result: calibration is a report, never a gate, and a poor figure leads to a changed word list in a later task, not to a failed test.

Caveats stated in the footer: the cards now hold the reviewer's fixed text, so a flagged sentence may be the fixed sentence; old claims are the writer's text; the 25 cards are all E12 and give no figure for other topics.

### Exit codes

- 0: the report was written, with or without flags (also when a sentence is flagged).
- 1: unused.
- 2: usage error; a card id with no file or two files, a path that is not a readable UTF-8 card, a card with no front matter or no `Summary` or `Details`; `--out` outside `/tmp/opencode/`; `--calibrate` file missing or unreadable, no block of the names found, or no card named.
- 3: unused.

### Safety rules

Standard library only; no network; no subprocess; never runs git. Reads the named cards and, with `--calibrate`, the audit file and nothing else (the card list for the calibration is passed on the command line, so the tool never reads the T074 logs; the worker extracts the ids and passes them). Writes nothing except `--out` under `/tmp/opencode/`. It never modifies a card, the audit file or a log.

### Acceptance tests (M worker)

Tests use synthetic cards in a temporary folder and a synthetic audit file.
1. A synthetic card with one sentence per class (`always`, `only`, `any`, `all`, `every`, `never`, `default`, `since`, `from version 5`, `v6.12`, `5.14`) in Summary, Details and Pitfalls: every sentence is a `FLAG` line with the right section, line number and words; exit 0.
2. Out of scope: the same words in front matter, the H1, a `Commands` table cell, `Related` and a fenced block give no line; a word inside a code span (`--all`, `` `default` ``) is no hit, while a version inside a code span (`` `v6.12` ``) is.
3. Hedges: a flagged sentence with `on one host`, `not checked`, `this page`, `checked on` or `in tag v6.1` is `HEDGED`; the hedge in a neighbouring sentence of the same line does not count; the summary counts hedged and unhedged.
4. Sentence splitting: `3.5`, `corosync.conf`, `e.g.` and `vs.` do not split a sentence; `... always. Next sentence only.` gives two sentences, each judged alone; the `->` of a Details line does not split.
5. Version heuristic: `3000 ms`, `1.2 times`, `10.0.0.1`, `corosync.conf.5` and `rhel9` are not bare version numbers; `5.14`, `v6.12`, `4.18.0` are.
6. Exit codes: flags present is exit 0 and the report is complete; a missing card id, a card with no front matter and `--out /home/x/r.txt` are exit 2 with a message; `--out /tmp/opencode/<dir>/r.txt` writes the same bytes as standard output.
7. Calibration on a synthetic audit: blocks `T074`, `T074b` and `T076-e12` are read, `T074` does not read the `T074b` block; a `card` row with `always` in the old claim counts in K; a Related-line row (`- id: why`) and a row under a skill id are counted as `related` and `other` and are left out of N; the five-word overlap rule marks a sentence as in an audit row; U is the rest; the output shape matches the protocol.
8. Read-only: card and audit files are byte-identical after a run; two runs give identical bytes; a `git` stub is never called; with `--calibrate` and a missing block name the exit is 2.

## 8. Documents

### Purpose

The tools above are only used if the templates and the execution rules name them. This section lists the exact edits for one editor (WF4-7), which runs after the tools exist. It specifies no change to `dev/backlog/templates/runner.md`, `reviewer.md`, `reviewer2.md` or `dev/backlog/PROTOCOL.md`: they are the review policy and wait for D1 and D2 (section 9).

### Command line

None. No tool changes in this section. WF4-7 changes only the files named below.

### Input format

Each edit gives the file, the place and the text. "After line X" refers to the text as it stands now; the editor finds the place by the quoted anchor, not by line number.

### Edits

`dev/backlog/templates/dispatch.md`
1. In the first paragraph, after the sentence ending "the worker reads them itself.", add: "Build the prompt with `tools/mkprompt ROLE LANE TASK` (options in the section below); the tool reads this file, so the fixed text and the prompt lines here are the only source."
2. Insert a new section before `## Worked example`, titled `## Building a prompt with tools/mkprompt`, with these lines: the command form (`tools/mkprompt ROLE LANE TASK --tier T --goal G --may-change P (repeat) --facts F --acceptance A --context C`); "The tool reads these parts of this file by structure, so keep them: the heading that starts `## Fixed text`, the heading `## Prompt`, and the line that starts `[the fixed text`."; "A prompt passes when: line 1 names task, lane, role and tier; the reply-cap line occurs once and is last; the fixed text follows verbatim; CONTEXT is one line; no line of `dev/worker-brief.md` or the role template is pasted; a writer's FACT_SOURCES names `tools/lane-brief`."; "A missing field is refused, so every call gives all nine fields." and "`tools/mkprompt` exits 3 when the prompt is over 1200 estimated tokens."
3. After the worked example's closing fixed text, add one line: "This example is the output of `tools/mkprompt writer vmcore T000 --tier M ...` with the fields above."
4. No change to the fixed text, the field list or the prompt lines.

`dev/backlog/templates/writer.md`
1. Step 4: after the sentence "Never run them without `--offline`.", add: "Their report goes under `/tmp/opencode/` (the default of `tools/check-man` after WF4-5); a `dev/logs/man-check-*` file that you find in `git status` is not yours: name it in the log and leave it."
2. Step 6 (self-check): after the sentence ending "(words such as any, all, only, always, a default, a version, a family)", add: "Then run `tools/hedgelint <card file>` for each card (a report; it never fails). Re-read every `FLAG` line against the Quote and narrow or cut the sentence; a `HEDGED` line needs no change; list the count of `FLAG` lines you left, with the reason, in the log."
3. Step 9: replace "End the log with one `STATUS:` line and one cost line, marked as an estimate." by the same text followed by: "Then run `tools/lanecheck --log <your log> --claimcheck --no-stray <your card files>` and fix every FAIL line before you reply; the stray check is for the orchestrator."
4. Reply line list: after "`tools/claimcheck` counts," add "`tools/hedgelint` FLAG count,".
5. The size limit of step 2 stays 560 until D3 is decided.

`dev/backlog/templates/check.md`
1. Step 2 stays. Step 3 is replaced by: "A snapshot is `tools/snapshot --dest /tmp/opencode/<LANE>/snap <files FACT_SOURCES names>`: it copies the files, keeping their `deck/cards/<topic>/` paths, writes `SHA256SUMS`, checks it and compares each copy with the repository file. Copy its summary line and exit code into the log. If the tool is missing, do `cp`, `sha256sum`, `sha256sum -c` and `cmp` by hand as before."
2. Add to the list of commands FACT_SOURCES may name, in a new step after step 4: "For a lane check, `git ls-files dev/logs > /tmp/opencode/<LANE>/tracked.txt` and then `tools/lanecheck ... --tracked /tmp/opencode/<LANE>/tracked.txt` with the log, cards and options FACT_SOURCES gives; for a cost table, `tools/ledger` with the logs FACT_SOURCES names. Record each command, exit code and the summary line."
3. Step 5: the command table also lists these commands. The reply cap and the reply lines stay; add "the `tools/lanecheck` and `tools/snapshot` summary lines" to the reply lines.

`dev/backlog/EXECUTION.md`, section `## Lane rules` only (a registration lane edits other parts of the file at the same time, see section 9)
1. Rule 2: replace "The run's closing step (one L-tier session or the run owner) runs `tools/validate.py`, `tools/export.py` and commits once per task with the task id." by "The run's closing step (one L-tier session or the run owner) builds the manifest with `tools/mkmanifest`, runs `tools/taskcommit` as a dry run and then with `--apply`; one commit per task, starting with the task id."
2. New rule 6: "Prompts are built with `tools/mkprompt`; no prompt is typed by hand, and none pastes the worker brief or a template."
3. New rule 7: "After each lane the orchestrator or a check lane runs `tools/lanecheck` (size limit, log lines, claimcheck, stray report files; `--related-only` for link-only lanes). A lane with a FAIL line is not merged."
4. New rule 8: "Cost tables come from `tools/ledger`, snapshots from `tools/snapshot`; no table or checksum is typed by hand."
5. New rule 9: "Only a human or a network-enabled orchestrator runs `tools/fetch-sources`, and only with `--fetch` for rows marked `yes` in `dev/fetch/<name>.txt`; a new source needs a new approved row first. No worker runs it."
6. In `## Start prompt for any lane`, add as the last line: "Prompts are built with `tools/mkprompt`; the text above is the fallback if the tool is missing."

New file `dev/orchestrator-checklist.md`, a page of about 600 tokens (plain Markdown, three H2 sections, no table cell with a pipe):
1. `## Read before planning`: `AGENTS.md`, `dev/GLOSSARY.md`, every accepted file in `dev/adr/`, `dev/card-spec.md`, `dev/backlog/PROTOCOL.md`, `dev/worker-brief.md`, `dev/backlog/EXECUTION.md` (status and lane rules), `dev/decisions.md` (open items), the epic's survey through `tools/lane-brief` for each lane (never the whole file), `dev/workflow-v4.md` section 9 (open decisions), and `git status --short`.
2. `## Ask the human before` (any action beyond the approved plan): a network step or `tools/fetch-sources --fetch`; a change under `tools/`, `dev/adr/` or `AGENTS.md`, or any `allow-protected` or `allow-status` line; a change of the review policy (the runner, reviewer, pass-2 reviewer templates, `PROTOCOL.md`; decisions D1 and D2 are open); a change of card size rules or a card split of existing cards (D3); the man-check cache extension (D4); a new card id, or a rename, reuse or removal of one; more lanes than the cap of rule 3; deleting a lane file by hand; a push.
3. `## Tools instead of typed commands`: a list, one line per tool and what it replaces: `tools/mkprompt` (the dispatch prompt), `tools/lane-brief` (the survey slice), `tools/lanecheck` (size, log lines, claimcheck, stray files, Related-only proof), `tools/claimcheck` (quote check), `tools/hedgelint` (broad-word report), `tools/ledger` (cost table), `tools/snapshot` (copy, sums, compare), `tools/mkmanifest` then `tools/taskcommit` (manifest and commits), `tools/fetch-sources` (human only).

### Output

Edited files as above; the new page. No other document changes. In particular `dev/man-check.md` still names the old report folder after this task: the editor does not edit it (it is not in the file list of WF4-7); the finding goes to the human (section 9, item 11).

### Exit codes

Not applicable (no tool). The editor lane ends with `STATUS: DONE` when all edits are made and the checks below pass.

### Safety rules

The editor changes only the five files named; it changes no tool, no card, no template of the review policy and no ADR. It builds and runs nothing except the checks below. No network.

### Acceptance tests (M worker, checks on the documents)

1. `tools/mkprompt writer vmcore T000 --tier M --goal ... --may-change ... --facts ... --acceptance ... --context ...` still exits 0 after the `dispatch.md` edit (the three anchors survive) and its output ends with the reply-cap line.
2. `grep -c "tools/hedgelint" dev/backlog/templates/writer.md` is at least 2; `grep -c "tools/lanecheck"` in `writer.md`, `check.md`, `EXECUTION.md` and `dev/orchestrator-checklist.md` is at least 1 each; `tools/snapshot` appears in `check.md`.
3. `git diff --stat` shows only `dispatch.md`, `writer.md`, `check.md`, `EXECUTION.md` and the new checklist; none of `runner.md`, `reviewer.md`, `reviewer2.md`, `PROTOCOL.md`.
4. The reply cap `Reply in at most 8 lines; the details are in the log.` is still in `dispatch.md` once in the fixed text, and the cap of 8 lines is unchanged in `writer.md` and `check.md`.
5. The size of `dev/orchestrator-checklist.md` is 120 to 700 estimated tokens (`_lib.tokens`), and it has no pipe inside a table cell.
6. `tools/validate.py` still reports 0 errors; the EXECUTION edit changed only text inside `## Lane rules` and `## Start prompt for any lane`.

## 9. Conflicts and open points

### Decisions for the human

**D1. Limit the runner step to claims with a runnable command.**
- Context: the runner pass (an M runner that executes the claims of a card and logs each as AGREE, DISAGREE or CANNOT-RUN) ran 445 claims over the two E12 waves with 0 disagreements and cost about 229,000 input tokens. The reviewers found about 60 defects; most were claims broader than their quote, which no runner row can show, because the runner checks that a quote or command result exists. `tools/claimcheck` now proves quote occurrence by program.
- Options: (a) keep the runner on every claim row; (b) limit the runner to rows whose `Command and result` is a runnable command (skip rows that are only a quote, since `claimcheck` covers them); (c) drop the runner and give the pass-2 reviewer the `claimcheck` output.
- Recommendation: (b). It keeps the one thing a program run adds (a command actually executed on a host), drops the rows that carry no information the claimcheck lacks, and keeps the H pass-2 review as it is. If chosen, a later task edits `runner.md`, `reviewer2.md` and `PROTOCOL.md`; this page does not.

**D2. Allow an M reviewer for link-only batches when `lanecheck --related-only` passes.**
- Context: the batch T074c reviewed 22 Related-link edits in 5 cards with an H session. `tools/lanecheck --related-only` (section 1) proves that only `## Related` lines changed, the ids exist, the section order is intact and the size is within the limit; what is left is whether each "why" text is true of the target card, a read of a summary line.
- Options: (a) keep H review for every batch; (b) an M reviewer for a batch when `lanecheck --related-only` passes on every named card, with an H spot check of two cards (or one in five); a failed lanecheck sends the batch to H; (c) no model review of link-only batches, only lanecheck and the human.
- Recommendation: (b), but it conflicts with the sentence in `AGENTS.md` ("Truth": work from a weaker tier enters the deck only after the strongest tier logs `approved` or `fixed`). The human must first edit or approve an exception to that sentence; the spot check by H is what keeps the sentence true for the sampled cards only, so an exception text is needed. Until then (a) stands. `PROTOCOL.md`, the templates for reviewers and `AGENTS.md` are not changed by this page.

**D3. A writer size target of 520 tokens, and splitting the older cards at 642 to 699 tokens.**
- Context: the hard writer limit is 560 so review fixes fit under 700 (`dev/worker-brief.md`, `writer.md`). In the second E12 wave the reviewed cards ended at 550 to 560 tokens (`dev/logs/T074b.md`: "limit 560"), and one fix removed a bullet because of the size limit, so the review fixes had no room above the writer limit. Older cards from the first epics sit at 642 to 699 tokens; how many is `not checked` here (`tools/validate.py` warns above 600).
- Options: (a) keep 560 for writers and reviewers; (b) set the writer target to 520 so a reviewer has about 40 tokens for fixes while the hard limit stays 560; (c) (b) plus a plan that splits the older cards at 642 to 699 tokens.
- Recommendation: (b) now (a template and brief edit, no card changes); (c) as its own plan after a count of cards above 600 from the validator, because a split creates new card ids, keeps the old id (ids are permanent; deprecate, never rename), changes the eval questions and the skills' `references/`, and needs human approval of the card list. This page changes no card and keeps 560 in the templates.

**D4. The man-check cache extension (needs the network).**
- Context: the cache holds a few images (almalinux_10, debian_13, SLE BCI 15.6) and few tools; for the E12 tools every row came back `not-checkable` and every tag stayed `unverified`. The list of tools is in `dev/e12-fact-survey.md` ("Man-check cache fetch list (proposed, NOT APPROVED)"). `tools/check-man` fills the cache by starting container images and installing packages (the package names come from the image's own package manager and a row per tool in `tools/man-check/packages.txt`), so it needs the network and a container runtime.
- Options: (a) approve the whole proposed list; (b) approve a short list (the tools that appear in the largest number of cards), run once by a human or a networked orchestrator, rows added to `packages.txt` by tier L first; (c) no extension, keep `unverified` everywhere.
- Recommendation: (b). The `man` tag stays rare and honest either way (a man page of one image proves that image only, `dev/worker-brief.md` section 6). The run is a human or networked step; no worker runs it. Section 6b only moves the report folder.

### Conflicts found while designing (nothing was edited)

1. "Never runs git" against two lanecheck needs (files not tracked by git; working tree compared with HEAD). Resolved by inputs: `--tracked FILE` (from `git ls-files`) and `--base DIR` (a copy of the HEAD cards from `git show` or `tools/snapshot`), both made by the caller. The caller (orchestrator or check lane) runs git; the writer passes `--no-stray`.
2. The common rule says exit 3 is "a size budget exceeded"; the lane line says lanecheck exits 1 on any failure. This page follows the lane line, so a card over the size limit is exit 1 and exit 3 is unused in lanecheck, ledger and hedgelint. `snapshot` (`--max-files`), `fetch-sources` (`--max-bytes`) and `mkprompt` (`--budget`) use exit 3.
3. The E12 cost table the orchestrator typed by hand is not in the sources of this design (only the `cost:` and `lane-cost:` lines of `dev/logs/E12-Z.md`, `T133.md` and `T074b.md` are). The column names of section 2 are a proposal; the lane sums of `T133.md` (294000 and 84500) and `T074b.md` (750000 and 68000) match their `cost:` lines.
4. `tools/check-man` builds its `--out` help text with `DEFAULT_OUT.relative_to(lib.ROOT)`; moving the default outside the repository would crash the parser unless the build uses `display()` (section 6b).
5. `dev/backlog/EXECUTION.md` is edited by a registration lane at the same time as this design. WF4-7 edits only `## Lane rules` and `## Start prompt for any lane` and must run after the registration commit, or merge by hand.
6. D2 collides with the `AGENTS.md` sentence on the strongest-tier verdict; D1 and D2 also touch `PROTOCOL.md`, the pass-2 reviewer template and the runner template, which this page leaves alone.
7. `tools/fetch-sources` is a dry run by default (a real fetch needs `--fetch`), where the task wording says only that "a dry-run mode" exists. The default is the safer one: a tool run by mistake touches nothing. If the orchestrator prefers `--dry-run` as the opt-in, it is a one-line change of section 4.
8. G5 items 3 and 4 of the approved fetch have no file under `dev/cache/e12-sources/` (kernel files follow the kernel cache layout); the manifest has no row for them. The files under `G6/availability/` are `.txt` pages whose conversion from the original HTML is not recorded; a re-fetch with `fetch-sources` stores the page as sent, so its hash would differ from `FETCHED.txt`. The manifest is the record of approval and URLs, not a promise of identical bytes.
9. Calibration: the `T076` blocks hold skill ids, not cards, and the `T074c` rows are Related lines, which `hedgelint` does not read. They are counted in classes `other` and `related` and left out of the ratio. `dev/logs/T074.md` was not among the sources of this design, so the count of 15 cards in it is taken from the task text (25 cards in total) and the worker verifies it.
10. A changed `updated` date makes `lanecheck --related-only` fail, because the proof demands identical front matter. If a link-only lane is expected to bump `updated`, say so in the lane block of the survey and relax rule 2 in a later task; the default is the stricter one.
11. `check-kmsg` has the same default (`dev/logs/kmsg-check-<date>`), and `lanecheck` checks only `man-check-*`. Recommendation: a later small task moves the `check-kmsg` default the same way and adds `kmsg-check-*` to the stray pattern; it is not part of WF4 because the task names `check-man` only. `dev/man-check.md` line 47 names the old report default and is not edited (section 8).
12. `dev/worker-brief.md` section 5 and the templates keep 560 (D3 unresolved), and the worker brief says a writer never runs git; both are consistent with this page.

## 10. Notes for the builders

- Each tool is one file plus one test file; none imports another new tool. Shared logic (a fence-aware line splitter, the cost-line regex) is written twice on purpose in the lanes that need it (`lanecheck`, `ledger`, `hedgelint`) so lanes stay disjoint; a later task may merge them into `_lib`, which is not changed here.
- Test files load a tool without extension with `importlib.machinery.SourceFileLoader` when they call functions, or run it with `subprocess` and `sys.executable` for the command-line cases; every subprocess call sets `PYTHONDONTWRITEBYTECODE=1`.
- A test that needs `/tmp/opencode/` creates its folder with `tempfile.mkdtemp(dir="/tmp/opencode")`, and removes only that folder in `tearDown`; if `/tmp/opencode` does not exist the test skips with a message.

## 11. Suggested build tasks (all M; files are disjoint)

| Lane | Section | Files it creates or changes |
| - | - | - |
| WF4-1 | 1 | `tools/lanecheck`, `tools/test_lanecheck.py` |
| WF4-2 | 2 and 3 | `tools/ledger`, `tools/snapshot`, `tools/test_ledger.py`, `tools/test_snapshot.py` |
| WF4-3 | 4 | `tools/fetch-sources`, `tools/test_fetch_sources.py`, `dev/fetch/e12.txt` |
| WF4-4 | 5 | `tools/mkprompt`, `tools/test_mkprompt.py` |
| WF4-5 | 6 | `tools/mkmanifest`, `tools/test_mkmanifest.py`, `tools/check-man`, `tools/test_check_man_out.py` |
| WF4-6 | 7 | `tools/hedgelint`, `tools/test_hedgelint.py` (the calibration figures go in the task log) |
| WF4-7 | 8 | `dev/backlog/templates/dispatch.md`, `dev/backlog/templates/writer.md`, `dev/backlog/templates/check.md`, `dev/backlog/EXECUTION.md` (Lane rules only), `dev/orchestrator-checklist.md` |

Order and dependencies: WF4-5 first (its `allow-protected` key is what the commit of every other `tools/` task needs; until it lands the manifest lines are typed by hand). WF4-1 to WF4-4 and WF4-6 are independent and may run in parallel (cap of 5 lanes). WF4-3 runs in a worker without network (its tests use `file://` and stubs); its manifest is built from the cached files; no worker fetches anything. WF4-7 runs last, after WF4-1, 2, 4 and 6 exist (the templates name their tools) and after the registration commit of `EXECUTION.md`. WF4-1 uses `tools/snapshot` only in its documentation, not in code, so it does not wait for WF4-2. Each task commit carries `allow-protected` for its `tools/` files (for `tools/check-man` and `tools/mkmanifest` as well). The check chain of `taskcommit` runs every `tools/test_*.py`, so each new test file must pass offline and without root.

## 12. Self-check

- Every tool states its writes: `lanecheck` none; `ledger` none; `snapshot` only below the resolved `--dest` inside `/tmp/opencode/`, never deletes or overwrites; `fetch-sources` only below `dev/cache/` and `/tmp/opencode/` (files, folders, index), nothing without `--fetch`, never a `no` row; `mkprompt` standard output only; `mkmanifest` only `--out` under `dev/backlog/manifests/` or `/tmp/opencode/` (unchanged); `check-man` its report prefix (default now `/tmp/opencode/man-check/`), its cache and, with `--apply`, the cards (unchanged); `hedgelint` standard output and `--out` inside `/tmp/opencode/` only. None writes under `deck/`, `skills/` or `tools/`, and none runs git.
- Network: only `tools/fetch-sources` with `--fetch`, run by a human or a network-enabled orchestrator; tests use `file://` and a recording stub; no other tool or test opens a socket.
- Every tool section has Purpose, Command line, Input format, Output, Exit codes, Safety rules and at least six acceptance tests (eight each in sections 1 to 7, six in section 8); every exit code and refusal of each tool is stated, including the unused codes.
- Review policy: no section edits `runner.md`, `reviewer.md`, `reviewer2.md` or `PROTOCOL.md`; D1 and D2 are open points with options and a recommendation; section 8 says so and its acceptance test 3 checks it.
- Build lanes name disjoint files (section 11); the one shared file, `dev/backlog/EXECUTION.md`, is touched only by WF4-7 and by the registration lane in other sections.
- No card, ADR, card schema, topic or card id changes anywhere in this page; D3 would, and is marked as needing its own plan and approval.
