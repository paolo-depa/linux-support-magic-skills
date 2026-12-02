#!/usr/bin/env python3
"""Export the deck index: one JSONL record per card.

Usage:
  tools/export.py             write deck/index.jsonl
  tools/export.py --check     exit 0 only when the file on disk is byte-identical
  tools/export.py --out PATH  write somewhere else
  tools/export.py --cards-dir DIR --out PATH  index a card set outside the deck

`--cards-dir` replaces the deck cards for this run and is allowed only together
with `--out`, and only when the resolved `--out` lies under `/tmp/opencode/`.
The directory must lie under `/tmp/opencode/` or inside the repository, hold at
least one card, and is never added to the deck. `deck/index.jsonl` is never
read or written in this form.

One record per card, sorted by id, no timestamps. Standard library only.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _lib as lib  # noqa: E402

DEFAULT_OUT = lib.ROOT / "deck" / "index.jsonl"
SCRATCH = Path("/tmp/opencode")
HEADER_FIELDS = ["topic", "type", "families", "releases", "tools"]


class ExportError(Exception):
    """A card cannot be exported without producing a bad record."""


def display(path):
    try:
        return path.relative_to(lib.ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def strip_blank_lines(text):
    lines = text.split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def render_items(value, field, rel):
    if not isinstance(value, list):
        raise ExportError(f"{rel}: front matter key {field!r} must be a list")
    return ", ".join(str(item) for item in value)


def render_text(card, rel):
    if not isinstance(card.fm["title"], str):
        raise ExportError(f"{rel}: front matter key 'title' must be a string")
    header = []
    for field in HEADER_FIELDS:
        value = card.fm[field]
        if field in ("topic", "type"):
            if not isinstance(value, str):
                raise ExportError(f"{rel}: front matter key {field!r} must be a string")
            header.append(value)
        else:
            header.append(render_items(value, field, rel))
    symptoms = card.fm.get("symptoms")
    lines = "[" + " | ".join(header) + "] " + card.fm["title"] + "\n"
    if symptoms:
        lines += "Symptoms: " + render_items(symptoms, "symptoms", rel) + "\n"
    return lines + strip_blank_lines(card.body)


def render(directory=None):
    try:
        cards = lib.load_cards(directory)
    except (OSError, UnicodeDecodeError) as exc:
        raise ExportError(f"cannot read the cards: {exc}")
    if not cards:
        raise ExportError(f"no cards found under {display(Path(directory or lib.CARDS))}")
    seen = {}
    records = []
    for card in cards:
        rel = card.rel
        if card.errors:
            raise ExportError(f"{rel}: " + "; ".join(card.errors))
        missing = [key for key in lib.CARD_KEYS if key not in card.fm]
        if missing:
            raise ExportError(f"{rel}: missing required front matter key(s): {', '.join(missing)}")
        card_id = card.fm["id"]
        if not isinstance(card_id, str) or not card_id:
            raise ExportError(f"{rel}: front matter key 'id' must be a non-empty string")
        if card_id in seen:
            raise ExportError(f"duplicate card id {card_id!r} in {seen[card_id]} and {rel}")
        seen[card_id] = rel
        text = render_text(card, rel)
        records.append({
            "id": card_id,
            "text": text,
            "meta": card.fm,
            "tokens": lib.tokens(text),
            "hash": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        })
    records.sort(key=lambda record: record["id"])
    content = "\n".join(json.dumps(record, ensure_ascii=False) for record in records) + "\n"
    return records, content


def under(path, root):
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def guard_cards_dir(cards_dir, out):
    """Return an error message for a `--cards-dir` run that is not allowed, else None."""
    if out is None:
        return "--cards-dir needs --out"
    if not under(out.resolve(), SCRATCH.resolve()):
        return f"--cards-dir writes only under {SCRATCH.as_posix()}/: {out}"
    directory = cards_dir.resolve()
    if not directory.is_dir():
        return f"cards directory {display(cards_dir)} does not exist or is not a directory"
    if not (under(directory, SCRATCH.resolve()) or under(directory, lib.ROOT)):
        return f"cards directory {display(cards_dir)} is outside {SCRATCH.as_posix()}/ and the repository"
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare with the file on disk instead of writing")
    parser.add_argument("--out", type=Path, default=None, help=f"output path (default: {display(DEFAULT_OUT)})")
    parser.add_argument("--cards-dir", type=Path, default=None,
                        help="read the cards from here instead of the deck (needs --out under /tmp/opencode/)")
    args = parser.parse_args(argv)
    if args.cards_dir is not None:
        problem = guard_cards_dir(args.cards_dir, args.out)
        if problem:
            print(f"export: {problem}", file=sys.stderr)
            return 2
    out = args.out if args.out is not None else DEFAULT_OUT

    try:
        records, content = render(args.cards_dir)
    except ExportError as exc:
        print(f"export: {exc}", file=sys.stderr)
        return 2

    data = content.encode("utf-8")
    try:
        if args.check:
            if not out.exists():
                print(f"export: {display(out)} is missing; run python3 tools/export.py", file=sys.stderr)
                return 1
            if out.read_bytes() != data:
                print(f"export: {display(out)} is out of date; run python3 tools/export.py", file=sys.stderr)
                return 1
            print(f"{len(records)} records OK: {display(out)}")
            return 0

        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
    except OSError as exc:
        print(f"export: {display(out)}: {exc.strerror or exc}", file=sys.stderr)
        return 2
    print(f"wrote {len(records)} records to {display(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
