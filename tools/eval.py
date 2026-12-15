#!/usr/bin/env python3
"""Retrieval eval: recall@k of a standard-library BM25 baseline over the records.

Question format (`dev/card-spec.md`, "Eval set (T013)"): one JSON object per line
in `deck/eval/questions.jsonl` with `q`, `expect` (card ids that must be
retrieved), `k` (default 3), `topic`, and an optional `class` (`prose` by
default, or `log` for a raw log excerpt). The metric is recall@k over `expect`,
reported per topic and per class.

Every run also prints one informational `--- recall@1 / recall@3` section
after the class block. It is computed from the same ranking that scores the
question, so it costs no extra retrieval, and it always names k=1 and k=3,
even where a question sets another `k`. It never gates: the target and
`--fail-under` stay at each question's `k`.

Log excerpts are normalised before tokenising: timestamps, monotonic stamps,
syslog and ISO dates, host prefixes, `kernel:` and long numbers or addresses are
removed, so a pasted line and the card text meet on words. `--no-normalize`
turns that off.

`--fixtures` scores the folders under `deck/eval/logs/` too: it ranks a folder's
`log.txt` with the same normaliser and the same index the questions use, and
reports recall@3 over the `cards` of its `expect.json`, one line per fixture
with the ids that were not retrieved. Fixtures whose `expect.json` sets `noise`
true go in a second sub-block, because their correct answer is "nothing
actionable". Both sub-blocks are report only: `--fail-under` and `--baseline`
keep judging the questions alone. `--logs-dir PATH` points that score at another
folder; a missing folder, a folder with no fixture in it, a fixture without
`log.txt` or `expect.json`, a fixture whose `expect.json` does not parse, and a
`cards` value that is not a list of card ids each exit 2.

Usage:
  tools/eval.py                 run the eval set against deck/index.jsonl
  tools/eval.py -k 5            override every question's k
  tools/eval.py --show-misses   also list the expected ids that were not retrieved
  tools/eval.py --fail-under 0.8  exit 1 when overall recall is below the value (CI)
  tools/eval.py --show-misses --only-class log  focus on the pasted-log questions
  tools/eval.py --baseline base.txt  compare the per-topic recall with a saved run
  tools/eval.py --baseline base.txt --tolerance 0.05  allow a small drop per topic
  tools/eval.py --fixtures      also score every log fixture's log.txt against its cards
  tools/eval.py --fixtures --logs-dir path  score fixtures from another folder

`--baseline` accepts only the saved standard output of a plain run. `-k`,
`--only-class` and `--no-normalize` change the figures, and the file does not
record them, so the combination is refused. Every topic in the baseline must
keep its recall (default tolerance 0.00); a topic that dropped or has no
question any more exits 1. Per-question changes are printed but never gate.
"""

import argparse
import ast
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _lib as lib  # noqa: E402

CHUNKS = lib.ROOT / "deck" / "index.jsonl"
QUESTIONS = lib.ROOT / "deck" / "eval" / "questions.jsonl"
LOGS_DIR = lib.ROOT / "deck" / "eval" / "logs"
FIXTURE_K = 3
TOKEN_RE = re.compile(r"[a-z0-9]+(?:[._+-][a-z0-9]+)*")

# Log decorations that carry no meaning for retrieval.
DECORATIONS = [
    re.compile(r"\[\s*\d+\.\d+\]"),                       # [ 1234.567890]
    re.compile(r"^[A-Z][a-z]{2}\s+\d+\s+\d+:\d+:\d+\s+\S+\s+"),  # Jan  1 00:00:01 host
    re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[+-]\d{2}:?\d{2})?"),
    re.compile(r"\b(?:kernel|dmesg):\s*", re.I),
    re.compile(r"0x[0-9a-f]+|\b[0-9a-f]{8,}\b"),              # addresses
    re.compile(r"\b\d+\b"),                                  # counts, pids, sizes
]
NORMALIZE = True

# --- baseline file (the saved standard output of a plain run) ---
BASELINE_HEADING = "--- recall@k by topic"
BASELINE_TOPIC_RE = re.compile(r"^(\S+)\s+(\d+(?:\.\d+)?)\s+\((\d+) questions?\)$")
BASELINE_QUESTION_RE = re.compile(r"^\[([^\]]+)\] recall@(\d+)=(\d+(?:\.\d+)?) q=(.*)$")
BASELINE_MISS_RE = re.compile(r"  miss=(\[.*\])$")
TOLERANCE_RE = re.compile(r"^(?:0(?:\.\d{1,2})?|1(?:\.0{1,2})?)$")


def normalize(text):
    """Strip the parts of a log line that never match a card, then lowercase."""
    if not NORMALIZE:
        return text.lower()
    for pattern in DECORATIONS:
        text = pattern.sub(" ", text)
    return re.sub(r"\s+", " ", text).lower()
K1, B = 1.5, 0.75


def display(path):
    try:
        return Path(path).relative_to(lib.ROOT).as_posix()
    except ValueError:
        return str(path)


def tokenize(text):
    return TOKEN_RE.findall(normalize(text))


def hundredths(text):
    """A recall printed with two decimals as whole hundredths, so 0.85 is 85."""
    return int(round(float(text) * 100))


def show_hundredths(value):
    return f"{value / 100:.2f}"


def read_baseline(path):
    """Return (topic list of (name, hundredths, count), per-question dict).

    Only the `--- recall@k by topic` block holds the gated figures; the
    per-question lines are read for the printed changes.
    """
    if not path.exists():
        print(f"eval: baseline {display(path)} is missing", file=sys.stderr)
        raise SystemExit(2)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"eval: baseline {display(path)}: {exc}", file=sys.stderr)
        raise SystemExit(2)

    topics, in_block, seen = [], False, False
    for number, line in enumerate(text.splitlines(), 1):
        if not in_block:
            if line.startswith(BASELINE_HEADING):
                in_block, seen = True, True
            continue
        if not line.strip():
            break
        match = BASELINE_TOPIC_RE.match(line)
        if not match:
            print(f"eval: baseline {display(path)} line {number}: "
                  f"cannot parse the topic line {line!r}", file=sys.stderr)
            raise SystemExit(2)
        topics.append((match.group(1), hundredths(match.group(2)), int(match.group(3))))
    if not seen:
        print(f"eval: baseline {display(path)} has no {BASELINE_HEADING!r} block",
              file=sys.stderr)
        raise SystemExit(2)
    if not topics:
        # An empty block would gate nothing and pass every run.
        print(f"eval: baseline {display(path)}: the {BASELINE_HEADING!r} block "
              "holds no topic line", file=sys.stderr)
        raise SystemExit(2)

    questions = {}
    for line in text.splitlines():
        match = BASELINE_QUESTION_RE.match(line)
        if not match:
            continue
        topic, _, recall, tail = match.groups()
        miss, q_repr = None, tail
        suffix = BASELINE_MISS_RE.search(tail)
        if suffix:
            q_repr = tail[:suffix.start()]
            try:
                miss = ast.literal_eval(suffix.group(1))
            except (ValueError, SyntaxError):
                miss = None
        questions[(topic, q_repr)] = {"recall": hundredths(recall), "miss": miss}
    return topics, questions


def compare_baseline(path, by_topic, rows, tolerance):
    """Print the baseline block; return True when a gate fails."""
    topics, questions = read_baseline(path)
    limit = int(round(tolerance * 100))
    current = {topic: hundredths(f"{sum(scores) / len(scores):.2f}")
               for topic, scores in by_topic.items()}
    known = {topic for topic, _, _ in topics}
    failed = False

    print("")
    print(f"--- baseline compare (tolerance {tolerance:.2f}) ---")
    for topic, base, _ in topics:
        base_text = show_hundredths(base)
        if topic not in current:
            print(f"{topic:<18} {base_text:<4} -> {'n/a':<4}  GONE (no questions now)")
            failed = True
            continue
        now_text = show_hundredths(current[topic])
        if current[topic] < base - limit:
            print(f"{topic:<18} {base_text:<4} -> {now_text:<4}  "
                  f"DROP {show_hundredths(base - current[topic])}")
            failed = True
        elif current[topic] < base:
            print(f"{topic:<18} {base_text:<4} -> {now_text:<4}  "
                  f"ok (drop {show_hundredths(base - current[topic])}, within tolerance)")
        elif current[topic] > base:
            print(f"{topic:<18} {base_text:<4} -> {now_text:<4}  "
                  f"up {show_hundredths(current[topic] - base)} (report only)")
        else:
            print(f"{topic:<18} {base_text:<4} -> {now_text:<4}  same")
    for topic in lib.TOPICS:
        if topic in current and topic not in known:
            print(f"{topic:<18} {'n/a':<4} -> {show_hundredths(current[topic]):<4}  "
                  f"new topic, no baseline (report only)")

    print("--- per-question changes (printed only, not a gate) ---")
    changes, matched = [], set()
    for row in rows:
        key = (row["topic"], row["q"])
        reference = questions.get(key)
        now_text = show_hundredths(row["recall"])
        if reference is None:
            changes.append(f"[{row['topic']}] q={row['q']} n/a -> {now_text}"
                           "  (only now)")
            continue
        matched.add(key)
        base_text = show_hundredths(reference["recall"])
        if reference["recall"] != row["recall"]:
            changes.append(f"[{row['topic']}] q={row['q']} {base_text} -> {now_text}")
        elif (reference["miss"] is not None and row["miss"] is not None
              and sorted(reference["miss"]) != sorted(row["miss"])):
            changes.append(f"[{row['topic']}] q={row['q']} same recall {now_text}, "
                           f"miss {reference['miss']!r} -> {row['miss']!r}")
    for (topic, q_repr), reference in questions.items():
        if (topic, q_repr) in matched:
            continue
        changes.append(f"[{topic}] q={q_repr} {show_hundredths(reference['recall'])}"
                       " -> n/a  (only in baseline)")

    for line in changes[:50]:
        print(line)
    if len(changes) > 50:
        print(f"... {len(changes) - 50} more")
    return failed


class BM25:
    """Okapi BM25 with the classic parameters; ranking is deterministic."""

    def __init__(self, docs):
        """`docs` is a list of `(card id, text)` pairs."""
        self.docs = docs
        self.freqs, self.lengths, doc_freq = [], [], Counter()
        for _, text in docs:
            tokens = tokenize(text)
            freqs = Counter(tokens)
            self.freqs.append(freqs)
            self.lengths.append(len(tokens))
            doc_freq.update(freqs.keys())
        self.total = len(docs)
        self.avg_length = (sum(self.lengths) / self.total) if self.total else 0.0
        self.idf = {
            term: math.log(1 + (self.total - count + 0.5) / (count + 0.5))
            for term, count in doc_freq.items()
        }

    def score(self, query, index):
        freqs, length = self.freqs[index], self.lengths[index]
        if not length or not self.avg_length:
            return 0.0
        normal = K1 * (1 - B + B * length / self.avg_length)
        total = 0.0
        for term in Counter(tokenize(query)):
            freq = freqs.get(term, 0)
            if freq:
                total += self.idf.get(term, 0.0) * freq * (K1 + 1) / (freq + normal)
        return total

    def rank(self, query):
        scored = [(self.score(query, i), i) for i in range(self.total)]
        scored.sort(key=lambda pair: (-pair[0], self.docs[pair[1]][0]))
        return [self.docs[i][0] for _, i in scored]


def read_jsonl(path, what):
    if not path.exists():
        print(f"eval: {display(path)} is missing (run tools/export.py first)", file=sys.stderr)
        raise SystemExit(2)
    records = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            print(f"eval: {display(path)} line {number}: {exc}", file=sys.stderr)
            raise SystemExit(2)
    return records


def load_chunks(path):
    records = read_jsonl(path, "records")
    docs = []
    for record in records:
        if not isinstance(record, dict) or not record.get("id") or not record.get("text"):
            print(f"eval: {display(path)}: every record needs `id` and `text`", file=sys.stderr)
            raise SystemExit(2)
        docs.append((record["id"], record["text"]))
    if not docs:
        print(f"eval: {display(path)} has no records", file=sys.stderr)
        raise SystemExit(2)
    return docs


def load_questions(path, known_ids, default_k):
    questions, problems = [], []
    for index, record in enumerate(read_jsonl(path, "questions"), 1):
        where = f"question {index}"
        if not isinstance(record, dict):
            problems.append(f"{where}: not a JSON object")
            continue
        text = record.get("q")
        expect = record.get("expect")
        k = record.get("k", default_k)
        topic = record.get("topic")
        klass = record.get("class", "prose")
        if not isinstance(text, str) or not text.strip():
            problems.append(f"{where}: `q` must be a non-empty string")
        if not isinstance(expect, list) or not expect:
            problems.append(f"{where}: `expect` must be a non-empty list of card ids")
            expect = []
        unknown = [card for card in expect if card not in known_ids]
        if unknown:
            problems.append(f"{where}: `expect` names unknown card ids {unknown}")
        if not isinstance(k, int) or isinstance(k, bool) or k < 1:
            problems.append(f"{where}: `k` must be a positive integer")
            k = default_k
        if topic not in lib.TOPICS:
            problems.append(f"{where}: `topic` must be one of {lib.TOPICS}")
        if klass not in ("prose", "log"):
            problems.append(f"{where}: `class` must be prose or log")
        questions.append({"q": text, "expect": expect, "k": k, "topic": topic,
                          "class": klass})
    if problems:
        for problem in problems:
            print(f"eval: {display(path)}: {problem}", file=sys.stderr)
        raise SystemExit(2)
    return questions


def load_fixtures(root):
    """Return (folder name, log text, cards, noise) for every fixture under `root`.

    A fixture folder is one synthetic incident: `log.txt` is the pasted excerpt,
    `expect.json` holds `cards` (the ids a correct answer must use) and `noise`.
    Every problem is a one-line message and exit 2, never a traceback.
    """
    if not root.is_dir():
        print(f"eval: --logs-dir {display(root)} does not exist or is not a directory",
              file=sys.stderr)
        raise SystemExit(2)
    folders = sorted(path for path in root.iterdir() if path.is_dir())
    if not folders:
        print(f"eval: --logs-dir {display(root)} holds no fixture folder", file=sys.stderr)
        raise SystemExit(2)

    fixtures = []
    for folder in folders:
        where = display(folder)
        log_path, expect_path = folder / "log.txt", folder / "expect.json"
        for path in (log_path, expect_path):
            if not path.is_file():
                print(f"eval: fixture {where} has no {path.name}", file=sys.stderr)
                raise SystemExit(2)
        try:
            text = log_path.read_text(encoding="utf-8")
            expect = json.loads(expect_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as exc:
            print(f"eval: fixture {where}: {exc}", file=sys.stderr)
            raise SystemExit(2)
        except json.JSONDecodeError as exc:
            print(f"eval: fixture {where}/expect.json: {exc}", file=sys.stderr)
            raise SystemExit(2)
        if not isinstance(expect, dict):
            print(f"eval: fixture {where}/expect.json: not a JSON object", file=sys.stderr)
            raise SystemExit(2)
        cards = expect.get("cards")
        if (not isinstance(cards, list) or not cards
                or not all(isinstance(card, str) and card for card in cards)):
            print(f"eval: fixture {where}/expect.json: `cards` must be a non-empty list "
                  "of card ids", file=sys.stderr)
            raise SystemExit(2)
        fixtures.append((folder.name, text, cards, expect.get("noise") is True))
    return fixtures


def report_fixtures(fixtures, retriever):
    """Print the fixture block; the ranking is the one that scores the questions."""

    def lines(group):
        out = []
        for name, text, cards, _ in group:
            top = retriever.rank(text)[:FIXTURE_K]
            miss = [card for card in cards if card not in top]
            recall = (len(cards) - len(miss)) / len(cards)
            line = f"{name:<32} recall@{FIXTURE_K}={recall:.2f}"
            if miss:
                line += f"  miss={miss}"
            out.append(line)
        return out

    def count(number):
        return f"{number} fixture{'' if number == 1 else 's'}"

    incidents = [fixture for fixture in fixtures if not fixture[3]]
    noise = [fixture for fixture in fixtures if fixture[3]]
    print("")
    print(f"--- log fixtures: recall@{FIXTURE_K} per fixture "
          f"({count(len(incidents))}) ---")
    for line in lines(incidents):
        print(line)
    print("")
    print(f"--- log fixtures: noise fixtures ({count(len(noise))}; "
          "the correct answer is nothing actionable) ---")
    for line in lines(noise):
        print(line)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--chunks", type=Path, default=CHUNKS)
    parser.add_argument("--questions", type=Path, default=QUESTIONS)
    parser.add_argument("-k", type=int, help="override the `k` of every question")
    parser.add_argument("--show-misses", action="store_true",
                        help="print the expected ids that were not retrieved")
    parser.add_argument("--fail-under", type=float,
                        help="exit 1 when overall recall is below this value")
    parser.add_argument("--no-normalize", action="store_true",
                        help="score the raw text, without stripping log decorations")
    parser.add_argument("--only-class", choices=["prose", "log"],
                        help="score one class of question only")
    parser.add_argument("--baseline", type=Path,
                        help="saved output of a plain run; gate the per-topic recall")
    parser.add_argument("--tolerance", default="0.00",
                        help="allowed drop per topic with --baseline (default 0.00)")
    parser.add_argument("--fixtures", action="store_true",
                        help="also score every log fixture's log.txt against its cards")
    parser.add_argument("--logs-dir", type=Path, default=LOGS_DIR,
                        help="fixture folder to score with --fixtures "
                             "(default deck/eval/logs)")
    args = parser.parse_args(argv)
    if not TOLERANCE_RE.match(args.tolerance):
        print("eval: --tolerance must be a number from 0 to 1 with at most two decimals",
              file=sys.stderr)
        return 2
    tolerance = float(args.tolerance)
    if args.baseline is not None:
        refused = []
        if args.k is not None:
            refused.append("-k")
        if args.only_class:
            refused.append("--only-class")
        if args.no_normalize:
            refused.append("--no-normalize")
        if refused:
            print(f"eval: --baseline cannot be combined with {', '.join(refused)} "
                  "(the saved file does not record them)", file=sys.stderr)
            return 2
    global NORMALIZE
    NORMALIZE = not args.no_normalize

    docs = load_chunks(args.chunks)
    questions = load_questions(args.questions, {doc[0] for doc in docs}, 3)
    if args.only_class:
        questions = [q for q in questions if q["class"] == args.only_class]
    retriever = BM25(docs)
    fixtures = load_fixtures(args.logs_dir) if args.fixtures else None

    by_topic, by_class = {}, {}
    info_by_topic = {}
    info_found = {1: 0, 3: 0}
    rows = []
    found_total = expected_total = 0
    for question in questions:
        k = args.k or question["k"]
        ranking = retriever.rank(question["q"])
        top = ranking[:k]
        hits = [card for card in question["expect"] if card in top]
        recall = len(hits) / len(question["expect"]) if question["expect"] else 0.0
        found_total += len(hits)
        expected_total += len(question["expect"])
        info_at = []
        for cut in (1, 3):
            hits_at = [card for card in question["expect"] if card in ranking[:cut]]
            info_found[cut] += len(hits_at)
            info_at.append(len(hits_at) / len(question["expect"])
                           if question["expect"] else 0.0)
        info_by_topic.setdefault(question["topic"], []).append(tuple(info_at))
        by_topic.setdefault(question["topic"], []).append(recall)
        by_class.setdefault(question["class"], []).append(recall)
        rows.append({"topic": question["topic"], "q": repr(question["q"]),
                     "recall": hundredths(f"{recall:.2f}"),
                     "miss": ([c for c in question["expect"] if c not in hits]
                              if args.show_misses else None)})
        misses = "" if not args.show_misses else f"  miss={[c for c in question['expect'] if c not in hits]}"
        print(f"[{question['topic']}] recall@{k}={recall:.2f} q={question['q']!r}{misses}")
        if args.show_misses:
            print(f"    got={top}")

    print("")
    print(f"--- recall@k by topic ({len(questions)} questions, {len(docs)} records) ---")
    for topic in lib.TOPICS:
        if topic in by_topic:
            scores = by_topic[topic]
            print(f"{topic:<18} {sum(scores) / len(scores):.2f}  ({len(scores)} questions)")
    print("")
    print("--- recall@k by class ---")
    for klass in ("prose", "log"):
        if klass in by_class:
            scores = by_class[klass]
            print(f"{klass:<18} {sum(scores) / len(scores):.2f}  ({len(scores)} questions)")
    overall = found_total / expected_total if expected_total else 0.0
    print(f"{'overall':<18} {overall:.2f}  (recall over all expected ids)")

    print("")
    print("--- recall@1 / recall@3 (informational; the target and the gate stay at "
          "the question's k) ---")
    for topic in lib.TOPICS:
        if topic in info_by_topic:
            pairs = info_by_topic[topic]
            one = sum(pair[0] for pair in pairs) / len(pairs)
            three = sum(pair[1] for pair in pairs) / len(pairs)
            print(f"{topic:<18} recall@1={one:.2f}  recall@3={three:.2f}  "
                  f"({len(pairs)} questions)")
    one = info_found[1] / expected_total if expected_total else 0.0
    three = info_found[3] / expected_total if expected_total else 0.0
    print(f"{'overall':<18} recall@1={one:.2f}  recall@3={three:.2f}  "
          f"(recall over all expected ids)")

    if fixtures is not None:
        report_fixtures(fixtures, retriever)

    failed = False
    if args.fail_under is not None and overall < args.fail_under:
        print(f"eval: overall recall {overall:.2f} is below {args.fail_under:.2f}", file=sys.stderr)
        failed = True
    if args.baseline is not None and compare_baseline(args.baseline, by_topic, rows, tolerance):
        failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
