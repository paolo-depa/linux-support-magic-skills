# Workflow v3: lane brief, claim check, eval baseline, lane cost, manifest builder (T197)

Design for four tool changes and the template edits that go with them. Nothing here is built; each section is one task for an M worker. Evidence from the E10 trial (`dev/logs/T193.md`): H review took 54 percent of the input tokens; every card and skill came back `fixed`, about 3.3 defects per card, mostly a claim broader than the page sentence or a meaning stated from memory; the runner pass found no disagreement; per-lane costs were lost in merged logs. The tools below cut the reading per writer, move the quote-exists check from the H reviewer to a program, and stop the cost loss.

Common to every new tool: Python 3, standard library only; no network, no install; runs without root; never runs git; writes nothing except where its section says so; no bytecode written by the tests (`PYTHONDONTWRITEBYTECODE=1` or `-B`). New tools live in `tools/` without an extension, like `tools/task` and `tools/taskcommit`; each gets a `tools/test_<name>.py`, which the `taskcommit` check chain already finds by glob. Exit codes: 0 done, 1 a refusal or a failed check (the data is wrong), 2 usage or input-format error (the call or the file is wrong), 3 a size budget exceeded. Token estimates use `_lib.tokens` (characters divided by 3.5), the validator's measure.

## 1. `tools/lane-brief`

### Purpose

A writer should read only the survey text its lane needs. A survey today is one 600-line file; each writer read all of it. The survey author marks blocks; this tool prints the shared block and the lane's own blocks and nothing else.

### Command line

```
tools/lane-brief LANE [--survey FILE] [--budget N] [--repo DIR]
```

- `LANE`: the lane name, the same string as the LANE field of the dispatch prompt. Characters `A-Z a-z 0-9 . _ -`, starting with a letter or digit. `shared` is reserved.
- `--survey FILE`: the survey. Default rule below.
- `--budget N`: ceiling in estimated tokens for the printed text (default 8000). Over it: print nothing on standard output, one error line on standard error, exit 3.
- `--repo DIR`: repository root for the default rule (default: parent of the tools directory).

Default survey rule, deterministic, no timestamps: the candidates are the files `dev/*-fact-survey.md` under the repository root, sorted by name; keep those with a lane marker that names LANE. Exactly one: use it. None: exit 1, "no survey names lane LANE". More than one: exit 1, list them, "pass --survey". A survey with no marker never matches, so old surveys do not interfere.

### Input format

Markers are HTML comments, each alone on its line, so a rendered survey shows no marker. Inside a fenced code block markers are ignored, so a document may show the format. A fence opens at a line starting with three or more backticks or tildes (a backtick opener holds no further backtick on its line) and closes at a line that starts with the same character, at least as long, with nothing after it; a tilde line never closes a backtick fence.

```
<!-- lane: shared -->
<!-- lane: NAME -->
<!-- lane: NAME1, NAME2 -->
<!-- /lane -->
```

- `lane: shared` opens a shared block: printed for every lane.
- `lane: NAME` opens a lane block; a comma list opens a block for each named lane. A lane may own any number of blocks, anywhere in the file. A block may not contain another marker (no nesting) and must be closed by `<!-- /lane -->` before the next open marker.
- Text outside blocks is the survey's own prose (inputs, decisions, the fetch list); it is never printed.
- A marker line is trimmed of outer spaces; the tokens are exact (lowercase, one space after the colon is optional). Any line that starts `<!-- lane` or `<!-- /lane` but does not parse is an error, so a typo cannot hide a block.
- Inside a block the author writes headings at H3 or deeper, because the tool supplies the H1 and H2 lines. Write a blank line after the open marker and before the close marker.

Worked example (survey fragment):

```
# Example survey
Prose for humans. Never printed.

<!-- lane: shared -->
### Rules for every lane
G1. Quote only output produced locally.
<!-- /lane -->

<!-- lane: vmcore -->
### Card split
| Card id | Scope |
| - | - |
| `crash-bt-basics` | bt and bt -a |
<!-- /lane -->

<!-- lane: vmcore, hang -->
### Lane rules
- Tag every `crash> ` row `unverified`.
<!-- /lane -->

<!-- lane: hang -->
### Card split
| Card id | Scope |
| - | - |
| `hang-d-state` | D state first split |
<!-- /lane -->
```

`tools/lane-brief vmcore --survey dev/example-fact-survey.md` prints:

```
# Lane brief: vmcore (survey: dev/example-fact-survey.md)

## Shared rules

### Rules for every lane
G1. Quote only output produced locally.

## Lane vmcore

### Card split
| Card id | Scope |
| - | - |
| `crash-bt-basics` | bt and bt -a |

### Lane rules
- Tag every `crash> ` row `unverified`.

-- end of lane brief: 1 shared block, 2 lane blocks, about 80 tokens --
```

### Output

Standard output only, UTF-8, LF, one final newline. Order: the H1 line (survey path as repo-relative POSIX when the file is inside the repository, else as given); `## Shared rules` with every shared block in file order; `## Lane <LANE>` with every block of that lane in file order; the footer line. Marker lines are removed; block bodies are copied byte for byte with blank lines at both ends removed; one blank line between blocks. A repeated lane block is not merged or sorted. The `## Shared rules` section is omitted, with a warning on standard error, when the survey has no shared block; an empty block also warns. Warnings never change the exit code. Another lane's text never affects the output.

### Exit codes

- 0: printed.
- 1: unknown lane (the message lists the lane names the survey knows, sorted); no survey or an ambiguous default.
- 2: bad usage; survey file missing, unreadable, not UTF-8, or holding a CR; a marker error: an unclosed block (`FILE:LINE: block opened here is not closed`, the line of the open marker), a close marker with no open block, an open marker inside a block, a malformed marker, a lane named `shared` in a list, an invalid lane name.
- 3: over `--budget`.

### Safety rules

Standard library only; no network; no subprocess. Reads the survey, and for the default rule lists and reads `dev/*-fact-survey.md`. Writes nothing: no file, no temporary file. The text of a survey is data; the tool never executes or interprets it.

### Acceptance tests (M worker)

1. Example above: the output equals a golden file byte for byte (H1, shared section, repeated lane blocks including the comma-list block, footer).
2. Markers never appear in the output (`<!--` absent); a marker inside a fenced code block is ignored and its text stays in the surrounding block.
3. Unknown lane: exit 1 and the known lanes listed; a lane that appears only inside a fenced code block is not known; a malformed marker outside a fence is exit 2 (case 4), never an unknown lane.
4. Marker errors, each with exit 2 and `FILE:LINE`: unclosed block at end of file, stray close marker, nested open marker, `<!-- lane:vmcore-->` style typo that fails to parse, `shared` inside a list, an invalid name.
5. Determinism: two runs give identical bytes; editing another lane's block or the outside prose leaves the output unchanged.
6. Default survey rule: exactly one matching file is used; none gives exit 1; two give exit 1 and both names; `--survey` overrides; a survey with no marker never matches.
7. `--budget` below the output size gives exit 3 and empty standard output (one error line on standard error).
8. Read-only: a directory snapshot before and after a run is identical; a CR byte in the survey gives exit 2.

## 2. `tools/claimcheck`

### Purpose

The defects found in E10 were mostly claims broader than the local page. A program can show in one call, for every claim row, that its short quote occurs in the host man page or file. The H reviewer then spends effort on rows that fail or have no quote. It proves only that a string occurs on this host; it never proves the claim.

### Command line

```
tools/claimcheck FILE [--bad] [--root DIR] [--timeout SEC]
```

- `FILE`: a task log or a survey (Markdown).
- `--bad`: print only rows that are not `ok`, or are flagged `LONG`. The summary and the footer always print.
- `--root DIR`: base for a relative `file:` path (default: the repository root, the parent of the tools directory).
- `--timeout SEC`: per `man` call (default 20); a finite number above 0, else exit 2.

### Input format

A claims table is a Markdown table (lines starting with `|`, outside code fences; a fence follows the rule of section 1, with leading blanks of a line ignored) whose header row has the cells `Claim` and `Quote`, compared case-insensitively after trimming. Any other table is ignored. Columns are split at a `|` that is outside backtick spans and not after a backslash, as `tools/taskcommit` does; a row with a different column count than its header is exit 2 with `FILE:LINE`.

The standard header, the same in task logs and surveys:

```
| Claim | Source | Provable locally? | Quote | Command and result | Tag |
```

- `Claim`: starts with an id such as `C3.` or `S101-4.`; without one the row is named `r<N>` (its number in the table). One claim per row; a claim that needs two quotes takes two rows.
- `Source`: a local page, file or tool, or `none`. The tool does not read it.
- `Provable locally?`: `yes`, `partly` or `no`. Not read.
- `Quote`: one token (a pair of backticks around the whole cell is stripped), or `none`, or empty.
- `Command and result`, `Tag`: for people and for the reviewer; not read. A kernel claim keeps its `tools/kgrep` command and per-tag result here and has `Quote` `none`.

Token forms, the string between double quotes:

```
man: <page> :: "<string>"
file: <path> :: "<string>"
```

A string that is empty after the normalisation of step 2 below (empty, blanks only, only soft hyphens) counts as no quote. `<page>` is `name` or `name(section)` (letters, digits, `_ . + : -`; no leading `-`; no space). `<path>` is absolute or relative to `--root`. The string holds no `"` and no `|` and is a fragment copied from the page, at most 15 words. Any other non-empty cell except `none` is an error: exit 2 with `FILE:LINE`, so a typo is not read as "no quote".

Worked example (the page `demo(1)` is fictitious; the tests use a stub `man`):

```
| Claim | Source | Provable locally? | Quote | Command and result | Tag |
| - | - | - | - | - | - |
| C1. Option -q hides the banner | man demo(1) | yes | `man: demo(1) :: "-q hides the banner"` | man demo | unverified |
| C2. Option -q is the default | man demo(1) | yes | `man: demo(1) :: "-q is the default"` | man demo | unverified |
| C3. Tool prints a header | man nopage(1) | yes | `man: nopage(1) :: "prints a header"` | man nopage | unverified |
| C4. Field flags is at offset 8 | none | no | none | tools/kgrep: v5.14 present | unverified |
```

### How a row is checked

1. Parse the token. `man`: run `man <section> <name>` (or `man <name>`) as an argument list, never through a shell, with the pager disabled, and pipe the output through `col -b` to remove overstrike. The M worker reads the local `man man` to fix the environment variables that set pager and width, and records them in the code. Only `man <page>` is ever run; no search option, no remote or `--html`-style call. Text is cached per page for the run. `file`: read the file if it is a regular file up to 8 MB.
2. Normalise both the page text and the quote string the same way: collapse every run of whitespace to one space; delete U+00AD; map curly quotes to `'` and `"`; map U+2010, U+2011 and U+2212 to `-`. Case stays significant.
3. The quote occurs as a fixed substring (no regular expression) of the page text: `ok`, else `missing`.
4. Result per row:
   - `ok`: the string occurs.
   - `missing`: the page or file exists and the string does not occur.
   - `no-page`: `man` failed, timed out or printed nothing, the file does not exist or is not a regular file, or the file is over 8 MB. Never a crash.
   - `no-quote`: the cell is empty or `none`.
5. A quote of more than 15 words (whitespace-split) adds the flag `LONG(<n>)` to the row. The copyright rule allows facts, not prose. The flag does not change the result or the exit code; the writer cuts the quote to the fact and the reviewer treats a `LONG` quote as a defect.

### Output

Headings of the nearest H2 or H3 above each table group the rows. One row per line: `FILE:LINE  ID  RESULT  SOURCE  [LONG(n)]  CLAIM-EXCERPT` (excerpt cut at 60 characters, `SOURCE` is `man:<page>`, `file:<path>` or `-`). Then a summary and a footer.

```
== Claims for demo-card (line 12)
T197.md:14  C1  ok        man:demo(1)    Option -q hides the banner
T197.md:15  C2  missing   man:demo(1)    Option -q is the default
T197.md:16  C3  no-page   man:nopage(1)  Tool prints a header
T197.md:17  C4  no-quote  -              Field flags is at offset 8
--- claimcheck: 4 rows: ok 1, missing 1, no-page 1, no-quote 1; long 0
NOTE: ok means only that the quoted string occurs in the local page or file of THIS host.
It does not prove that the claim is right, nor that other families or releases agree.
```

The footer lines are fixed text and always printed, also with `--bad`.

### Exit codes

- 0: no row is `missing`.
- 1: at least one row is `missing`. `no-page`, `no-quote` and `LONG` rows do not change the exit code; the templates tell writer and reviewer to deal with them.
- 2: usage error; FILE missing or not UTF-8; no claims table in FILE; a row with the wrong column count; an unparsable `Quote` token; `col` not found when a `man:` row exists.

### Safety rules

Standard library only. `subprocess` runs only `man` and `col`, with argument lists, a timeout and a validated page name, so no option can be injected. No network call is made by the tool; a missing page is a result, not a reason to fetch. It reads FILE, local pages and local files named in tokens (no directory walk, no write). It writes nothing, not even a temporary file (the pipe stays in memory). Output prints at most the 60-character claim excerpt, never page text; control and format characters in an excerpt, a source or an error message are shown as a space.

### Acceptance tests (M worker)

Tests put a stub `man` and a stub `col` first on `PATH` (fixed text, one page with overstrike and a soft hyphen) so they do not depend on the host pages.

1. Example table: rows give `ok`, `missing`, `no-page`, `no-quote`, in that order; exit 1; the summary line has the four counts; the footer text is present.
2. Whitespace and overstrike: a quote that differs from the page only by line wrapping, runs of spaces, a soft hyphen or curly quotes is `ok`; a quote with different case is `missing`.
3. `file:` token: a temporary file with the string is `ok`; a missing path is `no-page`; a directory is `no-page`; a relative path resolves against `--root`.
4. A quote of 16 words is flagged `LONG(16)` with the result unchanged and exit 0 when it is `ok`; 15 words is not flagged.
5. A page name with a leading `-` or a space, and an unknown token prefix, is exit 2 with `FILE:LINE`; the stub `man` is never called for a rejected name.
6. A stub `man` that exits 1, prints nothing or sleeps past `--timeout` gives `no-page` and no crash; `--bad` prints only the non-`ok` rows plus summary and footer.
7. Table handling: a table without `Quote` is ignored; two tables in one log are both checked with their H3 heading lines; a short row gives exit 2; a file with no claims table gives exit 2; a pipe in a backtick span does not split a cell.
8. Read-only and offline: no file is created; a recording stub proves the only commands run are `man` and `col`.

## 3. `tools/eval.py --baseline` and `tools/export.py --cards-dir`

### 3a. `tools/eval.py --baseline FILE`

#### Purpose

`PROTOCOL.md` says per-topic recall must not fall below the previous run. Today a person compares two printouts. The E10 run showed that the set of expected cards found can swap while the count stays; a per-question diff would then flag noise or hide a swap. The gate therefore compares only the per-topic figure; per-question changes are printed and never gate.

#### Command line

```
tools/eval.py [existing options] --baseline FILE [--tolerance T]
```

- `FILE`: the saved standard output of a plain run of `tools/eval.py`.
- `--tolerance T`: allowed drop per topic, a number from 0 to 1 with at most two decimals (default `0.00`).
- Refused with `--baseline` (exit 2): `-k`, `--only-class`, `--no-normalize`, because the file does not record them and the figures would not be comparable.

Default tolerance `0.00` follows the protocol ("must not fall below"). Both figures are printed with two decimals, so they are compared as whole hundredths and there is no rounding noise. A human who accepts a drop passes a larger value and logs the reason.

#### Input format

The tool reads from the saved file only the block that starts with the line `--- recall@k by topic` and ends at the next blank line. Each line in it is `<topic>  <recall>  (<n> questions)`, the shape `tools/eval.py` prints:

```
--- recall@k by topic (40 questions, 90 records) ---
vmcore             0.85  (8 questions)
process-core       0.90  (6 questions)
```

The by-class lines and the `overall` line are not used. Per-question lines `[<topic>] recall@<k>=<r> q=<repr>` are read only for the printed changes (below), with the optional `  miss=[...]` suffix when the file was saved with `--show-misses`. A file with no topic block, or a topic line that does not parse, is exit 2.

#### Output

After the normal output, a block:

```
--- baseline compare (tolerance 0.00) ---
vmcore             0.85 -> 0.85  same
process-core       0.90 -> 0.85  DROP 0.05
performance        n/a  -> 0.75  new topic, no baseline (report only)
kernel-log         0.60 -> n/a   GONE (no questions now)
--- per-question changes (printed only, not a gate) ---
[vmcore] q='...' 1.00 -> 0.50
[vmcore] q='...' same recall 0.50, miss ['a'] -> ['b']
... 12 more
```

- Compared: the per-topic recall for every topic in the baseline. A topic in the baseline whose current figure is lower by more than the tolerance is `DROP`. A topic in the baseline with no current question is `GONE` and also fails the gate, because deleting questions would hide a drop.
- Reported only: a topic with no baseline (`new`), a rise, and every per-question change. A question is matched by topic and the `q` text. Changed recall, a question only in the baseline or only now, and (when both files carry `miss=`) a changed membership with equal recall are printed. The `got=` lines are never compared. At most 50 per-question lines are printed, then `... N more`.

#### Exit codes

0 all gates pass; 1 a topic dropped or is gone, or `--fail-under` failed (the existing meaning, now also for the baseline gate); 2 usage error, baseline file missing or malformed, or a refused option combination. Existing input errors of `tools/eval.py` already exit 2.

#### Safety rules

Standard library only; no network; reads the baseline file and the files it already reads; writes nothing.

#### Acceptance tests (M worker)

1. Equal baseline: all topics `same`, exit 0.
2. A drop of 0.05 with tolerance 0 gives `DROP` and exit 1; with `--tolerance 0.05` exit 0.
3. A topic only in the current run is printed as `new` and never fails; a topic only in the baseline is `GONE` and exits 1.
4. Membership swap: the same recall per topic with a different expected card found (baseline saved with `--show-misses`) exits 0 and prints the swap line.
5. A baseline with no topic block, a bad topic line or a missing file exits 2; `--baseline` with `-k 5` exits 2.
6. More than 50 changed questions print 50 lines and `... N more`; the output is deterministic across two runs.

### 3b. `tools/export.py --cards-dir DIR`

#### Purpose

A lane, a reviewer or the integrate step needs an index of a card set that is not the whole deck (for example one lane, or a synthetic probe card) without touching `deck/index.jsonl`. `lib.load_cards` already accepts a directory.

#### Command line

```
tools/export.py --cards-dir DIR --out PATH [--check]
```

- `--cards-dir DIR`: read the cards from DIR instead of `deck/cards`. DIR holds `<topic>/<id>.md`, one level, as `lib.load_cards` globs it. Cards in DIR replace the deck cards in this run; they are not added to them.
- Allowed only together with `--out`, and the resolved `--out` (symlinks resolved) must lie under `/tmp/opencode/`. Without `--out`, or with an `--out` elsewhere (including `deck/index.jsonl`), exit 2 and nothing is written.
- DIR must exist and be a directory under `/tmp/opencode/` or inside the repository (resolved), and hold at least one card; otherwise exit 2.
- With `--check` the guard is the same; `--check` reads `--out` and writes nothing.

Today `tools/export.py` has no guard at all on `--out`; the rule "only under `/tmp/opencode/`" lives in the writer template. This design adds the guard to the `--cards-dir` form only and leaves plain `--out PATH` unchanged (a guard there would be a separate, optional change).

#### Input format and output

Cards are the Markdown files in DIR with the same front matter as deck cards. The output is exactly what the plain run writes: one JSON line per card sorted by id, no timestamps, the existing `wrote <n> records to <path>` line. A question set for `tools/eval.py` may only name ids that exist in DIR (eval's existing check). `Card.rel` and the `display()` helper must not fail for a card outside the repository; the M worker checks both.

#### Exit codes

0 written or checked clean; 1 `--check` found the file missing or out of date (existing); 2 usage or guard error, card problems (existing).

#### Safety rules

Standard library only; no network; reads DIR and writes only `--out` under `/tmp/opencode/`. It never reads or writes `deck/index.jsonl` in this form.

#### Acceptance tests (M worker)

1. `--cards-dir` with no `--out`: exit 2; `deck/index.jsonl` bytes unchanged (hash before and after).
2. `--out` at `deck/index.jsonl`, at a path outside `/tmp/opencode/`, and at a path that reaches outside through `..` or a symlink: each exit 2 and no file written.
3. A temporary DIR with two cards and `--out` under `/tmp/opencode/`: two records, sorted by id, equal to what the plain run would write for the same two cards.
4. DIR missing, not a directory, empty, or holding a card with a front matter error: exit 2 with the existing message.
5. Plain `tools/export.py` and `--check` with no new option behave exactly as before (existing tests stay green).
6. `--check --cards-dir DIR --out FILE` is clean after a write and gives exit 1 after one byte of FILE changes.

## 4. `taskcommit` lane cost and `tools/mkmanifest`

### 4a. `merge-logs` keeps the lane's cost

#### Purpose

`merge-logs` drops every line that starts `cost: ` from a lane body, and the merged log carries only the human-written sum. T193 had to bound the arm costs. The merge keeps each lane's own cost as its own line at the end of the lane block, in a form that does not start with `cost: `, so the rule "exactly one `cost: ` line per log" is unchanged.

#### Rules

For each `merge-logs` lane file:
- exactly one line starting `cost: ` is the lane cost; its text after `cost: ` is the value (trailing blanks cut; an empty value is a refusal);
- the line is still dropped from the body;
- the block ends with a blank line and `lane-cost: <value>` (after the body; right after the heading when the body is empty);
- no `cost: ` line: a warning on standard error naming the lane; the block gets no `lane-cost` line;
- two or more `cost: ` lines: refusal (as two STATUS lines are);
- a line that starts `lane-cost: ` in the lane file is a refusal (a merged log is not a lane file).

```
## Lane R3

<body of the lane, unchanged>

lane-cost: in=700000 out=90000 (estimate)

## Lane R4
...
```

The check `check_log_rules` counts lines that start `cost: `, and `lane-cost: ` does not, so the merged log still holds exactly one `cost: ` line (the `log-cost`) and one `STATUS: ` line. `merge-audit` is unchanged.

Report line: in the final report each `lane-cost` is printed as `log <file>: lane <id>: lane-cost: <value>`. When every lane cost has the form `in=<n> out=<n>`, one more line prints the sums, `lane sums: in=<n> out=<n>`, so a person can compare it with `log-cost`. The tool does not compare them (built so, T202): a difference is neither flagged nor a refusal.

#### Changes (taskcommit task)

1. `tools/taskcommit`: constant `LANE_COST_PREFIX = "lane-cost: "`; `log_body` also returns the lane's cost value and applies the rules above; the lane record gains a `cost` field; `render_logs` appends the line; the report prints the lane lines and the sums.
2. `dev/taskcommit.md`, section 3 (the `merge-logs` paragraph) and the golden-file test in section 5: add the rule and the example.
3. `tools/test_taskcommit.py`, new or changed tests:
   - the golden merged log gains the `lane-cost` lines (update the file);
   - a lane with a cost keeps its value and the merged log passes the one-`cost:`-line rule;
   - a lane without a cost warns and merges;
   - two `cost: ` lines in a lane are refused with no write; a `lane-cost: ` line in a lane file is refused;
   - an empty body puts `lane-cost` right after the heading;
   - the report prints lane lines and sums; a second apply is still a no-op; lane files are deleted only as before.

`tools/` is a protected path for `taskcommit`, so the commit of that task carries `allow-protected` for the files it changes.

### 4b. `tools/mkmanifest`

#### Purpose

Writing a taskcommit manifest by hand for a batch of 8 tasks is long and has been the main source of manifest slips. `tools/mkmanifest` builds it from a short spec. It only prints text; `tools/taskcommit` does the checking and the committing.

#### Command line

```
tools/mkmanifest SPEC [--out FILE] [--root DIR]
```

- `SPEC`: the batch spec.
- `--out FILE`: write there instead of standard output. FILE must lie under `dev/backlog/manifests/` or `/tmp/opencode/` (resolved); an existing file is replaced (the output is deterministic).
- `--root DIR`: repository root (default: parent of the tools directory).

#### Input format

The same line grammar as a manifest: `key: value`, split at the first colon, value trimmed, blank lines and `#` lines ignored; an unknown key or a key in the wrong place is exit 2. Top-level keys first: `batch` (required), `protected-file`, `pre-staged` (copied to the manifest). An entry opens with one of `verdict`, `task`, `questions`, `generated`, each with an id; the keys after it belong to it. Entries come out in spec order. Rules: a `verdict` entry, if present, comes before every `task` entry; `generated`, if present, is last.

| Entry | Keys |
| - | - |
| `verdict: <id>` | `text` (required), `lane: <id> <file>` (repeat, at least one), `audit-lane: <id> <file>` (repeat), `path: <file>` (repeat), `title`, `intro`, `cost`, `audit-heading`, `audit-sentence` |
| `task: <id>` | `text` (required), `card: <card id>` (repeat), `lane: <id> <file>` (repeat), `path: <file>` (repeat), `title`, `intro`, `cost` |
| `questions: <id>` | `text` (required) |
| `generated: <id>` | `text` (required) |

Rules:
- Subject is the fixed template `<id>: <text>`; at most 100 characters. In `text`, `{n}` stands for the number of cards of a task entry, or for all cards of all task entries in a verdict entry; it is an error elsewhere.
- Card path: the tool finds `deck/cards/*/<card id>.md` (one match; none is a refusal, two a refusal), reads the card's own front matter `topic` with the repo's reader (`lib.split_front_matter`, `lib.parse_yaml_subset`), refuses when the folder name and the topic differ, and emits `deck/cards/<topic>/<card id>.md`.
- Verdict entry: paths `dev/AUDIT.md` (only when it has `audit-lane`) and `dev/logs/<id>.md`; `log` is that log; `merge-logs` from its lanes; `merge-audit` from its audit lanes. Defaults: `title` is `<id> <text>`; `intro` is `Lanes: <lane ids>.`; `audit-heading` is the title; `audit-sentence` is `Rows per lane, one table per card.`; the status is always `STATUS: DONE`; `cost` is the value of the cost line, and by default the sum of the lane files' `cost: in=<n> out=<n>` lines written as `cost: in=<sum> out=<sum> (sum of the lane estimates)` (no sum possible and no `cost` key: refusal).
- Task entry: paths are the cards, then `dev/logs/<id>.md`; `log` is that log. With `lane` keys the log is merged from the lane files (same defaults); without, the log must already exist. A task entry with cards gets `verdict-log: dev/logs/<verdict id>.md` (the verdict entry's log); with cards and no verdict entry, a refusal.
- Path key: `path` is optional and repeatable on `verdict` and `task` entries; its value is a repository-relative POSIX path of an existing regular file (a leading slash or `~`, a drive prefix, a `.` or `..` or empty component, a first component `.git`, a glob character, a trailing slash or an empty value is a spec error, exit 2). Its lines come after the entry's card paths (or the verdict's `dev/AUDIT.md` and log) and before `log:`, in spec order. A missing file is a refusal naming the key, as is a symlink (the file or a folder on the way), a debug artifact name (`vmcore*`, `vmlinux*`, `core`, `core.*`, `*.debug`), a path listed twice or by two entries; `deck/cards/`, `deck/index.jsonl`, `dist/` and `skills/<name>/references/` are refused because cards and generated files go through their own entry.
- Questions entry: path `deck/eval/questions.jsonl` (must exist), no log. Generated entry: `generated`, no path, last.
- Refusals (exit 1), each naming the key: a missing lane file, audit lane file, card, questions file or existing task log; a path used by two entries; a card id repeated in one task. Lane files outside the repository are fine (read only), as in taskcommit.
- The tool reads the lane files only for the cost sum and the existence check; it does not judge STATUS or tables (taskcommit does).

Worked example. Spec:

```
batch: E10
verdict: T072
text: fresh-session review of {n} E10 cards; verdicts and audit
lane: R1 /tmp/opencode/rev/T072-R1.md
audit-lane: R1 /tmp/opencode/rev/audit-T072-R1.md
task: T101
text: method and live-tool cards ({n})
card: example-card-a
card: example-card-b
lane: W1 /tmp/opencode/W1/log.md
questions: T072Q
text: retrieval questions for the E10 cards
generated: T072G
text: regenerate the index for the reviewed E10 cards
```

Output (cards assumed to have topics `vmcore` and `process-core`, lane costs `in=100 out=20` and `in=200 out=30`):

```
# generated by tools/mkmanifest from the spec e10.txt; edit the spec, not this file
batch: E10
commit: T072
subject: T072: fresh-session review of 2 E10 cards; verdicts and audit
path: dev/AUDIT.md
path: dev/logs/T072.md
log: dev/logs/T072.md
merge-logs
log-title: T072 fresh-session review of 2 E10 cards; verdicts and audit
log-intro: Lanes: R1.
log-lane: R1 /tmp/opencode/rev/T072-R1.md
log-status: STATUS: DONE
log-cost: cost: in=100 out=20 (sum of the lane estimates)
merge-audit
audit-heading: T072 fresh-session review of 2 E10 cards; verdicts and audit
audit-sentence: Rows per lane, one table per card.
audit-lane: R1 /tmp/opencode/rev/audit-T072-R1.md
commit: T101
subject: T101: method and live-tool cards (2)
path: deck/cards/vmcore/example-card-a.md
path: deck/cards/process-core/example-card-b.md
path: dev/logs/T101.md
log: dev/logs/T101.md
verdict-log: dev/logs/T072.md
merge-logs
log-title: T101 method and live-tool cards (2)
log-intro: Lanes: W1.
log-lane: W1 /tmp/opencode/W1/log.md
log-status: STATUS: DONE
log-cost: cost: in=200 out=30 (sum of the lane estimates)
commit: T072Q
subject: T072Q: retrieval questions for the E10 cards
path: deck/eval/questions.jsonl
commit: T072G
subject: T072G: regenerate the index for the reviewed E10 cards
generated
```

#### Output

The manifest on standard output, or in `--out`. Key order is fixed (commit, subject, paths, log, verdict-log, merge blocks); one final newline; no timestamp; the header comment names the spec by base name only. Same input gives the same bytes. `--out` prints one line `wrote <path>` to standard output.

#### Exit codes

0 built; 1 a refusal (missing file or card, mismatch, duplicate path, no cost); 2 usage error or a spec error (unknown key, missing `batch`, a key before an entry, a repeated single key, a bad order, `{n}` misplaced, bad `--out`).

#### Safety rules

Standard library only; no network; never runs git or any subprocess. Reads SPEC, card files (front matter), the questions file, lane files and logs named in the spec. Writes only `--out`, under the two allowed folders. No glob outside `deck/cards/*/`.

#### Acceptance tests (M worker)

Tests build a temporary tree with stub cards and lane files.
1. The example spec: output equals a golden file byte for byte; a second run gives the same bytes; `--out` writes the same bytes.
2. The produced manifest is accepted by the `tools/taskcommit` parser (a dry run in a temporary git repository with stub tools reaches the check chain).
3. Card path comes from the front matter: a card whose folder differs from its `topic` is refused; two files with one id are refused.
4. Refusals with exit 1 and the key named: missing lane file, missing card, missing questions file, missing existing task log, a path in two entries, no cost sum and no `cost` key.
5. Spec errors with exit 2: unknown key, no `batch`, a key before any entry, a `task` before the `verdict`, `generated` not last, `{n}` in a questions entry.
6. A task with cards and no verdict entry is refused; a task without cards and without lanes needs an existing log and gets no `verdict-log`.
7. Cost sum: lane files with `cost: in=100 out=20 (estimate)` and `cost: in=200 out=30 (estimate)` give `in=300 out=50`; a lane without a parsable line and no `cost` key is refused; an explicit `cost` wins.
8. No git is run (a `git` stub on `PATH` is never called); `--out` outside the two folders exits 2; no file other than `--out` is created.

## 5. Template changes

| Template | Change |
| - | - |
| `writer.md` | Read the survey through `tools/lane-brief LANE`; hard size limit 560 tokens per card on the validator's measure (split or `BLOCKED_TOO_COMPLEX`; never cut sourced content); claims table with a Quote column and the six standard columns; a self-check that cuts any claim broader than its quote; run `tools/claimcheck` on the log before finishing; reply at most 8 lines |
| `reviewer.md` | Run `tools/claimcheck` on the writer's log first (rows only); spend check effort on `missing`, `no-page`, `no-quote`, `LONG` rows and on claims not in the table; an `ok` row still needs the claim-versus-quote comparison; reply at most 8 lines |
| `dispatch.md` | Fixed reply-cap line added to the fixed text and so to every prompt; rule that lane-specific rules live in the survey's lane blocks, not in the prompt; worked example updated |
| `survey.md` | Lane-block format; Quote column and token forms; run `tools/lane-brief` for every lane and `tools/claimcheck` on the survey before replying |

The reply cap is one fixed line in every prompt, `Reply in at most 8 lines; the details are in the log.`, and the templates repeat the shape the 8 lines take. Consistency checks for the M or commit worker that builds the tools: the column names in `writer.md`, `survey.md` and section 2 are the same string; the marker syntax in `survey.md` and section 1 is the same; the reply cap is 8 lines in all four templates.

## 6. Conflicts and open points

1. `dev/worker-brief.md` section 5 says the writer aims at about 550 tokens; `writer.md` now says hard limit 560. They agree (aim 550, never above 560) but a reader may see two numbers. The brief was not in scope and is unchanged; the orchestrator may align it.
2. The templates name tools that are not built yet. Do not dispatch writers or reviewers with the new templates before the four tool tasks are done and `tools/lane-brief` and `tools/claimcheck` exist.
3. The reviewer template says not to read the writer's log first. `tools/claimcheck` prints only row ids, results and a 60-character claim excerpt, so running it first keeps the intent; the reviewer reads no other part of the log.
4. `tools/claimcheck` cannot check kernel claims or other families. Those stay with `tools/kgrep` and the reviewer; the footer says so.
5. Baseline drops: default tolerance 0.00 follows PROTOCOL but will flag a small drop caused by new cards competing with old ones in the same topic. The remedy is the logged reason (PROTOCOL) or a stated `--tolerance`.
6. `--cards-dir` replaces the deck cards, so a lane-only index cannot reproduce the all-deck per-topic recall; the baseline gate belongs to the integrate step on the whole deck (an orchestrator task, not a writer step). `PROTOCOL.md` is unchanged.
7. `tools/export.py` has no guard on plain `--out`. Left as is.
8. `dev/taskcommit.md` needs the lane-cost paragraph (listed in 4a); it was outside this task's file list.

## 7. Suggested build tasks (all M, one per section)

1. `tools/lane-brief` and `tools/test_lane_brief.py` (section 1).
2. `tools/claimcheck` and `tools/test_claimcheck.py` (section 2).
3. `tools/eval.py --baseline`, `tools/export.py --cards-dir`, with `tools/test_eval_export.py` (section 3).
4. `tools/taskcommit` lane cost, `dev/taskcommit.md`, `tools/test_taskcommit.py` (section 4a).
5. `tools/mkmanifest` and `tools/test_mkmanifest.py` (section 4b); depends on 4 only for the final taskcommit round trip.
6. A survey author applies the lane blocks and the Quote column to the next epic's survey; no tool task.
