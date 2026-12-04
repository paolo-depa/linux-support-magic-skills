"""Shared helpers and the deck vocabulary. Standard library only."""

import fnmatch
import math
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
REF_RE = re.compile(r"references/([a-z0-9]+(?:-[a-z0-9]+)*)\.md")
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
CARDS = ROOT / "deck" / "cards"

TOPICS = [
    "vmcore", "kernel-log", "system-log", "process-core",
    "binary-analysis", "debug-artifacts", "support-bundles",
    "performance", "live-system", "packages", "time-dns-tls", "ha-cluster",
    "hardware",
]
TYPES = ["concept", "howto", "reference", "pitfall", "decode"]
ARCHES = ["x86_64"]
ARTIFACTS = [
    "vmcore", "core", "vmlinux", "debuginfo", "kernel-log",
    "log", "live", "binary", "sosreport", "supportconfig", "source", "build",
]
CARD_SECTIONS = ["Summary", "Details", "Commands", "Pitfalls", "Related"]
CARD_KEYS = [
    "id", "title", "topic", "type", "families", "releases", "arch",
    "tools", "artifacts", "symptoms", "verified", "risk", "updated",
]
CARD_OPTIONAL_KEYS = ["sources", "lab_record"]
FAMILIES = ["rhel", "sles", "debian"]
RELEASES = {
    "rhel8": "rhel", "rhel9": "rhel", "rhel10": "rhel",
    "sles15sp6": "sles", "sles15sp7": "sles", "sles16": "sles",
    "debian12": "debian", "debian13": "debian",
    "ubuntu2204": "debian", "ubuntu2404": "debian",
}
RISKS = ["read-only", "intrusive", "disruptive"]
TAGS = ["unverified", "man", "lab"]
SKILL_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


def tokens(text):
    return math.ceil(len(text) / 3.5)


DEBUG_GLOBS = ("vmcore*", "vmlinux*", "core", "core.*", "*.debug")
COST_PREFIX = "cost: "
LANE_COST_PREFIX = "lane-cost: "
COST_NUMBERS = r"in=([0-9]+) out=([0-9]+)"


def is_inside(base, path):
    """True when `path` is `base` or lies below it; both are pathlib.Path."""
    return path == base or base in path.parents


def debug_name(name):
    """True when a file name matches a debug-artifact glob (case-sensitive)."""
    return any(fnmatch.fnmatchcase(name, pattern) for pattern in DEBUG_GLOBS)


def fence_step(line, fence):
    """Next code-fence state for one trimmed line: `fence` is None outside a
    fence, else (character, length) of the opener. A fence opens at three or
    more backticks or tildes (a backtick opener holds no other backtick) and
    closes at the same character, at least as long, with nothing after it."""
    char = line[:1]
    if char not in ("`", "~"):
        return fence
    length = len(line) - len(line.lstrip(char))
    if length < 3:
        return fence
    rest = line[length:]
    if fence is None:
        return None if char == "`" and "`" in rest else (char, length)
    if char == fence[0] and length >= fence[1] and not rest.strip():
        return None
    return fence


def printable(text, limit=None):
    """Text for output: control (Cc) and format (Cf) characters become a space;
    optionally cut at `limit` characters first."""
    return "".join(" " if unicodedata.category(char) in ("Cc", "Cf") else char
                   for char in text[:limit])


def cost_numbers(value):
    """(in, out) as ints when `value` starts with `in=<n> out=<n>`; text after
    the numbers is ignored. None otherwise."""
    match = re.match(COST_NUMBERS, value)
    return (int(match.group(1)), int(match.group(2))) if match else None


def split_front_matter(text):
    """Return (front_matter_text, body) or (None, text)."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    return text[4:end], text[end + 5:]


def _scalar(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_yaml_subset(text):
    """Parse `key: value`, inline `[a, b]` lists, and one-level nested maps."""
    data, errors, current = {}, [], None
    for raw in text.split("\n"):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indented = raw.startswith((" ", "\t"))
        if ":" not in raw:
            errors.append(f"unparseable front matter line: {raw!r}")
            continue
        key, _, value = raw.strip().partition(":")
        key = key.strip()
        if indented:
            if current is None or not isinstance(data.get(current), dict):
                errors.append(f"unexpected indented line: {raw!r}")
            else:
                data[current][key] = _scalar(value)
            continue
        current = key
        value = value.strip()
        if key in data:
            errors.append(f"duplicate key: {key}")
        if value == "":
            data[key] = {}
        elif value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            data[key] = [_scalar(v) for v in inner.split(",")] if inner else []
        else:
            data[key] = _scalar(value)
    return data, errors


@dataclass
class Card:
    path: Path
    text: str
    fm: dict
    body: str
    errors: list = field(default_factory=list)

    @property
    def id(self):
        return self.fm.get("id", self.path.stem)

    @property
    def rel(self):
        try:
            return self.path.relative_to(ROOT).as_posix()
        except ValueError:
            return self.path.as_posix()


def load_card(path):
    text = path.read_text(encoding="utf-8")
    fm_text, body = split_front_matter(text)
    if fm_text is None:
        return Card(path, text, {}, text, ["missing or unterminated front matter"])
    fm, errors = parse_yaml_subset(fm_text)
    return Card(path, text, fm, body, errors)


def load_cards(directory=None):
    return [load_card(p) for p in sorted(Path(directory or CARDS).glob("*/*.md"))]


def sections(body):
    """Map H2 title -> text, preserving order. Ignores fences when matching headings."""
    result, current, fenced = {}, None, False
    for line in body.split("\n"):
        if line.startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            current = line[3:].strip()
            result[current] = []
        elif current is not None:
            result[current].append(line)
    return {k: "\n".join(v).strip("\n") for k, v in result.items()}
