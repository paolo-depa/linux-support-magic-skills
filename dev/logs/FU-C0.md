# FU-C0 design page: tool consolidation round (helpers, topic test, harness)

Design only. Nothing in `tools/` is changed by this task; the only file written is this log. The human chose the full round (helpers, topic test, harness) on 2026-12-04 and approves this page before lanes C1 to C3 start. Evidence is the repository only: `tools/` (tools and tests), `dev/lane-brief.md`, `dev/taskcommit.md`, and the read-only findings F3 to F7 of `/tmp/opencode/arch-review/AR-TOOLS.md` (F3:39-42, F4:44-49, F5:51-55, F6:57-72, F7:74-77). Every line number below was read in this session; a line number is for the file as it stands today (the working tree already holds other lanes' edits, none in `tools/` except `tools/kmsg-check/sources.txt`).

Naming used below: "the old copy" is the definition that exists today in a tool; `lib` is `tools/_lib.py`.

## Findings that change the plan (read first)

1. `tools/test_taskcommit.py:85` and `tools/test_mkmanifest.py:181` copy `tools/taskcommit` alone into a temporary repository. Once `taskcommit` imports `_lib` (point 1), both tests must also copy `tools/_lib.py` or every case that runs the tool fails with an ImportError. Both files therefore belong to lane C1, not C3.
2. `tools/taskcommit:680` treats every path under `tools/` as protected, and `:689-691` refuses a changed protected path unless an entry names it with `allow-protected`. Lane C1 changes 12 paths under `tools/`; its manifest names each one (`mkmanifest` accepts `allow-protected` on `task` and `verdict` entries, `tools/mkmanifest:29-33`).
3. The tools promise "writes nothing": `snapshot:21-22`, `claimcheck:33-34`, `lane-brief:25-26`, `ledger:22-23`, `mkmanifest:5-6`, `lanecheck:27-29`. Only `lanecheck` guards the import: `lanecheck:43` sets `sys.dont_write_bytecode = True` before `import _lib`. `lane-brief:35-36` and `mkmanifest:24` import `_lib` without it, so they write `tools/__pycache__/_lib*.pyc` today. The new imports must set the flag first, and a test proves it (point 1, test T-pyc).
4. Debug-name refusal is barely tested today: `tools/test_snapshot.py:215,227` use only `vmcore.txt`; `tools/test_taskcommit.py` has no line containing `debug` (grep, 0 hits); `tools/test_mkmanifest.py:542-551` and `:636-640` cover `vmcore-1`, `core`, `x.debug` but never `vmlinux*` or `core.*`. Point 5 closes this before the three copies are merged.
5. `Card.topic` has no reader: grep for `.topic` over `tools/` finds no attribute access (validate reads `fm["topic"]`, `tools/validate.py:300`; eval reads `row["topic"]`, `tools/eval.py:191,297,378,380`). F3's other items are mostly gone already: `grep -n "AREAS\|MODES\|SECTIONS" tools/_lib.py` shows none, and `tools/convert` is no longer in `tools/`. One F3 item remains: `FENCE_CHARS` at `tools/lane-brief:41` (the only hit in the repository).

## 1. Shared helpers into tools/_lib.py (lane C1)

Placement: after `tokens()` (`_lib.py:44-45`) and before `split_front_matter`. New imports in `_lib.py`: `fnmatch` and `unicodedata` (`re` is already imported at `_lib.py:4`). `_lib.py` stays standard library only.

### 1a. DEBUG_GLOBS, is_inside, debug_name

Today: `DEBUG_GLOBS = ("vmcore*", "vmlinux*", "core", "core.*", "*.debug")` is written at `snapshot:37`, `taskcommit:49`, `mkmanifest:42`. `is_inside` is at `snapshot:56-57`, `taskcommit:322-323`, `mkmanifest:264-265`. `debug_name` is at `snapshot:60-61` and `taskcommit:326-327`; `mkmanifest` has no function and inlines the same test at `:337`. The bodies are identical.

Decision, exact names and signatures:

```python
DEBUG_GLOBS = ("vmcore*", "vmlinux*", "core", "core.*", "*.debug")

def is_inside(base, path):
    """True when `path` is `base` or lies below it; both are pathlib.Path."""
    return path == base or base in path.parents

def debug_name(name):
    """True when a file name matches a debug-artifact glob (case-sensitive)."""
    return any(fnmatch.fnmatchcase(name, pattern) for pattern in DEBUG_GLOBS)
```

| Name | Imported by (call sites today) | Removed locally | Stays local |
|---|---|---|---|
| `DEBUG_GLOBS` | no tool uses it directly after the move; it is read only by `debug_name` | `snapshot:37`, `taskcommit:49`, `mkmanifest:42` | the docstring sentences that list the five names (`snapshot:16`, `dev/taskcommit.md:81`, `dev/lane-brief.md:415`) stay as prose |
| `is_inside` | `snapshot` (`:74`, `:85`, `:116`), `taskcommit` (`:340`, `:365`, `:366`, `:372`, `:373`), `mkmanifest` (`:549`) | `snapshot:56-57`, `taskcommit:322-323`, `mkmanifest:264-265` | the callers, including the `/tmp/opencode` guard logic (`snapshot:113-119`, `mkmanifest:549`) |
| `debug_name` | `snapshot:89`, `taskcommit:342`, `mkmanifest:337` (the inline `any(fnmatch...)` becomes `_lib.debug_name(parts[-1])`) | `snapshot:60-61`, `taskcommit:326-327`, the inline loop | each tool's own refusal message and exception class (`Refusal`, exit 1) |

After the move `import fnmatch` is unused in `snapshot:26`, `taskcommit:21` and `mkmanifest:18`; the worker removes those three imports. `lanecheck:33` keeps `fnmatch` (used at `lanecheck:278`).

### 1b. fence_step

Today: three copies with the same eleven code lines and different docstrings: `claimcheck:122-138`, `lane-brief:67-84`, `lanecheck:66-79` (lanecheck's docstring says "as in tools/claimcheck"). Decision:

```python
def fence_step(line, fence):
    """Next code-fence state for one trimmed line. ..."""   # claimcheck's docstring, kept whole
```

Signature `fence_step(line, fence) -> None | (char, length)`. The body is the claimcheck body, byte for byte (`claimcheck:127-138`); the docstring is claimcheck's (`:123-126`).

| Imported by | Call sites | Removed locally | Stays local |
|---|---|---|---|
| `claimcheck` | `:191` | `:122-138` | the loop around `:191` (table detection, headings) |
| `lane-brief` | `:113`, `:161` | `:67-84` | `parse_survey`, `trim` |
| `lanecheck` | `:299` | `:66-79` | the card loop around `:299` |

Rejected for this round: the naive fence toggles at `_lib.py:138-139` (`sections`), `skeleton`, `hedgelint`, `taskcommit` (the F5 list, AR-TOOLS:53). Replacing them changes tilde-fence behaviour of the validator and the committer; F5 itself says leave them unless a test shows a tilde case matters (AR-TOOLS:55).

### 1c. printable

Today: `claimcheck:114-119` is `printable(text, limit=None)` (cuts `text[:limit]`, then maps categories `Cc` and `Cf` to a space). `lanecheck:60-63` is the same without `limit`. `ledger:60-63` is the same plus the pipe (`char == "|"`), so a ledger label cannot break a Markdown table. Decision:

```python
def printable(text, limit=None):
    """Text for output: control (Cc) and format (Cf) characters become a space;
    optionally cut at `limit` characters first."""
    return "".join(" " if unicodedata.category(char) in ("Cc", "Cf") else char
                   for char in text[:limit])
```

| Tool | Becomes | Call sites |
|---|---|---|
| `claimcheck` | uses `lib.printable` directly; local def `:114-119` removed | `:104`, `:216`, `:230`, `:368` |
| `lanecheck` | uses `lib.printable` directly; local def `:60-63` removed | `:202`, `:232`, `:242`, `:247`, `:252`, `:268`, `:392`, `:517` |
| `ledger` | keeps a local `printable` of two lines: `return lib.printable(text).replace("\|", " ")` written with a plain pipe | `:75`, `:91` (unchanged) |

Order matters not: replacing a pipe after mapping equals mapping both in one pass, because the pipe is not a control or format character. `import unicodedata` is removed from `claimcheck:44`, `lanecheck:39`, `ledger:29` (grep `unicodedata` in each file first; each has one use left, the one being removed).

### 1d. Cost-line grammar

Today four spellings of one format: `lanecheck:49` `COST_RE = ^cost: in=[0-9]+ out=[0-9]+ \(estimate\)$` (a whole-line check, used as a boolean at `:219`); `mkmanifest:47` `COST_IN_LINE = ^cost: in=(\d+) out=(\d+)` (prefix match, read at `:401-410`); `ledger:34-35` the two prefixes, `:38-39` `COST_RE` and `LANE_RE` on the value (strict and lenient tails); `taskcommit:51-52` the two prefixes and `:974` an inline `re.match(r"in=(\d+) out=(\d+)", value)`.

Decision: share the prefixes and the number core; keep every tool's own tail and counting policy.

```python
COST_PREFIX = "cost: "
LANE_COST_PREFIX = "lane-cost: "
COST_NUMBERS = r"in=([0-9]+) out=([0-9]+)"      # two groups; no anchors

def cost_numbers(value):
    """(in, out) as ints when `value` starts with `in=<n> out=<n>`; text after
    the numbers is ignored. None otherwise."""
    match = re.match(COST_NUMBERS, value)
    return (int(match.group(1)), int(match.group(2))) if match else None
```

| Tool | Change | Stays local |
|---|---|---|
| `lanecheck` | `COST_RE = re.compile("^" + re.escape(lib.COST_PREFIX) + lib.COST_NUMBERS + r" \(estimate\)$")`; `:205` and `:207` use `lib.LANE_COST_PREFIX` and `lib.COST_PREFIX` | the strict `(estimate)` tail and the one-line-exactly rule (`:208-223`); message strings keep the literal text |
| `mkmanifest` | delete `COST_IN_LINE`; `lane_cost` (`:401-410`) loops `if line.startswith(_lib.COST_PREFIX): numbers = _lib.cost_numbers(line[len(_lib.COST_PREFIX):]); if numbers: return numbers` (a non-matching `cost:` line keeps scanning, as today); `:505` and `:534` emit `f"log-cost: {_lib.COST_PREFIX}{...}"` so the producer shares the prefix with `taskcommit:279-280` | `entry_cost` (`:420-431`), the sum text `(sum of the lane estimates)` |
| `ledger` | delete `ledger:34-35`; use `lib.COST_PREFIX` and `lib.LANE_COST_PREFIX` at `:92`, `:93`, `:94`, `:95`; `COST_RE = re.compile("^" + lib.COST_NUMBERS + r"(?: \(.*\))?$")` and `LANE_RE = re.compile("^" + lib.COST_NUMBERS + r"(?: .*)?$")` | both tails, `rstrip(" \t")`, the duplicate and missing-line exits |
| `taskcommit` | `:51-52` become aliases `COST_PREFIX = lib.COST_PREFIX` and `LANE_COST_PREFIX = lib.LANE_COST_PREFIX` (about 14 use sites keep their names; `dev/lane-brief.md:371` names the constant `LANE_COST_PREFIX` in `tools/taskcommit`, so the name must survive); `:974-977` use `lib.cost_numbers(value)` and sum `[0]` and `[1]` | `STATUS_PREFIX`, `STATUS_DONE`, `check_log_rules` counting (`:732-748`), `log_body` (`:511-548`) |

Behaviour change, accepted and logged: `\d` (`mkmanifest:47`, `taskcommit:974`) matches non-ASCII digits, `[0-9]` does not. A lane cost written with such digits now gives "no sum" instead of a sum. No test in `tools/` uses such digits (`test_mkmanifest.py:59-67`, `test_taskcommit.py:47-48` write ASCII); T-cost in `test_lib.py` pins the new rule.

Rejected: moving `STATUS_PREFIX`/`STATUS_DONE` (taskcommit:50,53) and the literal `"STATUS: "` of `lanecheck:190` into `lib`. The task names the cost grammar only; STATUS has one real definition today and `lanecheck` compares a literal on purpose.

### 1e. Other edits inside the C1 files

- Import block: new in `claimcheck`, `ledger`, `snapshot` and `taskcommit`; in `lane-brief` only the flag line is added. Same three lines as `lanecheck:43-45`: `sys.dont_write_bytecode = True` with a comment, `sys.path.insert(0, str(Path(__file__).resolve().parent))`, `import _lib as lib  # noqa: E402`. `sys`, `Path` are already imported in all five (`claimcheck:43,46`; `ledger:28,32`; `snapshot:30,32`; `taskcommit:26,28`; `lane-brief:31,33`).
- `mkmanifest` keeps `import _lib` (`:24`, `_lib.` prefix used at `:367`, `:370`) and only gains `sys.dont_write_bytecode = True` on the line before it (`sys` is imported at `:20`).
- `lane-brief:41` `FENCE_CHARS = "`~"` is deleted (F3, only hit in the repository).
- `lane-brief` docstring `:25-26` and the comments of the moved functions are left as they are, except that the `lanecheck:67` docstring pointer "as in tools/claimcheck" disappears with the function.

### 1f. tools/task and tools/kgrep

Neither imports `_lib` today (`task:13-18`, `kgrep:36-39`).
- `tools/task` should import it, for one thing only: `task:53-55` redefines `tokens` and its docstring says "Same estimate as tools/_lib.py and the validator". Decision: yes in principle, not in this round. No `tools/test_task.py` exists (18 test files, none for `task`), and the tool is named by two templates (F-note AR-TOOLS:100). A follow-up needs a smoke test first, then replaces `task:53-55` with `lib.tokens`. It is a three-line change; it is rejected from C1 only for the missing test.
- `tools/kgrep` should not. It duplicates no `_lib` helper (its functions are `tag_key`, `cached_tags`, `clean_path`, none in `_lib`), and its docstring and comment (`kgrep:27-30`, `:42-43`) say the cache path is kept in sync by hand so the tool never reaches fetch code. Importing `_lib` would add a module for no shared logic.

### 1g. Tests for point 1 (C1 owns them)

New file `tools/test_lib.py`; CI (`.github/workflows/validate.yml:33`, `for f in tools/test_*.py`) and `taskcommit` (`:839-841`) pick it up with no edit. It imports `_lib` through `sys.path.insert(0, str(HERE))` like `tools/test_mkprompt.py:24-25` and needs no `_testkit`. Cases:
- T-glob: `lib.DEBUG_GLOBS` equals the literal five-tuple (pins the rule of AGENTS.md "Debug artifacts ... are never committed").
- T-debug: `lib.debug_name` is true for each of `vmcore`, `vmcore-5.14.0`, `vmlinux`, `vmlinux-5.14.0-1`, `core`, `core.4242`, `app.debug` and false for `notes.md`, `scoreboard.md`, `mycore`, `a.debug.md`, `corefile`.
- T-inside: `lib.is_inside(base, base)`, a child, a non-child, and a sibling with a common string prefix (`/a/b` against `/a/bc`) is false.
- T-fence: the eleven-line behaviour: backtick open and close, tilde open, tilde line does not close a backtick fence, a shorter closer does not close, text after the closer does not close, a backtick opener holding another backtick is no fence (`lib.fence_step` called with trimmed lines).
- T-print: control character and format character (U+200E) become a space, a pipe stays, `limit` cuts first.
- T-cost: `cost_numbers("in=1 out=2")`, with trailing text, `None` for `in=1`, `out=1 in=2`, a leading space and a non-ASCII digit.
- T-one-copy (drift guard, reads tool source as `test_claimcheck.py:466` does): `def is_inside` and `def debug_name` and the text `"vmcore*"` are absent from `snapshot`, `taskcommit`, `mkmanifest`; `def fence_step` is absent from `claimcheck`, `lane-brief`, `lanecheck`; `def printable` is absent from `claimcheck` and `lanecheck`.
- T-pyc: for each of `claimcheck`, `lane-brief`, `lanecheck`, `ledger`, `snapshot`, `taskcommit`, `mkmanifest`: copy the tool and `_lib.py` into a temporary directory, run `--help` with `PYTHONDONTWRITEBYTECODE` removed from the environment and without `-B`, assert exit 0 and no `__pycache__` folder in the temporary directory. (All seven have an argparse parser: `grep -c "add_argument\|ArgumentParser"` is at least 4 in each; the worker confirms `--help` exits 0 per tool.)

Existing tests that exercise the moved code through the command line stay unchanged and must pass: `test_ledger.py` (golden table, `:49`), `test_lanecheck.py` (`VALID_LOG`, `:21`), `test_lane_brief.py` (marker cases, `:103-109`), `test_claimcheck.py` (table and fence cases), `test_mkmanifest.py` (lane cost, `:94`, `:197-198`), `test_taskcommit.py` (merge-logs and the lane sums).

## 2. Remove Card.topic (lane C1, `tools/_lib.py` only)

`_lib.py:109-111` is `@property def topic(self): return self.fm.get("topic", "")`. Decision: delete those three lines and the blank line before them; keep `id` (`:105-107`) and `rel` (`:113-118`).

Check done: no reader. `grep -rn "\.topic\b"` over `tools/` finds no hit outside `_lib.py`; `validate.py:300` reads `fm["topic"]`; `eval.py:191,297,378,380` read dict keys; `skeleton:158` reads a `card_topics` dict; `mkmanifest:373` reads `fm.get("topic")`. The worker repeats the grep before and after and records both counts. `CARD_KEYS` (`_lib.py:27-30`) keeps `"topic"`: that is the card schema and must not change.

## 3. One topic test over lib.TOPICS (lane C2, `tools/test_validate.py` only)

Today `test_validate.py:131-177` holds six tests (performance, live-system, packages, time-dns-tls, ha-cluster, hardware); each writes `sample-<topic>-card` into folder `<topic>` and asserts exit 0 and `0 errors` (`:131-137` is the pattern; `:103-129` is the shared `topic_fixture`). `_lib.py:14-19` lists 13 topics, so seven topics (vmcore, kernel-log, system-log, process-core, binary-analysis, debug-artifacts, support-bundles) have no such test.

Decision: delete `:131-177` (the six methods) and put one method in their place; keep `write_card` (`:98-101`), `topic_fixture` (`:103-129`) and `test_defect_unknown_topic` (`:179-183`) unchanged.

```python
def test_every_topic_in_its_folder_passes(self):
    sys.path.insert(0, str(TOOLS))
    try:
        import _lib
    finally:
        sys.path.remove(str(TOOLS))
    for topic in _lib.TOPICS:
        self.write_card(f"{topic}/sample-{topic}-card.md",
                        self.topic_fixture(f"sample-{topic}-card", topic))
    result = self.run_validator()
    for topic in _lib.TOPICS:
        with self.subTest(topic=topic):
            self.assertNotIn(f"ERROR deck/cards/{topic}/sample-{topic}-card.md",
                             result.stdout)
    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
    self.assertIn("0 errors", result.stdout)
```

Why this shape:
- The import repeats the idiom already at `test_validate.py:299-303`, so the file gains no module-level side effect. `TOOLS` is defined at `:23`.
- One validator run for 13 cards, not 13 runs (each `setUp` copies the whole deck, `:29-35`). The `subTest` loop names the offending topic when one fails; the error line format is `ERROR <path>: <message>` (`validate.py:66-67`).
- Evidence the 13 fixtures pass: in a scratch copy under `/tmp/opencode` (deleted afterwards) I added `sample-<topic>-card` for all 13 topics with the unchanged `topic_fixture` text and ran `tools/validate.py --cards-dir deck/cards`: `209 cards, 0 skills: 0 errors, 171 warnings`, exit 0. The warnings are the existing size warnings of other cards.
- Adding a topic to `_lib.TOPICS` now needs no test edit (F4, AR-TOOLS:44-49).

What is lost, accepted: the six old tests named six topics literally, so deleting one of them from `TOPICS` failed a test (the scratch proofs in `dev/logs/E13-B.md:18` and `E12-RV.md:28` relied on that). The loop follows `TOPICS`, so a removed topic just leaves the loop. A topic that has cards is still caught by `test_six_cards_pass` (`:56-60`) because the validator rejects a card whose topic is not in `TOPICS` (`validate.py:300-301`); a topic with no cards is not. Topic changes are ADR work (ADRs 0005, 0009, 0011, 0012, 0013 name them, AR-TOOLS:24), so the loss is accepted and not patched with a pinned list, which would bring back one edit per topic.

C2 acceptance proof (scratch copy of `tools/` and `deck/` under `/tmp/opencode/FU-C2/`, deleted after): (a) real tree: the file passes and the count of test methods drops by 5 (six removed, one added); (b) in the copy change `validate.py:300` to `not in lib.TOPICS[:-1]` and run the copy's test: `FAIL` with the last topic in the `subTest` name; (c) in the copy add a fake topic to `TOPICS`: the test still passes with no test edit. Lane C2 also checks `grep -rn test_topic_ tools/` finds no stale use; `dev/logs/*.md` mention the old names as history and stay.

## 4. Shared test helper module (lane C3)

Name: `tools/_testkit.py`. It does not match `test_*.py`, so neither CI (`validate.yml:33`) nor `taskcommit` (`:839-841`) runs it alone, and the leading underscore follows `_lib.py`. It imports no tool and not `_lib` (a test helper must not depend on the code under test). Tests import it with a plain `import _testkit as kit` after the stdlib imports: every runner starts a test as a script (`python3 tools/test_x.py`, CI `:33`; `taskcommit:853`), so `tools/` is `sys.path[0]` and no path edit is needed.

API, three functions:

```python
def load_tool(path, name=None):
    """Import the file at `path` (with or without .py) and return the module.
    `name` defaults to the file name with '-' and '.' replaced by '_'."""
    # importlib.machinery.SourceFileLoader + spec_from_loader + module_from_spec
    # + exec_module; the module is not put in sys.modules (as the 11 copies today)

def run_script(path, *args, cwd=None, env=None, text=True):
    """Run `python3 -B path args...`; return the CompletedProcess with stdout and
    stderr captured. `env` is a dict laid over os.environ; PYTHONDONTWRITEBYTECODE=1
    is set first and an `env` key may override it. text=False returns bytes."""

def write_file(path, data, *, encoding="utf-8", eol=None):
    """Write `data` (str, or bytes written as is) at `path`, creating parent folders;
    `eol` (bytes, e.g. b"\r\n") replaces every b"\n". Return the Path."""
```

Why these three names: `run_script` and not `run_tool`, because `test_fetch_sources.py:109-113` and `test_check_man_out.py:68-72` already have an in-process `run_tool` that calls `main()` under `redirect_stdout`; the kit function is the subprocess one. Each test class keeps its own thin method of the old name (for example `def run_tool(self, *args): return kit.run_script(TOOL, *args, cwd=self.root)` and `def write(self, rel, text): return kit.write_file(self.root / rel, text)`), so no test body and no call site changes. Explicit names are passed where the old name differs from the default: `eval_tool` and `export_tool` (`test_eval_export.py:32,37`), `fixtures_build` (`test_fixtures.py:15`), `check_man_out` (`test_check_man_out.py:22`), `snapshot_tool` stays in `test_snapshot.py`.

Honest size: the kit is about 45 lines with docstrings and the 14 files lose about 80 lines, so the net gain is near 35 lines. The gain is one definition of three idioms and the eol option in one place, not volume (F7 estimated about 150, AR-TOOLS:15, unproven).

### Which of the 18 test files use it

All 18 files: `test_validate`, `test_hedgelint`, `test_mkprompt`, `test_fetch_sources`, `test_snapshot`, `test_check_man_out`, `test_ledger`, `test_lanecheck`, `test_kgrep`, `test_taskcommit`, `test_fixtures`, `test_kmsg`, `test_mkmanifest`, `test_eval_export`, `test_claimcheck`, `test_lane_brief`, `test_skeleton`, `test_man`.

Lane C3 migrates 14 (lines are the current helper bodies that shrink):

| File | load_tool | run_script | write_file | Stays local |
|---|---|---|---|---|
| `test_ledger.py` | | `:38-41` | `:32-36` (wrapper returns `str(path)`) | `snapshot` `:43-45` (files-only dict) |
| `test_lane_brief.py` | | `:92-96` (cwd root) | `:82-90` (`newline` becomes `eol`) | `snapshot` `:98-101`, `marker_case` |
| `test_lanecheck.py` | | `:124-131` (appends `--root`, `extra_env`) | `:109-116` and `write_bytes` `:118-122` | `snapshot` `:133-139`, the stubs |
| `test_mkprompt.py` | | `:94-102` (`text=False`) | `:76-80` | `make_repo`, `section` |
| `test_hedgelint.py` | `:27-32` (the `load_tool` function) | `:78-83` | `:50-54` | card builders |
| `test_skeleton.py` | `:22-25` | `:97-100` (`tools/<script>` becomes `root / "tools" / script`, same cwd) | | `make_repo` copies, `TOOL_FILES` |
| `test_claimcheck.py` | `:19-22` | the one subprocess at `:476-477` (env `LC_ALL=C`, `PYTHONIOENCODING=ascii` passed in `env`) | | in-process `call` (`:128`), stub writers `:118-126` (chmod after write) |
| `test_fetch_sources.py` | `:30-33` | `run_cli` `:115-118` | | in-process `run_tool` `:109-113`, `StubOpener`, `make_tempdir` |
| `test_check_man_out.py` | `:22-25` | | | in-process `run_tool` `:68-72`, `make_tmpdir` |
| `test_kgrep.py` | `:13-16` | | `:36-39` | in-process `call` `:41-46` |
| `test_kmsg.py` | `:11-14` | | `:33-36` | |
| `test_man.py` | `:11-14` | | `:52-55` | |
| `test_fixtures.py` | `:15-18` | | | `quiet` `:27-30` |
| `test_eval_export.py` | `:32-35`, `:37-40` (keeps `sys.dont_write_bytecode = True` at `:31`) | `run_export` `:254-257` and `:317-319` | `write_card` `:249-252` | `write_jsonl`, `write_baseline`, `TOOL_FILES` copies |

Keep their own helpers, decision for this round, with the reason:
- `test_validate.py` (lane C2): `run_validator` (`:46-49`) is one call with a cwd inside a copied tree, there is no loader and no write helper beyond `write_card` (`:98-101`) with its own folder rule; a migration would touch a file lane C2 owns.
- `test_snapshot.py`, `test_taskcommit.py`, `test_mkmanifest.py` (lane C1): these files change in C1 for another reason (copy `_lib.py`, add the debug-name test). Mixing a harness migration into the safety change makes C1 harder to review, and their runners are domain wrappers: `test_taskcommit.py:98-108` writes the manifest, truncates the git record, puts a `git` shim first on `PATH`; `test_mkmanifest.py:69-78` writes the spec and adds `--root`; `test_snapshot.py:28-33` and `:36-46` use a `Sink` stand-in for stdout. They keep `load_tool`, `run_tool`, `write` as they are.

Rejected additions to the kit: a `snapshot_tree` function (three copies, but `test_ledger.py:43-45` returns a different shape from `test_lane_brief.py:98-101` and `test_lanecheck.py:133-139`); a base `TestCase` that creates the temporary directory (prefix, location and cleanup differ in `test_snapshot.py:53`, `test_fetch_sources.py:38-41`, `test_eval_export.py:231`); a test file for the kit (14 files exercise it; a test of test code adds nothing); a copy of the `STUBS` dict shared by `test_taskcommit.py:26-31` and `test_mkmanifest.py:24-29` (two files, both C1-owned, kept as is).

C3 acceptance: for every migrated file record `Ran N tests` before the edit and after (`python3 -B tools/test_x.py`); N must be equal and the result `OK`. `git status --short` shows only `tools/_testkit.py` and the 14 files; `grep -c "def load_tool\|SourceFileLoader" ` over the 14 shows `SourceFileLoader` only in `_testkit.py`.

## 5. Safety rule: every former DEBUG_GLOBS copy keeps refusing

The rule: a file whose last path component matches `vmcore*`, `vmlinux*`, `core`, `core.*` or `*.debug` is never staged or copied (AGENTS.md "Truth": debug artifacts are never committed). Today it is three copies (`snapshot:37`, `taskcommit:49`, `mkmanifest:42`), each applied to the last path component only: `snapshot:89` and `taskcommit:342` pass `parts[-1]`, `mkmanifest:337` the same.

After C1:
- One definition (`lib.DEBUG_GLOBS`, `lib.debug_name`). The three tools call `debug_name(parts[-1])` at the same three places, before any file is read, staged or written, so the order of checks is unchanged: `snapshot:89` comes after the symlink and regular-file checks and before the write phase, `taskcommit:342` and `mkmanifest:337` before the symlink and existence checks.
- `T-glob` pins the five globs (a weakened tuple fails `tools/test_lib.py`); `T-debug` pins the matching; `T-one-copy` fails if a second `DEBUG_GLOBS` or `debug_name` definition appears in the three tools.
- Per-tool proof, each in the C1-owned test of that tool, with the same two literal lists (kept as literals in each file on purpose: a shared constant would be part of the thing under test): REFUSED = `vmcore`, `vmcore-5.14.0`, `vmlinux`, `vmlinux-5.14.0-1`, `core`, `core.4242`, `app.debug`; KEPT = `notes.md`, `scoreboard.md`, `mycore`, `a.debug.md`, `corefile`.

| Tool | New test (name) | What it does | Pass condition |
|---|---|---|---|
| `snapshot` | `test_4b_debug_names` in `test_snapshot.py`, next to `test_4_source_refusals` (`:211-240`) | for each REFUSED name write the file in the temporary root and run `--root R --dest D <name>` with a fresh destination (`make_dest`, `:72-75`); for each KEPT name the same call | REFUSED: exit 1, `D/case` absent (as `:237-238`), stderr holds `debug artifact name`; KEPT: exit 0, file copied |
| `taskcommit` | `test_debug_names_refused` in `test_taskcommit.py`, using `make_repo` (`:81-96`) and `run_tool` (`:98-108`) | for each REFUSED name create `dev/notes/<name>` untracked, manifest with one `commit:` entry and `path: dev/notes/<name>` | REFUSED: exit 1, stderr holds `debug artifact name`, `head()` unchanged, nothing staged (`staged`, `:120-122`); KEPT: stderr does not hold that text |
| `mkmanifest` | extend the case table of `test_path_cannot_escape_or_name_taskcommit_refusals` (`:535-558`) and `test_deleted_key_refuses_debug_name_and_symlink` (`:633-640`) | add `vmlinux-1`, `vmlinux`, `core.1`, `vmcore` to the written files and the REFUSED table (today `vmcore-1`, `core`, `x.debug` only, `:542-551`); for `deleted:` loop all REFUSED names | REFUSED: exit 1, stderr holds `` `path` `` or `` `deleted` `` and `debug artifact`; KEPT names get no `debug artifact` text |

The C1 worker runs each new test against the old copies first (before touching the tool) to see it pass, and again after, so the test is proved to describe today's behaviour and not the new code only.

Pre-existing properties, recorded and not changed (a change is a decision for the human, not for this round): matching is case-sensitive (`fnmatchcase`, `snapshot:61`, `taskcommit:327`), so `Core` and `VMCORE` pass; only the last component is tested, so `dev/core/notes.md` passes; `core.*` also refuses `core.md` and `vmcore*` refuses `vmcore-notes.md`.

## 6. Order, file ownership, risks

Order: C1, then C2, then C3, one lane at a time, each ended by its own `taskcommit` commit before the next starts. Reasons: C1 changes the tools that the C3 tests drive (`claimcheck`, `lane-brief`, `lanecheck`, `ledger`) and `_lib.py`, which `test_validate.py` (C2) and `test_skeleton.py` (C3) copy into temporary repositories; a half-edited `_lib.py` during a parallel lane gives false failures. C1 first also means the riskiest lane runs with the old, trusted test harness; C2 and C3 then double as regression runs for C1. The commits of C2 and C3 are the first ones made by the changed `taskcommit`, which is a free smoke test.

File ownership (disjoint, checked against the lists above):

| Lane | Writes | Reads only |
|---|---|---|
| C1 helpers | `tools/_lib.py`, `tools/snapshot`, `tools/taskcommit`, `tools/mkmanifest`, `tools/claimcheck`, `tools/lane-brief`, `tools/lanecheck`, `tools/ledger`, `tools/test_snapshot.py`, `tools/test_taskcommit.py`, `tools/test_mkmanifest.py`, new `tools/test_lib.py`, `dev/logs/FU-C1.md` | the other test files, run as regression |
| C2 topic test | `tools/test_validate.py`, `dev/logs/FU-C2.md` | `tools/_lib.py`, `tools/validate.py` |
| C3 harness | new `tools/_testkit.py`, the 14 test files of the table in point 4, `dev/logs/FU-C3.md` | all tools |

No dev document is edited: `dev/lane-brief.md:371` stays true because `taskcommit` keeps the name `LANE_COST_PREFIX`; `dev/taskcommit.md:81` and `dev/lane-brief.md:415` name the five globs as prose and the rule is unchanged. Stale docs (`CONTRIBUTING.md:24-31`, `README.md:41`, F8) are not part of this round.

Lane steps, so the worker cannot leave a half state:
- C1: (1) copy the pre-change `tools/_lib.py`, `tools/taskcommit` and `tools/mkmanifest` to `/tmp/opencode/FU-C1/` (outside the repository; this is the fallback committer, see risk 1); (2) add the helpers to `_lib.py`, remove `Card.topic`, write `test_lib.py`, run it; (3) write the three per-tool debug tests and run them against the unchanged tools; (4) migrate the tools one at a time in this order, running that tool's test after each: `claimcheck`, `lanecheck`, `lane-brief`, `ledger`, `snapshot`, `mkmanifest`, `taskcommit`; (5) add the `_lib.py` copy to `test_taskcommit.py:85` area and `test_mkmanifest.py:181` area; (6) run all 19 `tools/test_*.py` and `tools/validate.py`. A failure that is not explained by this page: stop and write `STATUS: BLOCKED_TOO_COMPLEX` with the failing test; do not edit another lane's file.
- C2: edit as in point 3, run `tools/test_validate.py`, run the three scratch proofs, delete the scratch tree.
- C3: create `_testkit.py` first, then migrate the 14 files one at a time with the before and after test counts.

Risks and how the design answers them:
1. taskcommit and mkmanifest commit their own change. (a) The tree to be committed holds a modified `taskcommit` that imports `_lib` and a `test_taskcommit.py` that copies `_lib.py`; the check chain runs every `tools/test_*.py` first (`taskcommit:837-860`), so a broken import shows up as exit 3 before any commit, not after. (b) If the new `taskcommit` cannot start, the fallback is the saved old copy: `python3 /tmp/opencode/FU-C1/taskcommit MANIFEST --root /home/depa/git/linux4AI` works because `taskcommit:996-1001` takes `--root` and the old file imports nothing from `tools/`; the old `mkmanifest` needs the old `_lib.py` beside it, which step (1) also saves. (c) Run the dry run first (default, `dev/taskcommit.md:57`), then `--apply`. (d) `tools/` is protected: every changed tools path needs `allow-protected` in the manifest (`taskcommit:680`, `:689-691`); mkmanifest builds those lines from the spec (`mkmanifest:29-33`). (e) The expected-set check stops on any other changed path (`dev/taskcommit.md:61`); today `git status --short` lists 24 paths (LICENSE, five ADRs, deleted surveys, FU logs, and the protected `tools/kmsg-check/sources.txt`). C1 is committed only after those are committed or named in the same manifest. (f) The new `test_lib.py` is run by the chain automatically, so a fresh test file needs no manifest-side change except its path.
2. A tool writes bytecode when it imports `_lib` (finding 3): the flag line goes before the import and T-pyc proves it for seven tools.
3. Stricter digit rule in two places (point 1d): logged in the C1 log and pinned by T-cost.
4. A drifted second copy of the glob list appears later: T-one-copy and T-glob fail.
5. The topic loop cannot detect a deleted topic (point 3): accepted, written down above.
6. `sys.path[0]` assumption of the kit: if someone runs a test through `python3 -m unittest` from another folder, `import _testkit` fails. The two runners that matter (CI `validate.yml:33`, `taskcommit:853`) start tests as scripts.
7. `run_script` always passes `-B`: tests that previously did not (`test_lanecheck.py:128`, `test_mkprompt.py:101`) now behave like the ones that did (`test_taskcommit.py:105`, `test_mkmanifest.py:72`); no test asserts that a `.pyc` is written.
8. `test_snapshot.py` skips when `/tmp/opencode` is missing (`:51-52`); the new snapshot test then skips too, so C1 verification must be on a host where `/tmp/opencode` exists (this host has it).
9. `lib.sections` (`_lib.py:134-145`) keeps its naive fence toggle (rejected in 1b) and `lanecheck:48` keeps its own `ID_RE` equal to `_lib.py:11` (rejected: one line, not in the listed helpers).

## Rejected items (summary, with reasons)

- Moving the table-row splitters (six variants, F6 AR-TOOLS:63), the `/tmp/opencode` guards (:66), `read_lines` and `trim` (:65): they differ in escape rules or error classes; no listed task.
- Merging the path-form rules of `mkmanifest:118-133` and `taskcommit:294-309`: one raises `SpecError` (exit 2), the other `Refusal` (exit 1); the pairing test at `test_mkmanifest.py:535` guards them.
- Moving STATUS constants, the token estimate of `tools/task` (needs a test first), the naive fence toggles, `ID_RE` of `lanecheck`.
- A fourth kit function, a base test class, a kit test, a shared `STUBS` (point 4).
- Migrating `test_snapshot`, `test_taskcommit`, `test_mkmanifest`, `test_validate` to the kit this round (point 4).
- A pinned topic list in the new topic test (point 3).
- Running C1 to C3 in parallel in one working tree (point 6).
- Changing the case-sensitivity or last-component scope of the debug-name rule (point 5): a behaviour change for the human.

## Check of this task

Files changed by this task: `dev/logs/FU-C0.md` only. The only other thing created was a scratch tree `/tmp/opencode/fu-c0-scratch` for the 13-topic validator run; it was deleted. `tools/validate.py` on the repository at the end: `196 cards, 19 skills: 0 errors, 171 warnings`. Paths that other lanes changed and that are not mine: `LICENSE`, `dev/adr/*`, `dev/decisions.md`, `dev/skill-map.md`, `dev/skill-set.md`, `dev/taskcommit.md`, `tools/kmsg-check/sources.txt`, deleted surveys and the `dev/logs/FU-*.md` files of other lanes.

Result: six points decided with line numbers; three lanes ordered C1, C2, C3 with disjoint files; five risks beyond the ones asked, listed in point 6.

STATUS: DONE
cost: in=260000 out=17000 (estimate)
