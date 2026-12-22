# Task commit (T191)

Design for `tools/taskcommit` (built in T192). It replaces the language-model commit workers: merge lane logs, append audit tables, run the checks, compare `git status` with an expected set, make one commit per task. Python, standard library only, no YAML. It never pushes.

## 1. Manifest

One file per batch: `dev/backlog/manifests/<batch>.txt`. One `key: value` per line, split at the first colon, value trimmed; blank lines and lines starting with `#` are ignored; an unknown key is exit 2. Top-level keys first: `batch`, `protected-file` (default `dev/backlog/protected.txt`), `pre-staged` (a path allowed to be staged at start).

`commit: <task id>` opens an entry; entries run in file order. Entry keys:
- `subject` (starts with the id and a colon); `body` (one line per key, empty value is a blank line).
- `path` (repeat): a file, or a folder ending in `/` with two or more components. Relative POSIX, no glob, no `..`.
- `log`: the task log. `verdict-log`: the log holding card verdicts (default `log`).
- `allow-status`; `allow-protected: <path>`.
- `merge-logs` (output is `log`) with `log-title`, `log-intro`, `log-lane: <id> <file>` (repeat), `log-status`, `log-cost`.
- `merge-audit` (output `dev/AUDIT.md`) with `audit-heading`, `audit-sentence`, `audit-lane: <id> <file>` (repeat).
- `generated`, instead of `path`, last entry only: `deck/index.jsonl` and changed `skills/*/references/`.

```
batch: E11
commit: E11-0
subject: E11-0: fact-source survey for epic E11
path: dev/e11-fact-survey.md
path: dev/logs/E11-0.md
log: dev/logs/E11-0.md
commit: T061
subject: T061: fresh-session review of 26 E3 cards; verdicts and audit
path: dev/AUDIT.md
path: dev/logs/T061.md
log: dev/logs/T061.md
merge-logs
log-title: T061 review of the E3 process-core and binary-analysis cards (H tier, fresh sessions, 2026-12-01)
log-intro: Five lanes reviewed 26 cards with local evidence only.
log-lane: R1 /tmp/opencode/rev/T061-R1.md
log-lane: R2a /tmp/opencode/rev/T061-R2a.md
log-status: STATUS: DONE
log-cost: cost: in=1700000 out=240000 (sum of the lane estimates)
merge-audit
audit-heading: T061 review of the E3 cards
audit-sentence: Rows per lane, one table per card.
audit-lane: R1 /tmp/opencode/rev/audit-T061-R1.md
commit: T030
subject: T030: core dump generation and retrieval cards (3)
path: deck/cards/process-core/core-file-not-written-checklist.md
path: dev/logs/T030.md
log: dev/logs/T030.md
verdict-log: dev/logs/T061.md
# entries T031 to T037 have the same shape
commit: T061
subject: T061: regenerate the index for the reviewed E3 cards
generated
```

Lane files may lie outside the repository (read only). Merge outputs must be among the entry's `path` lines.

## 2. Steps and exit codes

Dry run by default: every action is printed, nothing is written or committed. `--apply` writes and commits. Order:
1. Parse the manifest; check paths and STATUS rules (section 4), merged texts in memory.
2. Merges (section 3). Idempotent: an output already equal to the result is skipped; a log that exists and differs is refused.
3. Check chain, first failure stops, no bytecode written: `python3 tools/export.py`, `build.py`, `validate.py`, `export.py --check`, `build.py --check`, `eval.py --fail-under 0.8`, then every `tools/test_*.py` found by glob, sorted. A dry run only prints `export.py` and `build.py`, and reports a stale result of the `--check` forms as "would regenerate".
4. Expected set: `git status --porcelain=v1 -z --untracked-files=all` against the entry paths, planned merge outputs and the `generated` set. Any other path stops everything and is listed; so does an entry with no change under its paths.
5. Commits in manifest order: `git add -- <entry paths>`, compare `git diff --cached --name-only` with the entry's changes, `git commit -m <subject> [-m <body>]`. A `generated` entry with no change is skipped. A moved file is two paths (old deleted, new added) in the manifest; git lists paths with `--no-renames`. A path already staged as deleted and absent from the work tree is not passed to `git add` again; a staged deletion of a file still on disk is not skipped, and the check reports it as missing.
6. Report: hash and subject per commit, STATUS and cost line per log, `git status --short`. Only now are the named lane files deleted.

Exit codes: 0 done or dry run clean; 1 refusal; 2 manifest or usage error; 3 a check failed; 4 a git command failed (earlier commits stay and are listed; no rollback). Git runs through a whitelist: `status`, `diff`, `add`, `commit`, `rev-parse`, `ls-files`, `log`; never `--no-verify` or `-a`.

## 3. Merge rules

Inputs are UTF-8, LF only (a CR is a refusal). Output ends with one newline.

`merge-logs` writes these blocks, one blank line between: `# <log-title>`; `<log-intro>`; per lane `## Lane <id>` and the file body; then `<log-status>` and `<log-cost>` on consecutive lines (they must start with `STATUS: ` and `cost: `). The body drops the first non-blank line (must be an H1, else refuse), every line starting with `STATUS: ` or `cost: `, and blank lines at both ends. All other lines and headings stay byte for byte; none is demoted. A lane file holds exactly one `cost: ` line; its value (the text after `cost: `, trailing blanks cut) is still dropped from the body, and the lane block ends with a blank line and `lane-cost: <value>`, right after the heading when the body is empty. A lane with no `cost: ` line warns on standard error and gets no `lane-cost` line; two or more `cost: ` lines, an empty value, or a `lane-cost: ` line inside a lane file are refused. The report prints each as `log <file>: lane <id>: lane-cost: <value>` and, when every value reads `in=<n> out=<n>` (trailing text allowed), one `lane sums: in=<n> out=<n>` line next to the `log-cost` line for a person to compare; a difference is neither flagged nor a refusal. A lane with two STATUS lines, or a STATUS other than `STATUS: DONE` without `allow-status`, is refused. The result must hold exactly one STATUS line. Lane files are deleted last, only the named ones, only under `--apply`, only inside the repository or `--input-root` (default `/tmp/opencode`).

`merge-audit` appends `## <audit-heading>`, `<audit-sentence>`, then per lane `### Lane <id>` and the file body without its first non-blank line (the carrier H1) and without edge blank lines; a lane whose first non-blank line is not an H1 is refused. Everything else stays, including the lane's own `##` card headings. A missing final newline in `dev/AUDIT.md` is added before the block. After writing, the old bytes must be an unchanged prefix (hash compared), else restore the saved bytes and exit 1. A block already at the end is skipped.

Table check, before any write. A table is a run of lines starting with `|`, outside fences. A separator is a `|` outside backtick spans and not after a backslash; columns are separators minus the leading and trailing one. Each row must match the header. A mismatch prints `file:line: expected N columns, got M` and stops (exit 1). A `|` inside a code span in a table row is a warning with the same address; it never stops and is never edited.

## 4. Safety rules

Each refusal prints its reason and exits non-zero.
- No push, fetch, pull, clone, network or install. No `git add -A`, `.` or `-u`; no amend, reset, checkout, clean or stash.
- Stage only manifest paths. A path is resolved by realpath: outside the repository, inside `.git/`, a symlink, `.` or the root is refused, and so is a debug artifact name (`vmcore*`, `vmlinux*`, `core`, `core.*`, `*.debug`) when its last component does not end in `.md`. A card name is a `.md` file, so `deck/cards/vmcore/vmcoreinfo-note-contents.md` passes while the folder `deck/cards/vmcore/` and the names `vmcore`, `vmlinux`, `core` and `app.debug` stay refused. A path in two entries is refused.
- A modified protected file is refused (the protected file lists pilot cards; plus `tools/`, `dev/adr/`, `AGENTS.md`) unless the entry has `allow-protected` naming it. This covers the whole status set, not only entry paths.
- Each `log` has exactly one `STATUS: ` line, equal to `STATUS: DONE`, and one `cost: ` line. `NEEDS_INPUT`, `BLOCKED*` or no line is refused unless the entry has `allow-status`.
- Each `deck/cards/` file of an entry needs `<id>: approved` or `<id>: fixed` in its `verdict-log`; none or `rejected` is refused. That log must be tracked and unmodified, or belong to an earlier entry.
- A staged change at start not named by `pre-staged` stops everything.

## 5. Acceptance for T192

Each test uses a temporary git repository with stub `tools/` scripts (exit 0 or 1), never the real tree.
1. Dry run: HEAD, index and every file stay byte-identical; each planned action is printed; exit 0.
2. Apply: commits appear in manifest order, each with exactly its entry paths, `generated` last; a recording `git` wrapper saw only whitelisted subcommands.
3. An unexpected untracked file or a protected-file change gives exit 1, names the path, makes no commit, stages nothing.
4. A stub check exiting 1 gives exit 3 and no commit; a dry run reports the same failure.
5. `merge-logs` output equals a golden file (title, intro, two lanes, lane H1, STATUS and cost lines gone, a `lane-cost` line per lane that had a cost, one STATUS line and one `cost: ` line). A lane without a `cost: ` line warns and merges; two `cost: ` lines or a `lane-cost: ` line in a lane file are refused. Lane files survive a dry run and a refusal; after apply only the named ones are gone; a second apply is a no-op.
6. `merge-audit`: old AUDIT.md bytes unchanged; a row with a missing column exits 1 with `file:line`; a row with `|` in a code span warns and is not altered; carrier H1 dropped, card headings kept; a lane whose first non-blank line is not an H1 is refused.
7. A manifest path with `..`, an absolute path outside the repository or a symlink out is refused, also under `--apply`.
8. STATUS rules: two STATUS lines, `NEEDS_INPUT`, `BLOCKED_TOO_COMPLEX` and a missing line are refused; `allow-status` passes one entry; a card with no verdict or `rejected` is refused.

## 6. Open questions and conflicts

Questions:
1. Does a `|` in a code span of an AUDIT table row stop the merge? Column counting ignores it, GitHub splits on it, AGENTS bans a pipe in a cell. This design warns only.
2. May the tool delete lane files in `/tmp/opencode`, or only list them?
3. Should `tools/skeleton --check` join the chain? `dev/skeleton.md` orders skeleton, build, validate, export; `validate.py` already runs the skeleton checks.

Conflicts (nothing edited):
- `PROTOCOL.md` says verdict and merge are one commit; E3 history commits the verdict first, as here.
- Conflicts: none open. EXECUTION rule 2 now names `tools/mkmanifest` and `tools/taskcommit`; `.github/workflows/validate.yml` loops over every `tools/test_*.py`, as this tool does; `allow-status` exists (sections 1, 4, 5) and `dev/logs/T016.md` (two STATUS lines) and `dev/logs/T167.md` (`NEEDS_INPUT` end) are closed history that no manifest names; card headings at H2 inside an H3 lane in `dev/AUDIT.md` are the convention `merge-audit` keeps and `tools/hedgelint --calibrate` reads. Recorded in `dev/decisions.md` entry 13.
