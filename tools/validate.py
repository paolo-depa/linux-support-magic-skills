#!/usr/bin/env python3
"""Validate the cards of the deck and the skills that deal them.

Rules come from `dev/card-spec.md` (schema, sections, validator rules),
`AGENTS.md` (family coverage, safety, size) and `dev/man-check.md` (command
tags). Exit 1 on any error.

Usage:
  tools/validate.py [-q]                 cards in deck/cards plus skills
  tools/validate.py --cards-dir DIR      only the card tree at DIR (drafts, tests)

The generated root files were replaced by the deck index (T012).
"""

import argparse
import importlib.machinery
import importlib.util
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _lib as lib  # noqa: E402
import build  # noqa: E402
import export  # noqa: E402

# The generated parts of a SKILL.md are checked by tools/skeleton (T173). It is
# loaded on demand: a repository without an opted-in skill never needs it.
SKELETON = Path(__file__).resolve().parent / "skeleton"
_skeleton = None

ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TOOL_RE = re.compile(r"^[a-z0-9][a-z0-9._+-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SEP_CELL_RE = re.compile(r"^-+$")
ROW_FAMILIES = {"all", "rhel", "sles", "debian", "ubuntu"} | set(lib.RELEASES)
TOKEN_MIN, TOKEN_ERROR = 120, 700
TITLE_MAX = 80
SKILL_BODY_WARN, SKILL_BODY_ERROR = 1000, 1500
DESC_WARN = 300
CONFIRM = "CONFIRM WITH HUMAN:"
# Folder of lab result files (dev/lab.md 6); tests point it at a temporary one.
LAB_RESULTS = lib.LAB_RESULTS

# Lints (dev/card-spec.md T011). Each one warns and never errors.
PLACEHOLDER_RE = re.compile(r"<[A-Z][A-Z0-9_]*>")
DEFINITION_MARKERS = (" is ", " are ", " means ", " names ", " holds ",
                      " stands for ", " is the ", ":")
SESSION_MARKERS = ("crash> ", "gdb> ", " -ex ", " -iex ", "-ex '")
PATH_TOKEN_RE = re.compile(r"(?:^|\s)/\S")
REDIRECT_RE = re.compile(r"(?<![<>&])(>>?)(?![>&])\s*(\S+)")
# A `<NAME>` placeholder such as `<PID>`; its closing `>` is not a redirect.
ANY_PLACEHOLDER_RE = re.compile(r"<[A-Za-z_][\w-]*>")
# Verbs and flags that write state; a heuristic, so a match needs a check.
# A verb counts only as the command word of a pipeline segment, so a search
# pattern such as `grep kill` or `journalctl -g shutdown` does not match.
STATE_WORDS = ("rpcdebug", "kill", "rmmod", "modprobe", "mount", "umount",
               "swapoff", "reboot", "shutdown")
STATE_FLAGS = ("--vacuum", "--rotate", "--flush")
READER_WORDS = ("cat", "grep", "egrep", "fgrep", "head", "tail", "less",
                "more", "ls", "stat", "wc", "awk", "sed")
SEGMENT_SPLIT_RE = re.compile(r"\|\||&&|[|;`]|\$\(")
SYSTEMCTL_VERBS_RE = re.compile(
    r"\bsystemctl\b.*\b(restart|stop|start|enable|disable|mask|reload)\b")


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, msg):
        self.errors.append(f"ERROR {where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"WARN  {where}: {msg}")


def table_rows(text):
    """Return the cells of every Markdown table row in `text`, in order."""
    rows = []
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("|"):
            rows.append([cell.strip() for cell in stripped.strip("|").split("|")])
    return rows


BULLET_DEFINES_RE = re.compile(r"\s*[-*]\s+`?<[A-Z][A-Z0-9_]*>")


def check_placeholders(rep, where, body):
    """Warn when a command placeholder is used before a definition (lint).

    Only a placeholder that appears in the `Commands` section is checked: it is
    the one the reader must fill in. Placeholder-like text that only describes
    a log line in `Details` or `Pitfalls` (for example `<N>` in a quoted
    message) is not checked. The first occurrence of a checked placeholder, in
    any section, must be on a defining line. A defining line is a line of
    `Summary`, `Details` or of the `Commands` section outside a table row that
    either starts as a bullet with a placeholder (`- <A> ...`), or carries a
    definition marker after its first placeholder. That treats a definition
    list ("`<A>` is ..., `<B>` the rest") as defining every entry in the list.
    Placeholders in the front matter are not seen: `body` is the text after it.
    Lower-case angle forms are ignored.
    """
    lines = body.split("\n")
    in_commands = False
    command_names = set()
    for line in lines:
        if line.startswith("## "):
            in_commands = line[3:].strip() == "Commands"
        elif in_commands:
            command_names.update(PLACEHOLDER_RE.findall(line))
    section = None
    started = False
    seen = set()
    for line in lines:
        if not started:
            started = line.strip().startswith("# ")
            continue
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        names = PLACEHOLDER_RE.findall(line)
        if not names:
            continue
        first = PLACEHOLDER_RE.search(line)
        after = line[first.end():]
        can_define = section in ("Summary", "Details") or (
            section == "Commands" and not line.lstrip().startswith("|"))
        defining = can_define and (
            bool(BULLET_DEFINES_RE.match(line))
            or any(marker in after for marker in DEFINITION_MARKERS))
        for name in names:
            if name in seen:
                continue
            seen.add(name)
            if not defining and name in command_names:
                rep.warn(where, f"placeholder {name} is used before it is defined")


def state_changing(command):
    """Heuristic: does `command` look like it may change host state (lint)?

    This is a heuristic, not a proof. It looks for `sysctl` writes, shell
    redirections into `/proc` or `/sys`, `echo` with a redirection, and a list
    of verbs and flags known to write state. A match means a human must check
    whether a `CONFIRM WITH HUMAN:` line is needed.

    Two exemptions: a `>` that closes a `<NAME>` placeholder (as in
    `cat /proc/<PID>/syscall`) is not a redirect, and `modprobe
    --dump-modversions` only reads a module, so it is not state-changing.
    """
    if re.search(r"\bsysctl\s+-w\b", command):
        return True
    match = re.search(r"\bsysctl\b(.*)", command)
    if match and re.search(r"\b[A-Za-z0-9_.*/-]+\s*=", match.group(1)):
        return True
    # Placeholders are blanked to the same length, so the `>` that closes one
    # is no longer seen by REDIRECT_RE; positions still index `command`.
    masked = ANY_PLACEHOLDER_RE.sub(lambda m: "_" * len(m.group(0)), command)
    for redirect in REDIRECT_RE.finditer(masked):
        target = command[redirect.start(2):redirect.end(2)]
        if target.startswith(("/proc", "/sys")):
            return True
    if re.search(r"\becho\b", command):
        tail = masked[masked.find("echo"):]
        if REDIRECT_RE.search(tail):
            return True
    for segment in SEGMENT_SPLIT_RE.split(command):
        words = segment.split()
        while words and (words[0] in ("sudo", "env", "nohup")
                         or re.match(r"[A-Za-z_]\w*=", words[0])):
            skip = 1
            if words[0] == "sudo":
                while skip < len(words) and words[skip].startswith("-"):
                    skip += 1
            words = words[skip:]
        if not words:
            continue
        head = words[0].rsplit("/", 1)[-1]
        if head in STATE_WORDS and not (head == "mount" and len(words) == 1) \
                and not (head == "modprobe" and words[1:2] == ["--dump-modversions"]):
            return True
        if head not in READER_WORDS and "drop_caches" in segment:
            return True
        if head == "dmesg" and any(
                word in ("-c", "-C", "--clear", "--read-clear")
                for word in words[1:]):
            return True
        if head == "tee" and any(
                word.startswith(("/proc", "/sys")) for word in words[1:]):
            return True
    for flag in STATE_FLAGS:
        if re.search(r"(?<![\w-])" + re.escape(flag) + r"\b", command):
            return True
    return bool(SYSTEMCTL_VERBS_RE.search(command))


def check_confirms(rep, where, section):
    """Warn on a state-changing row with no `CONFIRM WITH HUMAN:` line above it.

    The scan keeps the order of the `## Commands` section: a confirm line only
    covers rows that come after it. Session rows (`crash> `, `gdb> `) are
    skipped because they run inside the debugger, not on the host shell.
    """
    confirmed = False
    for line in section.split("\n"):
        if CONFIRM in line:
            confirmed = True
            continue
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) != 3:
            continue
        family, command, _tag = cells
        if family.lower() == "family":
            continue
        command = command.strip(" `")
        if not command or command.startswith("n/a"):
            continue
        if command.startswith(("crash> ", "gdb> ")):
            continue
        if state_changing(command) and not confirmed:
            rep.warn(where, "command may change state; no CONFIRM WITH HUMAN "
                            "line before it (heuristic, check)")


def lab_record_ids(rep, where, fm):
    """Check the `lab_record` list rule (dev/lab.md 7a); return the
    well-formed run ids, each once, in order."""
    value = fm["lab_record"]
    if not isinstance(value, list):
        rep.error(where, "`lab_record` must be an inline list of run ids, "
                         "`[YYYYMMDD-xxxxxxxx, ...]`")
        return []
    if not value:
        rep.error(where, "`lab_record` must not be empty; drop the key when no row is `lab`")
        return []
    ids, seen = [], set()
    for item in value:
        if not lib.RUN_ID_RE.match(str(item)):
            rep.error(where, f"`lab_record` item `{item}` is not a run id "
                             "(YYYYMMDD- and 8 lowercase hex)")
        elif item in seen:
            rep.error(where, f"`lab_record` repeats run id `{item}`")
        else:
            seen.add(item)
            ids.append(item)
    return ids


def check_lab(rep, where, fm, lab_rows):
    """Every `lab` row must be covered by results named in `lab_record`
    (dev/lab.md 7, ADR 0014). `lab_rows` holds (family, command) cells."""
    if "lab_record" not in fm:
        return
    ids = lab_record_ids(rep, where, fm)
    if not lab_rows:
        rep.warn(where, "`lab_record` is present but no row is tagged `lab`")
        return
    refresh = "run `tools/lab apply --refresh`"
    card_id = fm.get("id")
    results = {}
    for run_id in ids:
        try:
            data = lib.load_lab_result(run_id, LAB_RESULTS)
        except lib.LabResultError as exc:
            rep.error(where, f"`lab_record` run `{run_id}`: {exc}; {refresh}")
            continue
        if data.get("card") != card_id:
            rep.error(where, f"`lab_record` run `{run_id}` is a result for card "
                             f"`{data.get('card')}`, not this card; {refresh}")
            continue
        results[run_id] = data
    releases = fm.get("releases") if isinstance(fm.get("releases"), list) else []
    used = set()
    for family, command in lab_rows:
        row = f"`lab` row `{family}` `{command}`"
        fingerprint = lib.row_fingerprint(family, command)
        cover = lib.lab_coverage(releases, family, command, list(results.values()), card_id)
        for run_id, data in results.items():
            if lib.lab_coverage(releases, family, command, [data], card_id)["newest"]:
                used.add(run_id)
        if cover["covered"]:
            continue
        if not any((d.get("row") or {}).get("fingerprint") == fingerprint
                   for d in results.values()):
            rep.error(where, f"{row}: no result in `lab_record` carries this row's "
                             f"fingerprint (the row text changed or was never run); {refresh}")
        else:
            missing = ", ".join(cover["missing"]) or family
            rep.error(where, f"{row}: lab coverage lost, no passing result for "
                             f"{missing} within the card's `releases`; {refresh}")
    for run_id in results:
        if run_id not in used:
            rep.warn(where, f"`lab_record` run `{run_id}` is used by no `lab` row")


def check_commands(rep, where, section, fm, tags_used, lab_rows=None, command_rows=None):
    rows = table_rows(section)
    if not rows:
        rep.error(where, f"`## Commands` needs a `| Family | Command | Verified |` table")
        return
    if [cell.lower() for cell in rows[0]] != ["family", "command", "verified"]:
        rep.error(where, "`## Commands` table header must be `| Family | Command | Verified |`")
        return
    if len(rows) < 2 or len(rows[1]) != 3 or not all(SEP_CELL_RE.match(c) for c in rows[1]):
        rep.error(where, "`## Commands` table needs a `| - | - | - |` separator row")
        return
    families = set()
    all_commands, family_commands = set(), []
    for cells in rows[2:]:
        if len(cells) != 3:
            rep.error(where, "`## Commands` row must hold 3 cells; a pipe inside a cell is not allowed")
            continue
        family, command, tag = cells
        if family not in ROW_FAMILIES:
            rep.error(where, f"unknown family `{family}` in `## Commands`")
        if not command:
            rep.error(where, "empty command cell in `## Commands`")
        elif command.startswith("n/a"):
            # A row with no command is not a command: it cannot carry a tag.
            if not re.match(r"^n/a: \S", command):
                rep.error(where, "`n/a` needs a reason: `n/a: <reason>`")
            if tag != "none":
                rep.error(where, "an `n/a:` row must have `none` in the Verified cell")
            continue
        if tag not in lib.TAGS:
            rep.error(where, f"unknown command tag `{tag}`")
            continue
        tags_used.add(tag)
        families.add(family)
        if command_rows is not None:
            command_rows.append((command, tag))
        if tag == "lab" and lab_rows is not None:
            lab_rows.append((family, command))
        command_key = command.strip(" `")
        if tag == "man" and (PATH_TOKEN_RE.search(command_key)
                             or any(m in command_key for m in SESSION_MARKERS)):
            rep.warn(where, "row tagged man names a path or a session; "
                            "the brief says unverified")
        if family == "all":
            all_commands.add(command_key)
        else:
            family_commands.append(command_key)
    covered = {lib.RELEASES.get(f, "debian" if f == "ubuntu" else f) for f in families}
    if families and "all" not in families and not {"rhel", "sles", "debian"} <= covered:
        rep.error(where, "need an `all` row or rows covering rhel, sles and debian (release rows count)")
    if all_commands.intersection(family_commands):
        rep.warn(where, "family row repeats the command of an `all` row")
    for line in section.split("\n"):
        if line.startswith(CONFIRM):
            if len(line) <= len(CONFIRM) + 1:
                rep.error(where, f"`{CONFIRM}` needs an impact after the colon")
            if fm.get("risk") == "read-only":
                rep.error(where, f"a `{CONFIRM}` line means `risk:` must be at least `intrusive`")


def check_card(rep, card, card_ids):
    where = card.rel
    for err in card.errors:
        rep.error(where, err)
    fm = card.fm
    if card.errors and not fm:
        return

    for key in lib.CARD_KEYS:
        if key not in fm:
            if key == "symptoms":
                rep.warn(where, "no `symptoms`; add 2 to 6 short phrases a user would paste")
            else:
                rep.error(where, f"missing front matter key `{key}`")
    for key in fm:
        if key not in lib.CARD_KEYS and key not in lib.CARD_OPTIONAL_KEYS:
            rep.error(where, f"unknown front matter key `{key}`")
    if any(k not in fm for k in lib.CARD_KEYS if k != "symptoms"):
        return

    if not ID_RE.match(str(fm["id"])) or fm["id"] != card.path.stem:
        rep.error(where, "`id` must be a slug equal to the file name")
    title = fm["title"]
    if not isinstance(title, str) or not title:
        rep.error(where, "`title` must be one non-empty line")
    elif len(title) > TITLE_MAX:
        rep.error(where, f"`title` is {len(title)} characters; the limit is {TITLE_MAX}")
    if fm["topic"] != card.path.parent.name or fm["topic"] not in lib.TOPICS:
        rep.error(where, f"`topic` must equal the folder name and be one of {lib.TOPICS}")
    if fm["type"] not in lib.TYPES:
        rep.error(where, f"`type` must be one of {lib.TYPES}")

    families = fm["families"] if isinstance(fm["families"], list) else []
    if not families or not (set(families) <= set(lib.FAMILIES) or families == ["all"]):
        rep.error(where, f"`families` must be a non-empty subset of {lib.FAMILIES}, or `[all]`")
    releases = fm["releases"] if isinstance(fm["releases"], list) else []
    if not releases or not (set(releases) <= set(lib.RELEASES) or releases == ["all"]):
        rep.error(where, "`releases` must be a non-empty subset of the supported releases, or `[all]`")
    if fm["arch"] != lib.ARCHES:
        rep.error(where, f"`arch` must be `{lib.ARCHES}`")
    tools = fm["tools"] if isinstance(fm["tools"], list) else []
    if not tools:
        rep.error(where, "`tools` must list at least one lowercase tool name")
    elif not all(TOOL_RE.match(str(t)) for t in tools):
        rep.error(where, "`tools` items must be lowercase tool names")
    artifacts = fm["artifacts"] if isinstance(fm["artifacts"], list) else []
    if not artifacts or not set(artifacts) <= set(lib.ARTIFACTS):
        rep.error(where, f"`artifacts` must be a non-empty subset of {lib.ARTIFACTS}")
    symptoms = fm.get("symptoms")
    if symptoms is not None:
        if not isinstance(symptoms, list) or not 2 <= len(symptoms) <= 6:
            rep.error(where, "`symptoms` must be a list of 2 to 6 short phrases")
        elif not all(str(s) for s in symptoms):
            rep.error(where, "`symptoms` items must be non-empty")
    if fm["verified"] not in lib.TAGS and fm["verified"] != "none":
        rep.error(where, f"`verified` must be `none` or one of {lib.TAGS}")
    if fm["risk"] not in lib.RISKS:
        rep.error(where, f"`risk` must be one of {lib.RISKS}")
    if not DATE_RE.match(str(fm["updated"])):
        rep.error(where, "`updated` must be YYYY-MM-DD")
    if "sources" in fm:
        sources = fm["sources"]
        if not isinstance(sources, list) or not sources:
            rep.error(where, "`sources` must be a non-empty list of https:// URLs")
        elif not all(str(s).startswith("https://") for s in sources):
            rep.error(where, "`sources` items must be https:// URLs")
    body = card.body
    lines = [line for line in body.split("\n") if line.strip()]
    if not lines or lines[0].strip() != f"# {title}":
        rep.error(where, "the H1 heading must repeat `title` exactly")

    sections = lib.sections(body)
    found = list(sections)
    for name in found:
        if name not in lib.CARD_SECTIONS:
            rep.error(where, f"unknown section `## {name}`; allowed: {lib.CARD_SECTIONS}")
    order = [name for name in found if name in lib.CARD_SECTIONS]
    if order != sorted(order, key=lib.CARD_SECTIONS.index):
        rep.error(where, f"sections out of order: {order}")
    for name in ("Summary", "Details"):
        if name not in sections:
            rep.error(where, f"missing required section `## {name}`")
        elif not sections[name].strip():
            rep.error(where, f"`## {name}` is empty")

    tags_used, lab_rows, command_rows = set(), [], []
    if "Commands" in sections:
        check_commands(rep, where, sections["Commands"], fm, tags_used, lab_rows,
                       command_rows)
        check_confirms(rep, where, sections["Commands"])
    check_placeholders(rep, where, body)
    tool = fm.get("tool")
    if tool is not None:
        known_tools = fm["tools"] if isinstance(fm["tools"], list) else []
        if tool not in known_tools:
            rep.error(where, f"`tool: {tool}` must be one of the card's `tools`")
        if not command_rows:
            rep.error(where, "`tool` must be absent when the card has no command rows")
        led_by_tool = [tag for command, tag in command_rows
                       if lib.leading_binary(command) == tool]
        expected = lib.subject_verified(command_rows, tool)
        if led_by_tool:
            if fm["verified"] != expected:
                rep.error(where, f"`verified: {fm['verified']}` must equal the lowest "
                                 f"tag of the rows of `tool: {tool}` (`{expected}`)")
        elif fm["verified"] != "unverified":
            rep.error(where, f"`verified: {fm['verified']}` must be `unverified`: "
                             f"no command row runs `tool: {tool}`")
        if "lab" in tags_used and "lab_record" not in fm:
            rep.error(where, "`lab` tags require `lab_record` in front matter; "
                             "run `tools/lab apply --refresh`")
    elif command_rows:
        expected = lib.subject_verified(command_rows, None)
        if fm["verified"] != expected:
            rep.error(where, f"`verified: {fm['verified']}` must equal the lowest tag used (`{expected}`)")
        if "lab" in tags_used and "lab_record" not in fm:
            rep.error(where, "`lab` tags require `lab_record` in front matter; "
                             "run `tools/lab apply --refresh`")
    elif fm["verified"] != "none":
        rep.error(where, "`verified` must be `none` when the card has no command rows")
    check_lab(rep, where, fm, lab_rows)

    if "Related" in sections:
        for line in sections["Related"].split("\n"):
            if not line.strip():
                continue
            match = re.match(r"^- ([a-z0-9]+(?:-[a-z0-9]+)*): \S", line)
            if not match:
                rep.error(where, f"bad `## Related` line: {line!r}")
            elif match.group(1) not in card_ids:
                rep.error(where, f"`## Related` links to unknown card `{match.group(1)}`")

    tokens = lib.tokens(card.text)
    if tokens > TOKEN_ERROR:
        rep.error(where, f"~{tokens} tokens exceeds the hard limit {TOKEN_ERROR}")
    if tokens < TOKEN_MIN:
        rep.error(where, f"~{tokens} tokens is under the minimum {TOKEN_MIN}")


def check_skill(rep, sd, known_ids):
    where = f"skills/{sd.name}"
    text = (sd / "SKILL.md").read_text(encoding="utf-8")
    fm_text, body = lib.split_front_matter(text)
    if fm_text is None:
        rep.error(where, "SKILL.md has no front matter")
        return
    fm, errs = lib.parse_yaml_subset(fm_text)
    for err in errs:
        rep.error(where, err)
    for key in fm:
        if key not in lib.SKILL_KEYS:
            rep.error(where, f"frontmatter key `{key}` is not defined by agentskills.io")
    name = fm.get("name", "")
    if name != sd.name or not ID_RE.match(name) or len(name) > 64:
        rep.error(where, "`name` must equal the folder name and be a lowercase hyphen slug up to 64 chars")
    desc = fm.get("description", "")
    if not desc or len(desc) > 1024:
        rep.error(where, "`description` must be 1 to 1024 characters")
    elif len(desc) > DESC_WARN:
        rep.warn(where, f"description is {len(desc)} chars; keep it under about {DESC_WARN}")
    tokens = lib.tokens(body)
    if tokens > SKILL_BODY_ERROR:
        rep.error(where, f"body ~{tokens} tokens exceeds hard limit {SKILL_BODY_ERROR}")
    elif tokens > SKILL_BODY_WARN:
        rep.warn(where, f"body ~{tokens} tokens exceeds budget {SKILL_BODY_WARN}")
    if "unverified" not in body.lower():
        rep.error(where, "body must tell the agent to say `unverified` for commands tagged unverified")
    if "../" in text:
        rep.error(where, "`../` is not allowed in a skill")
    for path in sd.rglob("*"):
        if path.is_symlink():
            rep.error(where, f"symlink not allowed: {path.relative_to(sd)}")
    refs = build.skill_refs(sd)
    if not refs:
        rep.warn(where, "skill references no cards")
    for rid in refs:
        if rid not in known_ids:
            rep.error(where, f"references unknown card `{rid}`")
    refs_dir = sd / "references"
    if refs_dir.exists():
        for path in refs_dir.iterdir():
            if path.stem not in refs:
                rep.error(where, f"orphan file in references/: {path.name} (run tools/build.py)")


def check_skill_copies(rep):
    for dst, src in build.expected_skill_files().items():
        rel = dst.relative_to(lib.ROOT).as_posix()
        if not dst.exists():
            rep.error(rel, "missing generated copy; run tools/build.py")
        elif dst.read_bytes() != src.read_bytes():
            rep.error(rel, "differs from its source card; run tools/build.py")


def check_index(rep, root=None):
    """deck/index.jsonl must be byte-identical to what tools/export.py writes."""
    root = Path(root) if root is not None else lib.ROOT
    index = root / "deck" / "index.jsonl"
    try:
        _, content = export.render(str(root / "deck" / "cards"))
    except export.ExportError:
        return  # the card errors behind it are reported by check_card
    if not index.is_file():
        rep.error("deck/index.jsonl", "missing; run tools/export.py")
    elif index.read_bytes() != content.encode("utf-8"):
        rep.error("deck/index.jsonl", "out of date; run tools/export.py")


def load_skeleton():
    """The tools/skeleton module, loaded once per run."""
    global _skeleton
    if _skeleton is None:
        loader = importlib.machinery.SourceFileLoader("skeleton_checks", str(SKELETON))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        module = importlib.util.module_from_spec(spec)
        loader.exec_module(module)
        _skeleton = module
    return _skeleton


def check_skeleton(rep, sd):
    """Checks for a skill that opted in with `#!` manifest headers (dev/skeleton.md)."""
    manifest = sd / "references.txt"
    if not manifest.is_file():
        return
    if not any(line.startswith("#!")
               for line in manifest.read_text(encoding="utf-8").split("\n")):
        return
    try:
        module = load_skeleton()
        errors, warnings = module.check_skill(sd)
    except (OSError, ImportError) as exc:
        rep.error(f"skills/{sd.name}", f"tools/skeleton checks are unavailable: {exc}")
        return
    for message in errors:
        rep.error(f"skills/{sd.name}", message)
    for message in warnings:
        rep.warn(f"skills/{sd.name}", message)


def resolve_dir(path):
    if path.is_absolute():
        return path
    cwd = Path.cwd() / path
    return cwd if cwd.is_dir() else lib.ROOT / path


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-q", action="store_true", help="print errors only, not warnings")
    parser.add_argument("--cards-dir", type=Path,
                        help="validate only the card tree at this path, without skills")
    args = parser.parse_args()

    rep = Report()
    cards_only = args.cards_dir is not None
    cards_dir = resolve_dir(args.cards_dir) if cards_only else lib.CARDS
    if not cards_dir.is_dir():
        print(f"ERROR {cards_dir}: not a directory")
        return 2
    cards = lib.load_cards(cards_dir)
    if not cards:
        rep.error("cards", f"no cards found under {cards_dir}")
    ids = [card.id for card in cards]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        rep.error("cards", f"duplicate id `{dup}`")
    for card in cards:
        check_card(rep, card, set(ids))

    skills = []
    if not cards_only:
        known = set(ids)
        skills = build.skill_dirs()
        for sd in skills:
            check_skill(rep, sd, known)
            check_skeleton(rep, sd)
        check_skill_copies(rep)
        check_index(rep)

    for line in rep.errors + ([] if args.q else rep.warnings):
        print(line)
    print(f"{len(cards)} cards, {len(skills)} skills: "
          f"{len(rep.errors)} errors, {len(rep.warnings)} warnings")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
