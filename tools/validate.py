#!/usr/bin/env python3
"""Validate the cards of the deck and the skills that deal them.

Rules come from `dev/card-spec.md` (schema, sections, validator rules),
`AGENTS.md` (family coverage, safety, size) and `dev/man-check.md` (command
tags). Exit 1 on any error.

Usage:
  tools/validate.py [-q]                 cards in deck/cards plus skills
  tools/validate.py --cards-dir DIR      only the card tree at DIR (drafts, tests)

Runbooks are no longer a deliverable (ADR 0004); their text is reshaped into
cards by other tasks, so this script does not gate on them. The generated root
files were replaced by the deck index (T012).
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

# The generated parts of a SKILL.md are checked by tools/skeleton (T173). It is
# loaded on demand: a repository without an opted-in skill never needs it.
SKELETON = Path(__file__).resolve().parent / "skeleton"
_skeleton = None

ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TOOL_RE = re.compile(r"^[a-z0-9][a-z0-9._+-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SEP_CELL_RE = re.compile(r"^-+$")
ROW_FAMILIES = {"all", "rhel", "sles", "debian", "ubuntu"} | set(lib.RELEASES)
TOKEN_MIN, TOKEN_WARN, TOKEN_ERROR = 120, 600, 700
TITLE_MAX = 80
SKILL_BODY_WARN, SKILL_BODY_ERROR = 1000, 1500
DESC_WARN = 300
CONFIRM = "CONFIRM WITH HUMAN:"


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


def check_commands(rep, where, section, fm, tags_used):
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
        command_key = command.strip(" `")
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
    if "lab_record" in fm and not isinstance(fm["lab_record"], str):
        rep.error(where, "`lab_record` must be one line of human-recorded evidence")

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

    tags_used = set()
    if "Commands" in sections:
        check_commands(rep, where, sections["Commands"], fm, tags_used)
    if tags_used:
        lowest = min(tags_used, key=lib.TAGS.index)
        if fm["verified"] != lowest:
            rep.error(where, f"`verified: {fm['verified']}` must equal the lowest tag used (`{lowest}`)")
        if "lab" in tags_used and "lab_record" not in fm:
            rep.error(where, "`lab` tags require `lab_record` in front matter")
    elif fm["verified"] != "none":
        rep.error(where, "`verified` must be `none` when the card has no command rows")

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
    elif tokens > TOKEN_WARN:
        rep.warn(where, f"~{tokens} tokens is over the {TOKEN_WARN} budget; split the card")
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


def check_skill_copies(rep, runbooks):
    for dst, src in build.expected_skill_files(runbooks).items():
        rel = dst.relative_to(lib.ROOT).as_posix()
        if not dst.exists():
            rep.error(rel, "missing generated copy; run tools/build.py")
        elif dst.read_bytes() != src.read_bytes():
            rep.error(rel, "differs from its source card; run tools/build.py")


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
        runbooks = lib.load_runbooks()
        known = set(ids) | {rb.id for rb in runbooks}
        skills = build.skill_dirs()
        for sd in skills:
            check_skill(rep, sd, known)
            check_skeleton(rep, sd)
        check_skill_copies(rep, runbooks)

    for line in rep.errors + ([] if args.q else rep.warnings):
        print(line)
    print(f"{len(cards)} cards, {len(skills)} skills: "
          f"{len(rep.errors)} errors, {len(rep.warnings)} warnings")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
