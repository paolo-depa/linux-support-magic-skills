"""Shared helpers and the deck vocabulary. Standard library only."""

import fnmatch
import hashlib
import json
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
CARD_OPTIONAL_KEYS = ["sources", "lab_record", "tool"]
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


# --- Lab helpers (dev/lab.md sections 6 and 7). tools/lab and tools/validate.py
# both call these, so the tool and the validator cannot disagree.

RUN_ID_RE = re.compile(r"^[0-9]{8}-[0-9a-f]{8}$")
LAB_RESULTS = ROOT / "dev" / "lab" / "results"
LAB_FP_PREFIX = "lab-fp1\n"
# Coverage minimum: passing releases needed per needed family (dev/lab.md 7a).
# Requiring every release of a family is deferred; it changes only this value.
LAB_RELEASES_PER_FAMILY = 1
_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


def normalize_command(cell):
    """Command cell for comparison: NFC, every backtick removed, whitespace
    runs collapsed to one space, ends trimmed."""
    text = unicodedata.normalize("NFC", cell).replace("`", "")
    return " ".join(text.split())


def command_text(cell):
    """Command cell as it is executed: trimmed, one surrounding backtick pair
    removed, nothing else changed."""
    text = cell.strip()
    if len(text) >= 2 and text[0] == "`" and text[-1] == "`":
        text = text[1:-1]
    return text


def row_fingerprint(family_cell, command_cell):
    """sha256 hex of the lab fingerprint of one Commands row (dev/lab.md 7)."""
    data = (LAB_FP_PREFIX + family_cell.strip().lower() + "\n"
            + normalize_command(command_cell))
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


# --- The card-level `verified` reading (ADR 0015, decisions 4, 6 and 7).
# One implementation, called by the validator and by both writers.

LEADING_BINARY_RE = re.compile(r"^[a-z][a-z0-9_.+-]*$")
CODE_KEYWORDS = frozenset(
    ["from", "import", "for", "while", "if", "print", "do", "done", "then"])
_ASSIGNMENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")


def _is_assignment(token):
    return bool(_ASSIGNMENT_RE.match(token))


def leading_binary(command_cell):
    """The leading binary of a Commands row (ADR 0015 decision 4), or None.

    Backticks are removed and white space collapsed (normalize_command); the
    closed prefix list `sudo`, `env` (with its `-u NAME` pairs and
    `NAME=value` words) and bare `NAME=value` words is dropped; a trailing
    `>` of a session prompt is removed; a token holding `/` is reduced to the
    text after its last `/` unless it starts with `./`; the next token is a
    leading binary only when it matches `^[a-z][a-z0-9_.+-]*$` and is not a
    code keyword. Only the first command of a pipeline counts."""
    tokens = normalize_command(command_cell).split(" ")
    count, index = len(tokens), 0
    while index < count:
        token = tokens[index]
        if token == "sudo":
            index += 1
            continue
        if token == "env":
            index += 1
            while index < count:
                inner = tokens[index]
                if inner == "-u" and index + 1 < count:
                    index += 2
                    continue
                if _is_assignment(inner):
                    index += 1
                    continue
                break
            continue
        if _is_assignment(token):
            index += 1
            continue
        break
    if index >= count:
        return None
    token = tokens[index]
    if token.endswith(">"):
        token = token[:-1]
    if "/" in token:
        if token.startswith("./"):
            return None
        token = token.rsplit("/", 1)[-1]
    if not LEADING_BINARY_RE.match(token) or token in CODE_KEYWORDS:
        return None
    return token


def subject_verified(rows, tool):
    """The expected card-level `verified` (ADR 0015 decisions 5 and 6).

    `rows` is an iterable of `(command_cell, tag)` pairs for the command rows
    of a card (`n/a` rows excluded); `tool` is the declared subject tool or
    None. Returns one of TAGS, or `none` when the card has no command rows."""
    rows = [(command, tag) for command, tag in rows if tag in TAGS]
    if tool is None:
        return min((tag for _, tag in rows), key=TAGS.index) if rows else "none"
    led = [tag for command, tag in rows if leading_binary(command) == tool]
    if not led:
        # Decision 5 takes precedence: the subject must run in a row.
        return "unverified"
    subject = [tag for command, tag in rows
               if leading_binary(command) in (None, tool)]
    return min(subject, key=TAGS.index)


class LabResultError(ValueError):
    """A result file is missing, unreadable or breaks the schema."""


def _lab_need(cell, release):
    """The needed-family key that a result on `release` satisfies for a row
    with family cell `cell`, or None when the release does not fit the cell.
    Keys: rhel, sles, debian for `all` and family cells (ubuntu releases do not
    count as debian), the release itself for a release cell, `ubuntu` for the
    ubuntu cell."""
    cell = cell.strip().lower()
    family = RELEASES.get(release)
    if family is None:
        return None
    ubuntu = release.startswith("ubuntu")
    if cell == "all":
        return None if ubuntu else family
    if cell in FAMILIES:
        return cell if family == cell and not ubuntu else None
    if cell == "ubuntu":
        return "ubuntu" if ubuntu else None
    if cell in RELEASES:
        return cell if release == cell else None
    return None


def _lab_needed(cell):
    cell = cell.strip().lower()
    if cell == "all":
        return list(FAMILIES)
    if cell in FAMILIES or cell in RELEASES or cell == "ubuntu":
        return [cell]
    return []


def _check_lab_result(data, run_id):
    """Errors of the fields the validator relies on (dev/lab.md 6)."""
    if not isinstance(data, dict):
        return ["not a JSON object"]
    errors = []

    def need(cond, msg):
        if not cond:
            errors.append(msg)

    schema = data.get("schema")
    need(schema == 1 and not isinstance(schema, bool), "schema must be 1")
    need(data.get("run_id") == run_id,
         f"run_id {data.get('run_id')!r} does not equal the file name {run_id!r}")
    need(data.get("mode") in ("lab", "hand"), "mode must be lab or hand")
    goal = data.get("goal")
    need(goal in ("command", "claim"), "goal must be command or claim")
    card = data.get("card")
    need(isinstance(card, str) and bool(ID_RE.match(card)), "card must be a card id")
    if goal == "claim":
        claim = data.get("claim")
        need(isinstance(claim, dict) and isinstance(claim.get("statement"), str)
             and isinstance(claim.get("sha256"), str)
             and bool(_HEX64_RE.match(claim.get("sha256"))),
             "a claim result needs claim.statement and claim.sha256")
    else:
        row = data.get("row")
        need(isinstance(row, dict) and isinstance(row.get("fingerprint"), str)
             and bool(_HEX64_RE.match(row.get("fingerprint"))),
             "row.fingerprint must be 64 hex characters")
    target = data.get("target")
    if not isinstance(target, dict):
        errors.append("target must be an object")
    else:
        release = target.get("release")
        need(release in RELEASES, f"target.release {release!r} is not a supported release")
        need(target.get("family") in FAMILIES
             and RELEASES.get(release, target.get("family")) == target.get("family"),
             f"target.family {target.get('family')!r} does not match the release")
    need(data.get("outcome") in ("pass", "fail"), "outcome must be pass or fail")
    eligible = data.get("tag_eligible")
    need(isinstance(eligible, bool), "tag_eligible must be true or false")
    need(not (eligible is True and data.get("outcome") != "pass"),
         "tag_eligible is true but outcome is not pass")
    need(data.get("previous_tag") in TAGS, "previous_tag must be a command tag")
    return errors + _check_lab_eligible(data)


# Check forms that prove output (dev/lab.md 5); `absent` and `exit_code` are
# negative, `note` is the single check of a hand result.
LAB_POSITIVE_FORMS = ("regex", "field")
LAB_NOTE_MIN_CHARS = 20


def _check_lab_eligible(data):
    """Errors of a result that claims `tag_eligible: true` without the guard
    and checks behind it (dev/lab.md 5 and 6). Other results: none."""
    if not isinstance(data, dict) or data.get("tag_eligible") is not True:
        return []
    errors = []

    def need(cond, msg):
        if not cond:
            errors.append(msg)

    checks = data.get("checks")
    good_list = isinstance(checks, list) and bool(checks) \
        and all(isinstance(c, dict) for c in checks)
    mode = data.get("mode")
    if mode == "lab":
        guard = data.get("guard")
        need(isinstance(guard, dict) and guard.get("positive_check") is True
             and guard.get("passed") is True,
             "tag_eligible is true but guard is not {positive_check: true, passed: true}")
        need(good_list, "tag_eligible is true but checks is not a non-empty list of objects")
        if good_list:
            need(any(c.get("form") in LAB_POSITIVE_FORMS and c.get("passed") is True
                     for c in checks),
                 "tag_eligible is true but checks hold no passing regex or field check")
            need(all(c.get("passed") is True for c in checks),
                 "tag_eligible is true but a check in checks did not pass")
        need(data.get("fixture") != "injected", "tag_eligible is true but fixture is injected")
        need(data.get("goal") == "command", "tag_eligible is true but goal is not command")
        guest = data.get("guest")
        guest = guest if isinstance(guest, dict) else {}
        for key in ("os_release_id", "version_id"):     # the declared release must be proven
            need(guest.get(key) is not None, f"tag_eligible is true but guest.{key} is null")
        # outcome pass is the general rule in _check_lab_result
    elif mode == "hand":
        spec = checks[0].get("spec") if good_list and len(checks) == 1 else None
        need(good_list and len(checks) == 1 and checks[0].get("form") == "note"
             and isinstance(spec, str) and len(spec.strip()) >= LAB_NOTE_MIN_CHARS,
             "tag_eligible is true but checks is not exactly one note check with a "
             f"spec of at least {LAB_NOTE_MIN_CHARS} characters")
        need("scenario" in data and data["scenario"] is None,
             "a hand result needs scenario null")
    return errors


def load_lab_result(run_id, results_dir=None):
    """Read dev/lab/results/<run_id>.json and return the parsed result.

    Raises LabResultError naming the file for a bad id, a missing or
    unreadable file, bad JSON or a schema field the validator needs."""
    if not isinstance(run_id, str) or not RUN_ID_RE.match(run_id):
        raise LabResultError(f"malformed run id {run_id!r}")
    path = Path(results_dir or LAB_RESULTS) / f"{run_id}.json"
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise LabResultError(f"{path}: result file missing") from None
    except (OSError, UnicodeDecodeError) as exc:
        raise LabResultError(f"{path}: unreadable: {exc}") from None
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise LabResultError(f"{path}: bad JSON: {exc}") from None
    errors = _check_lab_result(data, run_id)
    if errors:
        raise LabResultError(f"{path}: " + "; ".join(errors))
    return data


def lab_coverage(card_releases, family_cell, command_cell, results, card_id=None):
    """Coverage of one Commands row by lab results (dev/lab.md 7a).

    `card_releases` is the card's `releases` list; `results` are parsed
    results. Returns a dict: `covered` (bool), `needed` (family keys),
    `newest` ({key: newest counting result}), `missing` (keys not covered)."""
    fingerprint = row_fingerprint(family_cell, command_cell)
    any_release = list(card_releases or []) == ["all"]
    needed = _lab_needed(family_cell)
    counting = {key: [] for key in needed}
    for result in results:
        target = result.get("target") or {}
        release = target.get("release")
        if card_id is not None and result.get("card") != card_id:
            continue
        if ((result.get("row") or {}).get("fingerprint") != fingerprint
                or result.get("goal") != "command"
                or result.get("outcome") != "pass"
                or result.get("tag_eligible") is not True
                or _check_lab_eligible(result)):
            continue
        if not any_release and release not in (card_releases or []):
            continue
        key = _lab_need(family_cell, release or "")
        if key in counting:
            counting[key].append(result)
    newest, missing = {}, []
    for key in needed:
        found = counting[key]
        if found:
            newest[key] = max(found, key=lambda r: (str(r.get("started", "")),
                                                     str(r.get("run_id", ""))))
        releases = {(r.get("target") or {}).get("release") for r in found}
        if len(releases) < LAB_RELEASES_PER_FAMILY:
            missing.append(key)
    return {"covered": bool(needed) and not missing, "needed": needed,
            "newest": newest, "missing": missing}
