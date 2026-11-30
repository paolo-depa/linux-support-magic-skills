#!/usr/bin/env python3
"""Export the deck index: one JSONL record per card.

Usage:
  tools/export.py             write deck/index.jsonl
  tools/export.py --check     exit 0 only when the file on disk is byte-identical
  tools/export.py --out PATH  write somewhere else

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


def render():
    cards = lib.load_cards()
    if not cards:
        raise ExportError(f"no cards found under {display(lib.CARDS)}")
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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare with the file on disk instead of writing")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help=f"output path (default: {display(DEFAULT_OUT)})")
    args = parser.parse_args(argv)

    try:
        records, content = render()
    except ExportError as exc:
        print(f"export: {exc}", file=sys.stderr)
        return 2

    out = args.out
    data = content.encode("utf-8")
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
    print(f"wrote {len(records)} records to {display(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
