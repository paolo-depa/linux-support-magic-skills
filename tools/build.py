#!/usr/bin/env python3
"""Generate the card copies a skill deals, and the installable archives.

Each skill owns a manifest, `skills/<name>/references.txt`: one card id per line,
`#` starts a comment. The build copies those cards from `deck/cards/` into
`skills/<name>/references/<id>.md` as real files (no symlinks), as ADR 0003
requires, and removes references that are no longer listed.

Usage:
  tools/build.py              write the reference copies
  tools/build.py --check      exit 1 if the copies on disk differ (CI)
  tools/build.py --dist DIR   also write DIR/<project>.tar.gz and per-skill zips

Standard library only.
"""

import argparse
import shutil
import sys
import tarfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _lib as lib  # noqa: E402

PROJECT = "linux-support-magic-skills"
REFERENCES = "references"


class BuildError(Exception):
    pass


UNCONVERTED = []


def skill_dirs():
    return sorted(path for path in lib.SKILLS.iterdir()
                  if path.is_dir() and (path / "SKILL.md").is_file())


def read_manifest(skill):
    path = skill / "references.txt"
    if not path.is_file():
        return None
    ids = []
    for number, raw in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if not lib.ID_RE.match(line):
            raise BuildError(f"{path}:{number}: {line!r} is not a card id")
        if line not in ids:
            ids.append(line)
    if not ids:
        raise BuildError(f"{path}: no card ids")
    return ids


def card_index():
    """{id: path} for every card, failing on a duplicate id."""
    index = {}
    for path in sorted(lib.CARDS.glob("*/*.md")):
        card_id = path.stem
        if card_id in index:
            raise BuildError(f"duplicate card id {card_id}: {index[card_id]} and {path}")
        index[card_id] = path
    if not index:
        raise BuildError(f"no cards under {lib.CARDS}")
    return index


def plan():
    """[(skill, {id: source path})] for every skill."""
    cards = card_index()
    planned = []
    unconverted = []
    for skill in skill_dirs():
        wanted = {}
        manifest = read_manifest(skill)
        if manifest is None:
            unconverted.append(skill.name)
            continue
        for card_id in manifest:
            if card_id not in cards:
                raise BuildError(f"{skill.name}: references.txt names unknown card {card_id!r}")
            wanted[card_id] = cards[card_id]
        planned.append((skill, wanted))
    UNCONVERTED[:] = unconverted
    return planned


def rendered(skill, wanted):
    """{file name: bytes} that references/ should contain."""
    return {f"{card_id}.md": source.read_bytes() for card_id, source in wanted.items()}


def write(planned):
    written = removed = 0
    for skill, wanted in planned:
        target = skill / REFERENCES
        target.mkdir(exist_ok=True)
        expected = rendered(skill, wanted)
        for name, content in expected.items():
            path = target / name
            if not path.is_file() or path.read_bytes() != content:
                path.write_bytes(content)
                written += 1
        for path in target.glob("*.md"):
            if path.name not in expected:
                path.unlink()
                removed += 1
    return written, removed


def check(planned):
    problems = []
    for skill, wanted in planned:
        target = skill / REFERENCES
        expected = rendered(skill, wanted)
        for name, content in expected.items():
            path = target / name
            if not path.is_file():
                problems.append(f"{skill.name}: missing references/{name}")
            elif path.read_bytes() != content:
                problems.append(f"{skill.name}: references/{name} is out of date")
        for path in target.glob("*.md"):
            if path.name not in expected:
                problems.append(f"{skill.name}: references/{path.name} is not in references.txt")
    return problems


def skill_reference_links(skill):
    """Ids that SKILL.md points at as references/<id>.md."""
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    return set(lib.REF_RE.findall(text))


def check_links(planned):
    problems = []
    for skill, wanted in planned:
        linked = skill_reference_links(skill)
        for card_id in sorted(linked - set(wanted)):
            problems.append(f"{skill.name}: SKILL.md links references/{card_id}.md but references.txt does not list it")
        if not linked:
            problems.append(f"{skill.name}: SKILL.md links no reference")
    return problems


def write_dist(dist):
    dist.mkdir(parents=True, exist_ok=True)
    zips = dist / "zips"
    zips.mkdir(exist_ok=True)
    tar_path = dist / f"{PROJECT}.tar.gz"
    extras = ["LICENSE", "LICENSES", "docs/INSTALL.md", "tools/install.sh"]
    with tarfile.open(tar_path, "w:gz") as tar:
        for extra in extras:
            path = lib.ROOT / extra
            if path.exists():
                tar.add(path, arcname=f"{PROJECT}/{extra}")
        for skill in skill_dirs():
            tar.add(skill, arcname=f"{PROJECT}/skills/{skill.name}")
    for skill in skill_dirs():
        with zipfile.ZipFile(zips / f"{skill.name}.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(skill.rglob("*")):
                if path.is_file():
                    archive.write(path, arcname=f"{skill.name}/{path.relative_to(skill).as_posix()}")
    return tar_path, len(skill_dirs())


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true",
                        help="report what would change instead of writing")
    parser.add_argument("--dist", type=Path, help="also write the archives into this directory")
    args = parser.parse_args(argv)

    try:
        planned = plan()
        for name in UNCONVERTED:
            print(f"WARN {name}: no references.txt yet; still deals runbook copies "
                  "(conversion task pending)", file=sys.stderr)
        problems = check_links(planned)
        if problems:
            for problem in problems:
                print(f"ERROR {problem}", file=sys.stderr)
            return 1
        if args.check:
            problems = check(planned)
            for problem in problems:
                print(f"ERROR {problem}", file=sys.stderr)
            if problems:
                return 1
            print(f"{len(planned)} skills, references up to date")
        else:
            written, removed = write(planned)
            cards = sum(len(wanted) for _, wanted in planned)
            print(f"{len(planned)} skills, {cards} references: {written} written, {removed} removed")
        if args.dist:
            tar_path, count = write_dist(args.dist)
            print(f"wrote {tar_path} and {count} skill zips")
    except BuildError as exc:
        print(f"build: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())


def skill_refs(skill):
    """Ids a skill references: its manifest, or the legacy runbook copies."""
    manifest = read_manifest(skill)
    if manifest is not None:
        return manifest
    refs = skill / REFERENCES
    if refs.is_dir():
        return sorted(path.stem for path in refs.glob("*.md"))
    return []


def expected_skill_files(_runbooks=None):
    """{reference path: source card path} for every converted skill."""
    expected = {}
    for skill, wanted in plan():
        for card_id, source in wanted.items():
            expected[skill / REFERENCES / f"{card_id}.md"] = source
    return expected


if __name__ == "__main__":
    sys.exit(main())
