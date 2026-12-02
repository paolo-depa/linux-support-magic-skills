#!/usr/bin/env python3
"""Acceptance tests for tools/claimcheck against stub `man` and `col` programs.

The stubs are written into a temporary directory and put first on PATH, so the
tests never read the host's manual pages.
"""

import contextlib
import importlib.machinery
import importlib.util
import io
import os
import re
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("claimcheck", str(HERE / "claimcheck"))
spec = importlib.util.spec_from_loader(loader.name, loader)
claimcheck = importlib.util.module_from_spec(spec)
loader.exec_module(claimcheck)

HEADER = ("| Claim | Source | Provable locally? | Quote | Command and result | Tag |\n"
          "| - | - | - | - | - | - |\n")

DEMO_PAGE = (
    "NAME\n"
    "       demo - demonstration page\n"
    "\n"
    "OPTIONS\n"
    "       -q hides the banner\n"
    "       -q is not the default\n"
    "       The word ba\banner is bold.\n"
    "       A soft\u00adhyphen links.\n"
    "       Curly \u2018quoted\u2019 here.\n"
    "       Wrap this\n"
    "       line here.\n"
    "       Many    spaces here.\n"
    "       Case Sensitive marker.\n"
    "       A pre\u2011fix and \u2212z option.\n"
    "       alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi\n"
)

SIXTEEN = ("alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi "
           "omicron pi")
FIFTEEN = ("alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi "
           "omicron")

MAN_STUB = """#!/usr/bin/env python3
import os
import sys
import time

record = os.environ.get("CLAIMCHECK_RECORD")
if record:
    with open(record, "a", encoding="utf-8") as handle:
        handle.write("man " + " ".join(sys.argv[1:]) + "\\n")

mode = os.environ.get("CLAIMCHECK_MAN_MODE", "normal")
if mode == "fail":
    sys.exit(1)
if mode == "empty":
    sys.exit(0)
if mode == "sleep":
    time.sleep(5)

if sys.argv[-1] != "demo":
    sys.exit(1)
sys.stdout.write({page})
"""

COL_STUB = """#!/usr/bin/env python3
import os
import sys

record = os.environ.get("CLAIMCHECK_RECORD")
if record:
    with open(record, "a", encoding="utf-8") as handle:
        handle.write("col " + " ".join(sys.argv[1:]) + "\\n")

data = sys.stdin.buffer.read().decode("utf-8", "replace")
out = []
for char in data:
    if char == "\\x08":
        if out:
            out.pop()
        continue
    out.append(char)
sys.stdout.write("".join(out))
"""


class ClaimcheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.work = self.base / "work"
        self.work.mkdir()
        self.record = self.base / "record.txt"
        (self.work / "sub").mkdir()
        self.write_stub("man", MAN_STUB.format(page=repr(DEMO_PAGE)))
        self.write_stub("col", COL_STUB)

        self.old_path = os.environ.get("PATH", "")
        os.environ["PATH"] = str(self.bin) + os.pathsep + self.old_path
        os.environ["CLAIMCHECK_RECORD"] = str(self.record)
        os.environ["CLAIMCHECK_MAN_MODE"] = "normal"

    def tearDown(self):
        os.environ["PATH"] = self.old_path
        os.environ.pop("CLAIMCHECK_RECORD", None)
        os.environ.pop("CLAIMCHECK_MAN_MODE", None)
        self.tmp.cleanup()

    def write_stub(self, name, text):
        path = self.bin / name
        path.write_text(text, encoding="utf-8")
        path.chmod(0o755)

    def log(self, name, body):
        path = self.work / name
        path.write_text(body, encoding="utf-8")
        return str(path)

    def call(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = claimcheck.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    @staticmethod
    def row_fields(output):
        rows = []
        for line in output.splitlines():
            if re.search(r":\d+  \S", line) and not line.startswith(("==", "---", "NOTE")):
                rows.append(line.split())
        return rows

    def test_1_example_rows(self):
        body = "# Demo log\n\n## Demo-card\n\n" + HEADER + (
            '| C1. Option -q hides the banner | man demo(1) | yes '
            '| `man: demo(1) :: "-q hides the banner"` | man demo | unverified |\n'
            '| C2. Option -q is the default | man demo(1) | yes '
            '| `man: demo(1) :: "-q is the default"` | man demo | unverified |\n'
            '| C3. Tool prints a header | man nopage(1) | yes '
            '| `man: nopage(1) :: "prints a header"` | man nopage | unverified |\n'
            '| C4. Field flags is at offset 8 | none | no | none '
            '| tools/kgrep: v5.14 present | unverified |\n'
        )
        code, out, err = self.call(self.log("T1.md", body))
        self.assertEqual((code, err), (1, ""))
        self.assertEqual([row[2] for row in self.row_fields(out)],
                         ["ok", "missing", "no-page", "no-quote"])
        self.assertIn("== Claims for Demo-card (line 5)", out)
        self.assertIn("--- claimcheck: 4 rows: ok 1, missing 1, no-page 1, "
                      "no-quote 1; long 0", out)
        self.assertIn("NOTE: ok means only that the quoted string occurs in the local "
                      "page or file of THIS host.", out)
        self.assertIn("It does not prove that the claim is right", out)
        self.assertNotIn("demonstration page", out)

    def test_2_whitespace_overstrike_and_case(self):
        body = "# Log\n\n" + HEADER + (
            '| N1. wrapping | man demo(1) | yes '
            '| `man: demo(1) :: "Wrap this line here."` | - | unverified |\n'
            '| N2. spaces | man demo(1) | yes '
            '| `man: demo(1) :: "Many spaces here"` | - | unverified |\n'
            '| N3. soft hyphen | man demo(1) | yes '
            '| `man: demo(1) :: "A softhyphen links."` | - | unverified |\n'
            '| N4. curly quotes | man demo(1) | yes '
            '| `man: demo(1) :: "Curly \'quoted\' here."` | - | unverified |\n'
            '| N5. other case | man demo(1) | yes '
            '| `man: demo(1) :: "case sensitive marker"` | - | unverified |\n'
        )
        code, out, _ = self.call(self.log("T2.md", body))
        self.assertEqual(code, 1)
        self.assertEqual([row[2] for row in self.row_fields(out)],
                         ["ok", "ok", "ok", "ok", "missing"])

    def test_3_file_tokens(self):
        (self.work / "quoted.txt").write_text("the quick brown fox jumps\n",
                                              encoding="utf-8")
        absolute = self.work / "absolute.txt"
        absolute.write_text("absolute path text\n", encoding="utf-8")
        body = "# Log\n\n" + HEADER + (
            '| F1. relative file | local file | yes '
            '| `file: quoted.txt :: "quick brown"` | - | unverified |\n'
            '| F2. missing file | local file | yes '
            '| `file: no-such.txt :: "anything"` | - | unverified |\n'
            '| F3. directory | local dir | yes '
            '| `file: sub :: "anything"` | - | unverified |\n'
            f'| F4. absolute file | local file | yes '
            f'| `file: {absolute} :: "absolute path"` | - | unverified |\n'
        )
        code, out, _ = self.call(self.log("T3.md", body), "--root", str(self.work))
        self.assertEqual(code, 0)
        self.assertEqual([row[2] for row in self.row_fields(out)],
                         ["ok", "no-page", "no-page", "ok"])
        self.assertIn("file:quoted.txt", out)

    def test_4_long_quotes(self):
        body = "# Log\n\n" + HEADER + (
            f'| L1. sixteen | man demo(1) | yes '
            f'| `man: demo(1) :: "{SIXTEEN}"` | - | unverified |\n'
            f'| L2. fifteen | man demo(1) | yes '
            f'| `man: demo(1) :: "{FIFTEEN}"` | - | unverified |\n'
        )
        code, out, _ = self.call(self.log("T4.md", body))
        self.assertEqual(code, 0)
        self.assertIn("LONG(16)", out)
        self.assertNotIn("LONG(15)", out)
        self.assertEqual([row[2] for row in self.row_fields(out)], ["ok", "ok"])

    def test_5_rejected_tokens_never_call_man(self):
        bad = [
            '| X1. dash | man demo(1) | yes | `man: -x :: "text"` | - | unverified |\n',
            '| X1. space | man demo(1) | yes | `man: foo bar :: "text"` | - | unverified |\n',
            '| X1. prefix | man demo(1) | yes | `shell: ls :: "text"` | - | unverified |\n',
        ]
        for position, row in enumerate(bad):
            path = self.log(f"T5-{position}.md", "# Log\n\n" + HEADER + row)
            code, _, err = self.call(path)
            self.assertEqual(code, 2, row)
            self.assertRegex(err, r":\d+:",
                             f"the error must name FILE:LINE for {row}")
        self.assertFalse(self.record.exists(), "man must not be called for a rejected name")

    def test_6_man_failures_timeout_and_bad_filter(self):
        body = "# Log\n\n" + HEADER + (
            '| C1. quoted | man demo(1) | yes '
            '| `man: demo(1) :: "-q hides the banner"` | - | unverified |\n'
            '| C2. altered | man demo(1) | yes '
            '| `man: demo(1) :: "-z hides the banner"` | - | unverified |\n'
        )
        path = self.log("T6.md", body)

        os.environ["CLAIMCHECK_MAN_MODE"] = "fail"
        code, out, _ = self.call(path)
        self.assertEqual(code, 0)
        self.assertEqual([row[2] for row in self.row_fields(out)],
                         ["no-page", "no-page"])

        os.environ["CLAIMCHECK_MAN_MODE"] = "empty"
        code, out, _ = self.call(path)
        self.assertEqual(code, 0)
        self.assertEqual([row[2] for row in self.row_fields(out)],
                         ["no-page", "no-page"])

        os.environ["CLAIMCHECK_MAN_MODE"] = "sleep"
        code, out, _ = self.call(path, "--timeout", "1")
        self.assertEqual(code, 0)
        self.assertEqual([row[2] for row in self.row_fields(out)],
                         ["no-page", "no-page"])

        os.environ["CLAIMCHECK_MAN_MODE"] = "normal"
        code, out, _ = self.call(path, "--bad")
        self.assertEqual(code, 1)
        self.assertNotIn("C1", out)
        self.assertIn("C2", out)
        self.assertIn("missing", out)
        self.assertIn("2 rows: ok 1, missing 1", out)
        self.assertIn("NOTE: ok means only", out)

    def test_7_table_handling(self):
        ignored = self.log("T7a.md", "# Log\n\n| Claim | Source |\n| - | - |\n"
                                     "| a | b |\n")
        code, out, err = self.call(ignored)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("no claims table", err)

        two = self.log("T7b.md", "# Log\n\n### First group\n\n" + HEADER +
                       '| A1. one | man demo(1) | yes '
                       '| `man: demo(1) :: "-q hides the banner"` | - | unverified |\n'
                       "\n### Second group\n\n" + HEADER +
                       '| B1. two | man demo(1) | yes '
                       '| `man: demo(1) :: "-q is not the default"` | - | unverified |\n')
        code, out, _ = self.call(two)
        self.assertEqual(code, 0)
        self.assertIn("== Claims for First group", out)
        self.assertIn("== Claims for Second group", out)
        self.assertEqual(len(self.row_fields(out)), 2)

        short = self.log("T7c.md", "# Log\n\n" + HEADER +
                         "| S1. short | man demo(1) | yes |\n")
        code, _, err = self.call(short)
        self.assertEqual(code, 2)
        self.assertRegex(err, r":\d+: expected 6 columns, got 3")

        piped = self.log("T7d.md", "# Log\n\n" + HEADER +
                         '| P1. the `a|b` marker | man demo(1) | yes '
                         '| `man: demo(1) :: "-q hides the banner"` | - | unverified |\n')
        code, out, err = self.call(piped)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(self.row_fields(out)[0][2], "ok")

    def test_8_read_only_and_offline(self):
        path = self.log("T8.md", "# Log\n\n" + HEADER +
                        '| C1. quoted | man demo(1) | yes '
                        '| `man: demo(1) :: "-q hides the banner"` | - | unverified |\n')
        before = {item.relative_to(self.work).as_posix(): item.read_bytes()
                  for item in sorted(self.work.rglob("*")) if item.is_file()}
        code, _, _ = self.call(path)
        self.assertEqual(code, 0)
        after = {item.relative_to(self.work).as_posix(): item.read_bytes()
                 for item in sorted(self.work.rglob("*")) if item.is_file()}
        self.assertEqual(before, after, "claimcheck must create no file")

        self.assertTrue(self.record.exists())
        commands = [line.split()[0] for line in
                    self.record.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(set(commands), {"man", "col"},
                         "only man and col may be run")

    def test_9_col_missing_exits_2(self):
        body = "# Log\n\n" + HEADER + (
            '| C1. quoted | man demo(1) | yes '
            '| `man: demo(1) :: "-q hides the banner"` | - | unverified |\n'
        )
        path = self.log("T9.md", body)
        empty = self.base / "empty"
        empty.mkdir()
        os.environ["PATH"] = str(empty)
        code, out, err = self.call(path)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("col", err)

    # -- review additions (T202): rules the nine cases above leave open -----

    def rows_of(self, body, *argv):
        path = self.log("R.md", "# Log\n\n" + HEADER + body)
        code, out, err = self.call(path, *argv)
        return code, [row[2] for row in self.row_fields(out)], out, err

    @staticmethod
    def quote_row(number, token, claim="a claim"):
        return f"| X{number}. {claim} | s | yes | `{token}` | - | unverified |\n"

    def test_10_overstrike_is_removed_before_the_search(self):
        code, results, _, _ = self.rows_of(
            self.quote_row(1, 'man: demo(1) :: "The word banner is bold."'))
        self.assertEqual((code, results), (0, ["ok"]))

    def test_11_quote_is_a_fixed_substring_and_empty_quotes_are_no_quote(self):
        (self.work / "re.txt").write_text("a.*b and a(b and [x] axxb\n", encoding="utf-8")
        body = "".join(self.quote_row(n, token) for n, token in enumerate([
            'file: re.txt :: "a.*b"', 'file: re.txt :: "a(b"', 'file: re.txt :: "[x]"',
            'file: re.txt :: "a.*c"', 'file: re.txt :: "a+b"',
            'file: re.txt :: ""', 'file: re.txt :: "\u00ad"', 'file: re.txt :: "  "'], 1))
        code, results, _, _ = self.rows_of(body, "--root", str(self.work))
        self.assertEqual(results, ["ok", "ok", "ok", "missing", "missing",
                                   "no-quote", "no-quote", "no-quote"])
        self.assertEqual(code, 1)

    def test_12_page_names_with_shell_or_path_syntax_never_reach_man(self):
        for name in ("ls(1);rm", "ls;rm", "$(id)", "a/b", "../x(1)", "-k", "x()",
                     "a b(1)", "`id`", "ls(1)(2)", "ls\u00ad"):
            with self.subTest(name=name):
                path = self.log("N.md", "# Log\n\n" + HEADER +
                                self.quote_row(1, f'man: {name} :: "text"'))
                code, out, err = self.call(path)
                self.assertEqual((code, out), (2, ""))
                self.assertRegex(err, r"N\.md:\d+:")
        self.assertFalse(self.record.exists())

    def test_13_timeout_must_be_a_finite_positive_number(self):
        path = self.log("TO.md", "# Log\n\n" + HEADER +
                        self.quote_row(1, 'man: demo(1) :: "-q hides the banner"'))
        for value in ("nan", "inf", "0", "-1"):
            with self.subTest(value=value):
                code, out, err = self.call(path, "--timeout=" + value)
                self.assertEqual((code, out), (2, ""))
                self.assertIn("--timeout", err)
        self.assertFalse(self.record.exists())

    def test_14_tables_inside_code_fences_are_not_checked(self):
        row = self.quote_row(1, 'man: demo(1) :: "-q hides the banner"')
        for fence, close in (("```", "```"), ("~~~", "~~~"), ("````", "````")):
            with self.subTest(fence=fence):
                body = f"# Log\n\n{fence}\n" + HEADER + row + f"{close}\n"
                if fence == "````":
                    body = f"# Log\n\n````\n```\n" + HEADER + row + "````\n"
                code, out, err = self.call(self.log("F.md", body))
                self.assertEqual(code, 2, out)
                self.assertIn("no claims table", err)
        # A tilde line does not close a backtick fence either.
        body = "# Log\n\n```\n~~~\n" + HEADER + row + "```\n"
        self.assertEqual(self.call(self.log("F2.md", body))[0], 2)
        # A table after a closed fence is read.
        body = "# Log\n\n```\nx\n```\n\n" + HEADER + row
        self.assertEqual(self.call(self.log("F3.md", body))[0], 0)

    def test_15_output_has_only_the_claim_excerpt_and_no_control_characters(self):
        long_claim = "word " * 40
        body = (self.quote_row(1, 'man: demo(1) :: "-q hides the banner"', long_claim)
                + self.quote_row(2, 'man: demo(1) :: "-q hides the banner"',
                                 "red \x1b[31mtext\x07 here")
                + self.quote_row(3, 'file: /tmp/\x1b[2Jx :: "x"'))
        code, _, out, err = self.rows_of(body)
        self.assertEqual(err, "")
        lines = [line for line in out.splitlines() if re.search(r"R\.md:\d+  ", line)]
        self.assertEqual(lines[0].split("  ")[-1], long_claim.strip()[:60].strip())
        self.assertNotIn("\x1b", out)
        self.assertNotIn("\x07", out)
        self.assertNotIn("demonstration page", out)
        self.assertNotIn("banner", out)

    def test_16_file_edge_cases_never_crash(self):
        (self.work / "real.txt").write_text("find me here\n", encoding="utf-8")
        os.symlink(self.work / "real.txt", self.work / "link.txt")
        os.symlink(self.work / "gone.txt", self.work / "dangling.txt")
        with open(self.work / "huge.bin", "wb") as handle:
            handle.truncate(9 * 1024 * 1024)
        with open(self.work / "edge.bin", "wb") as handle:
            handle.write(b"find me " + b"\xff" * 4 + b" ok\n")
        body = "".join(self.quote_row(n, token) for n, token in enumerate([
            'file: link.txt :: "find me"', 'file: dangling.txt :: "x"',
            'file: huge.bin :: "x"', 'file: a\x00b :: "x"', "file: " + "n" * 5000 + ' :: "x"',
            'file: edge.bin :: "find me"', 'file: /dev/null :: "x"'], 1))
        code, results, _, err = self.rows_of(body, "--root", str(self.work))
        self.assertEqual(results, ["ok", "no-page", "no-page", "no-page", "no-page",
                                   "ok", "no-page"])
        self.assertEqual((code, err), (0, ""))

    def test_17_input_file_errors_are_exit_2(self):
        for target in (str(self.work / "absent.md"), str(self.work)):
            code, out, err = self.call(target)
            self.assertEqual((code, out), (2, ""))
            self.assertIn("claimcheck:", err)
        binary = self.work / "bin.md"
        binary.write_bytes(b"\xff\xfe| Claim | Quote |\n")
        code, _, err = self.call(str(binary))
        self.assertEqual(code, 2)
        self.assertIn("not UTF-8", err)

    def test_18_crlf_log_and_bad_filter_keep_long_ok_rows(self):
        path = self.work / "crlf.md"
        text = ("# Log\n\n" + HEADER
                + f'| L1. long | s | yes | `man: demo(1) :: "{SIXTEEN}"` | - | u |\n'
                + '| L2. short | s | yes | `man: demo(1) :: "-q hides the banner"` | - | u |\n')
        path.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        code, out, err = self.call(str(path), "--bad")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("LONG(16)", out)
        self.assertNotIn("L2", out)
        self.assertIn("2 rows: ok 2", out)

    def test_19_man_runs_without_a_shell_pager_or_injected_options(self):
        self.write_stub("man", MAN_STUB.replace(
            "mode = os.environ", 'with open(record + ".env", "a", encoding="utf-8") as h:\n'
            '    h.write(repr([os.environ.get(k) for k in ("MANOPT", "MANPAGER", "PAGER", "MANWIDTH")]) + "\\n")\n'
            'mode = os.environ', 1).format(page=repr(DEMO_PAGE)))
        os.environ["MANOPT"] = "--html"
        try:
            code, results, _, _ = self.rows_of(
                self.quote_row(1, 'man: demo(1) :: "-q hides the banner"'))
        finally:
            os.environ.pop("MANOPT", None)
        self.assertEqual((code, results), (0, ["ok"]))
        seen = (self.base / "record.txt.env").read_text(encoding="utf-8").strip()
        self.assertEqual(seen, repr([None, "cat", "cat", "80"]))
        self.assertEqual(self.record.read_text(encoding="utf-8").splitlines()[0],
                         "man 1 demo")
        self.assertNotIn("shell=True", (HERE / "claimcheck").read_text(encoding="utf-8"))

    def test_20_non_utf8_output_streams_do_not_raise(self):
        import subprocess
        import sys
        path = self.log("U.md", "# Log\n\n" + HEADER +
                        self.quote_row(1, 'man: demo(1) :: "-q hides the banner"',
                                       "caf\u00e9 \u2714"))
        env = dict(os.environ, PYTHONIOENCODING="ascii", LC_ALL="C",
                   PYTHONDONTWRITEBYTECODE="1")
        done = subprocess.run([sys.executable, str(HERE / "claimcheck"), path],
                              capture_output=True, text=True, env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_21_dash_variants_fold_and_a_page_is_read_once(self):
        code, results, _, _ = self.rows_of(
            self.quote_row(1, 'man: demo(1) :: "A pre-fix and -z option."')
            + self.quote_row(2, 'man: demo(1) :: "-q hides the banner"')
            + self.quote_row(3, 'man: demo(1) :: "-q is not the default"'))
        self.assertEqual((code, results), (0, ["ok", "ok", "ok"]))
        calls = [line for line in self.record.read_text(encoding="utf-8").splitlines()
                 if line.startswith("man ")]
        self.assertEqual(calls, ["man 1 demo"])

    def test_22_a_claim_without_an_id_is_named_by_its_row_number(self):
        body = ("| first claim | s | yes | none | - | u |\n"
                "| C7. second | s | yes | none | - | u |\n"
                "| S101-4. third | s | yes | none | - | u |\n"
                "| fourth: not an id. | s | yes | none | - | u |\n")
        code, _, out, _ = self.rows_of(body)
        self.assertEqual([row[1] for row in self.row_fields(out)],
                         ["r1", "C7", "S101-4", "r4"])


if __name__ == "__main__":
    unittest.main()
