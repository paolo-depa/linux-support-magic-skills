#!/usr/bin/env python3
"""Tests for tools/fetch-sources. No test opens a socket.

A temporary repository root holds the manifest; sources are `file://` URLs and
the opener is a recording stub, so nothing here reaches the internet. The tool
is loaded with importlib so the tests can replace the module-level opener and
sleep.
"""

import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TOOL_PATH = HERE / "fetch-sources"

loader = importlib.machinery.SourceFileLoader("fetch_sources", str(TOOL_PATH))
spec = importlib.util.spec_from_loader(loader.name, loader)
tool = importlib.util.module_from_spec(spec)
loader.exec_module(tool)

TMPROOT = Path("/tmp/opencode")


def make_tempdir():
    if TMPROOT.is_dir():
        return Path(tempfile.mkdtemp(dir=TMPROOT))
    return Path(tempfile.mkdtemp())


def file_url(path):
    return Path(path).resolve().as_uri()


class StubResponse:
    def __init__(self, status, body=b"", final=None):
        self.status = status
        self._body = body
        self._final = final

    def geturl(self):
        return self._final

    def read(self, size=-1):
        if size is None or size < 0:
            return self._body
        return self._body[:size]

    def close(self):
        pass


class StubOpener:
    """Records every URL; a handler answers. No handler means 'unexpected'."""

    def __init__(self, handler=None):
        self.urls = []
        self.handler = handler

    def open(self, request, timeout=None):
        url = request.full_url
        self.urls.append(url)
        if self.handler is None:
            raise AssertionError(f"unexpected request to {url}")
        return self.handler(url, len(self.urls))


def respond_file(url, count):
    parsed = urllib.parse.urlparse(url)
    path = Path(urllib.request.url2pathname(parsed.path))
    return StubResponse(200, path.read_bytes(), final=url)


class FsCase(unittest.TestCase):
    def setUp(self):
        self.dir = make_tempdir()
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.repo = self.dir / "repo"
        (self.repo / "dev" / "fetch").mkdir(parents=True)
        self.source = self.dir / "src"
        self.source.mkdir()
        self.sleeps = []
        tool.sleep = self.sleeps.append
        self.opener = StubOpener()
        tool.opener = self.opener

    def manifest(self, rows, name="t"):
        text = "\n".join(" | ".join(row) for row in rows) + "\n"
        (self.repo / "dev" / "fetch" / f"{name}.txt").write_text(text, encoding="utf-8")

    def source_file(self, name, body):
        path = self.source / name
        path.write_bytes(body)
        return file_url(path)

    def run_tool(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tool.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def run_cli(self, *argv):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, str(TOOL_PATH), *argv],
                              capture_output=True, text=True, env=env)

    def dest(self, relative):
        return self.repo / relative


class TestDryRun(FsCase):
    def test_lists_rows_and_touches_nothing(self):
        url = self.source_file("a.txt", b"hello\n")
        self.manifest([
            ("G5", "1", url, "dev/cache/e12-sources/a.txt", "yes"),
            ("G5", "2", "-", "-", "no"),
        ])
        code, out, err = self.run_tool(
            "t", "--group", "G5", "--repo", str(self.repo), "--allow-file-urls")
        self.assertEqual(code, 0, err)
        self.assertIn("WOULD FETCH  G5/1", out)
        self.assertIn("SKIP     G5/2  not approved (approved: no)", out)
        self.assertIn("dry run: would fetch 1, skip 1", out)
        self.assertEqual(self.opener.urls, [])
        self.assertFalse((self.repo / "dev" / "cache").exists())
        self.assertFalse((self.repo / "dev" / "cache" / "fetch-t-index.txt").exists())


class TestFetch(FsCase):
    def test_file_urls_store_and_index(self):
        a = self.source_file("a.txt", b"alpha\n")
        b = self.source_file("b.txt", b"beta\n")
        self.manifest([
            ("G6", "1", a, "dev/cache/e12-sources/z.txt", "yes"),
            ("G6", "2", b, "dev/cache/e12-sources/y.txt", "yes"),
        ])
        self.opener.handler = respond_file
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch")
        self.assertEqual(code, 0, err)
        da = self.dest("dev/cache/e12-sources/z.txt")
        db = self.dest("dev/cache/e12-sources/y.txt")
        self.assertEqual(da.read_bytes(), f"SOURCE-URL: {a}\n".encode() + b"alpha\n")
        self.assertEqual(db.read_bytes(), f"SOURCE-URL: {b}\n".encode() + b"beta\n")
        self.assertEqual(len(self.opener.urls), 2)

        index = self.dest("dev/cache/fetch-t-index.txt")
        lines = index.read_text(encoding="utf-8").splitlines()
        self.assertTrue(lines[0].startswith("# fetch-sources index for t, groups G6"))
        entries = lines[1:]
        self.assertEqual(len(entries), 2)
        paths = [line.split("  ", 1)[1] for line in entries]
        self.assertEqual(paths, sorted(paths))
        for line in entries:
            digest, shown = line.split("  ", 1)
            self.assertEqual(digest,
                             hashlib.sha256((self.repo / shown).read_bytes()).hexdigest())

    def test_index_keeps_other_paths(self):
        url = self.source_file("a.txt", b"alpha\n")
        self.manifest([("G6", "1", url, "dev/cache/e12-sources/a.txt", "yes")])
        index = self.dest("dev/cache/fetch-t-index.txt")
        index.parent.mkdir(parents=True)
        index.write_text(
            "# old header\n"
            + "0" * 64 + "  dev/cache/e12-sources/keep.txt\n", encoding="utf-8")
        self.opener.handler = respond_file
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch")
        self.assertEqual(code, 0, err)
        text = index.read_text(encoding="utf-8")
        self.assertIn("dev/cache/e12-sources/keep.txt", text)
        self.assertIn("dev/cache/e12-sources/a.txt", text)
        self.assertNotIn("old header", text)


class TestRowsAndGroups(FsCase):
    def setUp(self):
        super().setUp()
        self.yes = self.source_file("a.txt", b"alpha\n")
        self.manifest([
            ("G5", "1", self.yes, "dev/cache/e12-sources/a.txt", "yes"),
            ("G5", "2", "-", "-", "no"),
            ("G6", "1", self.yes, "dev/cache/e12-sources/b.txt", "yes"),
        ])

    def test_unnamed_group_is_untouched(self):
        code, out, err = self.run_tool(
            "t", "--group", "G5", "--repo", str(self.repo), "--allow-file-urls")
        self.assertEqual(code, 0, err)
        self.assertIn("WOULD FETCH  G5/1", out)
        self.assertIn("SKIP     G5/2  not approved (approved: no)", out)
        self.assertNotIn("G6", out)

    def test_item_naming_a_no_row_is_refused(self):
        code, out, err = self.run_tool(
            "t", "--group", "G5", "--item", "2", "--repo", str(self.repo),
            "--allow-file-urls")
        self.assertEqual(code, 1)
        self.assertIn("row G5/2 is not approved", err)
        self.assertEqual(self.opener.urls, [])

    def test_unknown_group(self):
        code, out, err = self.run_tool(
            "t", "--group", "G9", "--repo", str(self.repo), "--allow-file-urls")
        self.assertEqual(code, 2)
        self.assertIn("known groups", err)

    def test_unknown_item(self):
        code, out, err = self.run_tool(
            "t", "--group", "G5", "--item", "9", "--repo", str(self.repo),
            "--allow-file-urls")
        self.assertEqual(code, 2)
        self.assertIn("unknown item 9", err)


class TestRetry(FsCase):
    def _prepare(self, body=b"ok\n"):
        url = self.source_file("a.txt", body)
        self.manifest([("G6", "1", url, "dev/cache/e12-sources/out.txt", "yes")])
        return url

    def test_two_429_then_200(self):
        self._prepare()

        def handler(url, count):
            if count <= 2:
                return StubResponse(429, b"slow", final=url)
            return StubResponse(200, b"ok\n", final=url)

        self.opener.handler = handler
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch", "--delay", "1")
        self.assertEqual(code, 0, err)
        self.assertTrue(self.dest("dev/cache/e12-sources/out.txt").is_file())
        self.assertEqual(self.sleeps, [1, 2])
        self.assertEqual(len(self.opener.urls), 3)

    def test_503_every_try_gives_up(self):
        self._prepare()
        self.opener.handler = lambda url, n: StubResponse(503, b"", final=url)
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch", "--delay", "1", "--retries", "2")
        self.assertEqual(code, 1)
        self.assertIn("gave up after 3 tries (503)", out)
        self.assertEqual(len(self.opener.urls), 3)
        self.assertEqual(self.sleeps, [1, 2])
        self.assertFalse(self.dest("dev/cache/e12-sources/out.txt").exists())

    def test_404_no_retry(self):
        self._prepare()
        self.opener.handler = lambda url, n: StubResponse(404, b"", final=url)
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch", "--delay", "1")
        self.assertEqual(code, 1)
        self.assertIn("404, no retry", out)
        self.assertEqual(len(self.opener.urls), 1)
        self.assertEqual(self.sleeps, [])

    def test_wait_capped_at_60(self):
        self._prepare()
        self.opener.handler = lambda url, n: StubResponse(429, b"", final=url)
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch", "--delay", "50", "--retries", "2")
        self.assertEqual(code, 1)
        self.assertEqual(self.sleeps, [50, 60])


class TestDestinationRules(FsCase):
    def _refuse(self, rows, *extra):
        self.manifest(rows)
        code, out, err = self.run_tool(
            "t", "--group", "G5", "--repo", str(self.repo), "--allow-file-urls",
            *extra)
        self.assertEqual(code, 1, (out, err))
        self.assertEqual(self.opener.urls, [])

    def test_outside_allowed_roots(self):
        url = self.source_file("a.txt", b"x")
        self._refuse([("G5", "1", url, "/etc/fetch-sources-test.txt", "yes")])

    def test_dotdot(self):
        url = self.source_file("a.txt", b"x")
        self._refuse([("G5", "1", url, "dev/cache/../a.txt", "yes")])

    def test_symlink_on_the_way(self):
        url = self.source_file("a.txt", b"x")
        cache = self.repo / "dev" / "cache"
        cache.mkdir(parents=True)
        outside = self.dir / "outside"
        outside.mkdir()
        os.symlink(outside, cache / "link")
        self._refuse([("G5", "1", url, "dev/cache/link/a.txt", "yes")])

    def test_duplicate_destination(self):
        url = self.source_file("a.txt", b"x")
        self._refuse([
            ("G5", "1", url, "dev/cache/e12-sources/a.txt", "yes"),
            ("G5", "2", url, "dev/cache/e12-sources/a.txt", "yes"),
        ])

    def test_http_is_refused(self):
        self._refuse([("G5", "1", "http://example.invalid/x",
                       "dev/cache/e12-sources/a.txt", "yes")])

    def test_file_url_without_flag(self):
        url = self.source_file("a.txt", b"x")
        self.manifest([("G5", "1", url, "dev/cache/e12-sources/a.txt", "yes")])
        code, out, err = self.run_tool(
            "t", "--group", "G5", "--repo", str(self.repo))
        self.assertEqual(code, 1)
        self.assertEqual(self.opener.urls, [])


class TestOverwrite(FsCase):
    def _prepare(self, body=b"new\n"):
        url = self.source_file("a.txt", body)
        self.manifest([("G6", "1", url, "dev/cache/e12-sources/out.txt", "yes")])
        dest = self.dest("dev/cache/e12-sources/out.txt")
        dest.parent.mkdir(parents=True)
        dest.write_bytes(b"old\n")
        return dest

    def test_existing_is_skipped_without_force(self):
        dest = self._prepare()
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch")
        self.assertEqual(code, 0, err)
        self.assertIn("exists (use --force)", out)
        self.assertEqual(dest.read_bytes(), b"old\n")
        self.assertEqual(self.opener.urls, [])

    def test_force_replaces(self):
        dest = self._prepare()
        self.opener.handler = respond_file
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch", "--force")
        self.assertEqual(code, 0, err)
        self.assertTrue(dest.read_bytes().endswith(b"new\n"))
        self.assertEqual(len(self.opener.urls), 1)

    def test_failed_force_keeps_old_file(self):
        dest = self._prepare()
        self.opener.handler = lambda url, n: StubResponse(404, b"", final=url)
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch", "--force")
        self.assertEqual(code, 1)
        self.assertEqual(dest.read_bytes(), b"old\n")


class TestLimits(FsCase):
    def test_over_max_bytes_is_exit_3(self):
        url = self.source_file("a.txt", b"x" * 10)
        self.manifest([("G6", "1", url, "dev/cache/e12-sources/out.txt", "yes")])
        self.opener.handler = respond_file
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch", "--max-bytes", "5")
        self.assertEqual(code, 3)
        self.assertIn("over --max-bytes", out)
        self.assertFalse(self.dest("dev/cache/e12-sources/out.txt").exists())

    def test_not_utf8_is_exit_1(self):
        url = self.source_file("a.txt", b"\xff\xfeok")
        self.manifest([("G6", "1", url, "dev/cache/e12-sources/out.txt", "yes")])
        self.opener.handler = respond_file
        code, out, err = self.run_tool(
            "t", "--group", "G6", "--repo", str(self.repo),
            "--allow-file-urls", "--fetch")
        self.assertEqual(code, 1)
        self.assertIn("not UTF-8", out)
        self.assertFalse(self.dest("dev/cache/e12-sources/out.txt").exists())


class TestManifestFormat(FsCase):
    def _expect(self, line, lineno):
        manifest = self.repo / "dev" / "fetch" / "t.txt"
        manifest.write_text(line + "\n", encoding="utf-8")
        result = self.run_cli(
            "t", "--group", "G5", "--repo", str(self.repo), "--allow-file-urls")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(f"{manifest}:{lineno}", result.stderr)

    def test_four_fields(self):
        self._expect("G5 | 1 | https://example.invalid/x | dev/cache/e12-sources/x.txt", 1)

    def test_bad_approved_value(self):
        self._expect("G5 | 1 | https://example.invalid/x | dev/cache/e12-sources/x.txt | maybe", 1)

    def test_url_with_a_blank(self):
        self._expect("G5 | 1 | https://example.invalid/a b | dev/cache/e12-sources/x.txt | yes", 1)

    def test_dash_on_a_yes_row(self):
        self._expect("G5 | 1 | - | - | yes", 1)

    def test_bad_group(self):
        self._expect("G5! | 1 | https://example.invalid/x | dev/cache/e12-sources/x.txt | yes", 1)


class TestReviewAdditions(FsCase):
    """Cases added by review WF4-R1. Still no socket: only file: URLs and stubs."""

    def _fetch(self, *extra, group="G6"):
        return self.run_tool("t", "--group", group, "--repo", str(self.repo),
                             "--allow-file-urls", "--fetch", *extra)

    def test_opener_has_no_http_ftp_data_or_cookie_handler(self):
        handlers = tool.make_opener().handlers
        names = {type(handler).__name__ for handler in handlers}
        for banned in ("HTTPHandler", "FTPHandler", "DataHandler",
                       "HTTPCookieProcessor", "HTTPBasicAuthHandler",
                       "HTTPPasswordMgr"):
            self.assertNotIn(banned, names)
        self.assertIn("HTTPSHandler", names)

    def test_redirect_only_to_https(self):
        handler = tool.HttpsOnlyRedirect()
        request = urllib.request.Request("https://example.invalid/a")
        for target in ("http://example.invalid/b", "ftp://example.invalid/b",
                       "file:///etc/passwd"):
            with self.assertRaises(urllib.error.HTTPError, msg=target):
                handler.redirect_request(request, None, 302, "Found", {}, target)
        followed = handler.redirect_request(request, None, 302, "Found", {},
                                            "https://example.invalid/b")
        self.assertEqual(followed.full_url, "https://example.invalid/b")

    def test_real_opener_reads_a_file_url(self):
        # Only the file: handler of the real opener is used; no socket is opened.
        url = self.source_file("a.txt", b"alpha\n")
        self.manifest([("G6", "1", url, "dev/cache/e12-sources/a.txt", "yes")])
        tool.opener = tool.make_opener()
        code, out, err = self._fetch()
        self.assertEqual(code, 0, (out, err))
        self.assertTrue(self.dest("dev/cache/e12-sources/a.txt").read_bytes()
                        .endswith(b"alpha\n"))

    def test_credentials_in_url_are_refused(self):
        self.manifest([("G6", "1", "https://user:secret@example.invalid/x",
                        "dev/cache/e12-sources/a.txt", "yes")])
        code, out, err = self._fetch()
        self.assertEqual(code, 1, err)
        self.assertEqual(self.opener.urls, [])

    def test_symlinked_cache_root_is_refused(self):
        url = self.source_file("a.txt", b"x")
        away = self.dir / "away"
        away.mkdir()
        os.symlink(away, self.repo / "dev" / "cache")
        self.manifest([("G6", "1", url, "dev/cache/a.txt", "yes")])
        code, out, err = self._fetch()
        self.assertEqual(code, 1, err)
        self.assertEqual(list(away.iterdir()), [])
        self.assertEqual(self.opener.urls, [])

    def test_index_may_not_be_a_stored_file_or_outside(self):
        url = self.source_file("a.txt", b"x")
        self.manifest([("G6", "1", url, "dev/cache/a.txt", "yes")])
        for index in ("dev/cache/a.txt", "/tmp/fetch-sources-test-index.txt",
                      "dev/fetch/t.txt"):
            code, out, err = self._fetch("--index", index)
            self.assertEqual(code, 1, (index, err))
        self.assertEqual(self.opener.urls, [])
        self.assertFalse(Path("/tmp/fetch-sources-test-index.txt").exists())

    def test_repository_folders_other_than_dev_cache_are_refused(self):
        # The test repository lies under /tmp/opencode, which is an allowed root;
        # deck/, tools/, skills/ and the rest of dev/ must stay closed all the same.
        url = self.source_file("a.txt", b"x")
        for dest in ("deck/cards/t/a.md", "tools/a.py", "skills/a/SKILL.md",
                     "dev/AUDIT.md", str(self.repo / "tools" / "b.py")):
            self.manifest([("G6", "1", url, dest, "yes")])
            code, out, err = self._fetch()
            self.assertEqual(code, 1, (dest, err))
            self.assertIn("outside dev/cache/", err, dest)
        self.assertEqual(self.opener.urls, [])
        self.assertFalse((self.repo / "tools").exists())
        # A folder outside the repository but under /tmp/opencode stays allowed.
        self.opener.handler = respond_file
        target = self.dir / "elsewhere" / "a.txt"
        self.manifest([("G6", "1", url, str(target), "yes")])
        code, out, err = self._fetch()
        self.assertEqual(code, 0, (out, err))
        self.assertTrue(target.is_file())

    def test_unreadable_index_stops_before_the_network(self):
        url = self.source_file("a.txt", b"x")
        self.manifest([("G6", "1", url, "dev/cache/a.txt", "yes")])
        index = self.dest("dev/cache/fetch-t-index.txt")
        index.parent.mkdir(parents=True)
        index.write_bytes(b"\xff\xfe\n")
        code, out, err = self._fetch()
        self.assertEqual(code, 2, err)
        self.assertEqual(self.opener.urls, [])

    def test_destination_that_is_a_folder_or_too_long(self):
        url = self.source_file("a.txt", b"x")
        self.dest("dev/cache/a.txt").mkdir(parents=True)
        self.manifest([("G6", "1", url, "dev/cache/a.txt", "yes")])
        code, out, err = self._fetch("--force")
        self.assertEqual(code, 1, err)
        self.manifest([("G6", "1", url, "dev/cache/" + "a" * 5000, "yes")])
        code, out, err = self._fetch()
        self.assertEqual(code, 1, err)
        self.assertEqual(self.opener.urls, [])

    def test_transport_errors_fail_one_row_and_the_run_goes_on(self):
        import http.client
        a = self.source_file("a.txt", b"alpha\n")
        b = self.source_file("b.txt", b"beta\n")
        self.manifest([("G6", "1", a, "dev/cache/e12-sources/a.txt", "yes"),
                       ("G6", "2", b, "dev/cache/e12-sources/b.txt", "yes")])

        def handler(url, count):
            if count == 1:
                raise http.client.BadStatusLine("garbage")
            return respond_file(url, count)

        self.opener.handler = handler
        code, out, err = self._fetch()
        self.assertEqual(code, 1, err)
        self.assertIn("FAILED   G6/1", out)
        self.assertIn("FETCHED  G6/2", out)
        index = self.dest("dev/cache/fetch-t-index.txt").read_text(encoding="utf-8")
        self.assertIn("e12-sources/b.txt", index)
        self.assertNotIn("e12-sources/a.txt", index)

    def test_failed_forced_row_keeps_and_indexes_the_old_file(self):
        url = self.source_file("a.txt", b"new\n")
        self.manifest([("G6", "1", url, "dev/cache/e12-sources/a.txt", "yes")])
        old = self.dest("dev/cache/e12-sources/a.txt")
        old.parent.mkdir(parents=True)
        old.write_bytes(b"old\n")
        self.opener.handler = lambda url, n: StubResponse(404, b"", final=url)
        code, out, err = self._fetch("--force")
        self.assertEqual(code, 1)
        self.assertEqual(old.read_bytes(), b"old\n")
        index = self.dest("dev/cache/fetch-t-index.txt").read_text(encoding="utf-8")
        digest = hashlib.sha256(b"old\n").hexdigest()
        self.assertIn(f"{digest}  dev/cache/e12-sources/a.txt", index)

    def test_store_failure_is_a_failed_row_not_a_crash(self):
        url = self.source_file("a.txt", b"new\n")
        self.manifest([("G6", "1", url, "dev/cache/e12-sources/a.txt", "yes")])
        self.opener.handler = respond_file
        original = tool.store

        def broken(destination, url, body, force):
            raise FileExistsError(17, "File exists")

        tool.store = broken
        try:
            code, out, err = self._fetch()
        finally:
            tool.store = original
        self.assertEqual(code, 1, err)
        self.assertIn("FAILED   G6/1", out)
        self.assertIn("cannot store", out)

    def test_fetch_with_dry_run_is_a_usage_error(self):
        url = self.source_file("a.txt", b"x")
        self.manifest([("G6", "1", url, "dev/cache/a.txt", "yes")])
        code, out, err = self._fetch("--dry-run")
        self.assertEqual(code, 2, err)
        self.assertEqual(self.opener.urls, [])
        self.assertFalse((self.repo / "dev" / "cache").exists())

    def test_files_fetched_before_a_crash_are_still_indexed(self):
        a = self.source_file("a.txt", b"alpha\n")
        b = self.source_file("b.txt", b"beta\n")
        self.manifest([("G6", "1", a, "dev/cache/e12-sources/a.txt", "yes"),
                       ("G6", "2", b, "dev/cache/e12-sources/b.txt", "yes")])

        def handler(url, count):
            if count == 2:
                raise KeyboardInterrupt()
            return respond_file(url, count)

        self.opener.handler = handler
        with self.assertRaises(KeyboardInterrupt):
            self._fetch()
        index = self.dest("dev/cache/fetch-t-index.txt").read_text(encoding="utf-8")
        self.assertIn("dev/cache/e12-sources/a.txt", index)

    def test_dry_run_leaves_no_trace_even_for_the_index(self):
        url = self.source_file("a.txt", b"x")
        self.manifest([("G6", "1", url, "dev/cache/a.txt", "yes")])
        before = sorted(p.relative_to(self.repo).as_posix()
                        for p in self.repo.rglob("*"))
        code, out, err = self.run_tool("t", "--group", "G6", "--repo", str(self.repo),
                                       "--allow-file-urls")
        self.assertEqual(code, 0, err)
        self.assertEqual(before, sorted(p.relative_to(self.repo).as_posix()
                                        for p in self.repo.rglob("*")))
        self.assertEqual(self.opener.urls, [])


class TestRealManifest(unittest.TestCase):
    def test_e12_manifest_parses_and_counts(self):
        e12 = ROOT / "dev" / "fetch" / "e12.txt"
        self.assertTrue(e12.is_file(), f"missing {e12}")
        rows = tool.parse_manifest(e12)
        yes = [row for row in rows if row.approved == "yes"]
        no = [row for row in rows if row.approved == "no"]
        # Section 4 of dev/workflow-v4.md says 58 yes rows, but the folder holds
        # 57 files (6 in G5, 21 top-level and 30 under availability/ in G6) and
        # FETCHED.txt lists 57; one row per existing file is the sourced truth.
        self.assertEqual(len(yes), 57)
        self.assertEqual(len(no), 20)
        self.assertEqual({row.group for row in yes}, {"G5", "G6"})
        self.assertEqual({row.item for row in yes if row.group == "G5"}, {"1", "2"})
        self.assertEqual({row.item for row in yes if row.group == "G6"},
                         {"1", "2", "3", "4", "5", "6"})
        expected_no = {(group, str(item)) for group, count in
                       (("G1", 4), ("G2", 6), ("G3", 6), ("G4", 3)) for item in
                       range(1, count + 1)} | {("G5", "5")}
        self.assertEqual({(row.group, row.item) for row in no}, expected_no)
        destinations = [row.dest for row in yes]
        self.assertEqual(len(destinations), len(set(destinations)))
        for row in yes:
            self.assertTrue(row.url.startswith("https://"), row.url)
            self.assertTrue(row.dest.startswith("dev/cache/e12-sources/"), row.dest)

        sources = ROOT / "dev" / "cache" / "e12-sources"
        if sources.is_dir():
            fetched = sources / "FETCHED.txt"
            if fetched.is_file():
                listed = [line for line in fetched.read_text(encoding="utf-8").split("\n")
                          if line and not line.startswith("#")]
                self.assertEqual(len(yes), len(listed))
            for row in yes:
                path = ROOT / row.dest
                self.assertTrue(path.is_file(), f"missing {path}")
                first = path.read_text(encoding="utf-8").split("\n", 1)[0]
                self.assertEqual(first, f"SOURCE-URL: {row.url}")

    def test_real_manifest_dry_run_is_quiet(self):
        e12 = ROOT / "dev" / "fetch" / "e12.txt"
        self.assertTrue(e12.is_file())
        index = ROOT / "dev" / "cache" / "fetch-e12-index.txt"
        existed = index.exists()
        sleeps, opener = tool.sleep, tool.opener
        recorder = StubOpener()
        tool.opener = recorder
        tool.sleep = lambda seconds: None
        try:
            out, err = io.StringIO(), io.StringIO()
            groups = [item for group in ("G1", "G2", "G3", "G4", "G5", "G6")
                      for item in ("--group", group)]
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = tool.main(["e12"] + groups)
        finally:
            tool.sleep, tool.opener = sleeps, opener
        self.assertEqual(code, 0, err.getvalue())
        self.assertEqual(recorder.urls, [])
        self.assertIn("dry run:", out.getvalue())
        if not existed:
            self.assertFalse(index.exists())


if __name__ == "__main__":
    unittest.main()
