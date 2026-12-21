# N25-FX: N25 fix for the shared outside-cards path

Files changed: tools/test_eval_export.py, dev/logs/N25-FX.md

## Change

Test: `ExportCardsDirTest.test_cards_dir_outside_the_allowed_roots_is_refused` (tools/test_eval_export.py, lines 568 to 577 before the change). No import change was needed (`tempfile`, `shutil`, `Path` are already imported).

Old code, verbatim:

```
    def test_cards_dir_outside_the_allowed_roots_is_refused(self):
        outside = self.base / ".." / ".." / "outside-cards"
        outside.mkdir(parents=True, exist_ok=True)
        try:
            self.write_card(outside / "vmcore" / "outside.md", "outside", "vmcore")
            result = self.run_export("--cards-dir", str(outside), "--out", str(self.out))
            self.assertEqual(result.returncode, 2)
            self.assertIn("is outside", result.stderr)
        finally:
            shutil.rmtree(outside, ignore_errors=True)
```

New code, verbatim:

```
    def test_cards_dir_outside_the_allowed_roots_is_refused(self):
        outside_root = tempfile.mkdtemp(prefix="outside-cards-")
        outside = Path(outside_root) / "cards"
        try:
            outside.mkdir()
            self.write_card(outside / "vmcore" / "outside.md", "outside", "vmcore")
            result = self.run_export("--cards-dir", str(outside), "--out", str(self.out))
            self.assertEqual(result.returncode, 2)
            self.assertIn("is outside", result.stderr)
        finally:
            shutil.rmtree(outside_root, ignore_errors=True)
```

Why it is unique per run: `tempfile.mkdtemp` creates a new random directory name on every call, so two concurrent runs get two different directories and neither removes the other's. The directory sits directly under the system temp dir, which is neither under `/tmp/opencode/` nor inside the repository, so `tools/export.py` still refuses it with "is outside /tmp/opencode/ and the repository". The `finally` removes the whole unique root.

## Verification

a. Single test, 10 runs (`python3 -B -m unittest discover -s tools -p test_eval_export.py -k test_cards_dir_outside_the_allowed_roots_is_refused`): 10 of 10 OK. A `-v` run printed `Ran 1 test ... OK`.
b. `ls -d /tmp/outside-cards` before the runs: no such file. After the 10 runs and after the full suite: still no such file. Also no `/tmp/outside-cards-*` left behind. The test no longer writes to the shared path.
c. `ExportCardsDirTest` class (`-k ExportCardsDirTest`): Ran 9 tests, OK.
d. Full suite (`discover -s tools -p "test_*.py"`): Ran 1145 tests in 51.2 s, OK.
e. `python3 -B tools/validate.py`: 212 cards, 20 skills: 0 errors, 2 warnings (the same two warnings as before: `kernel-module-identity-vermagic-modinfo-and-module-symvers.md` and `stuck-process-first-split-by-state-letter-and-syscall.md`, both heuristic).
f. `git diff --stat`: `tools/test_eval_export.py | 7 ++++---` (1 file, 4 insertions, 3 deletions). Untracked files: dev/logs/N25-0.md, dev/logs/N25-D.md (pre-existing from earlier lanes), and this log. No `__pycache__` created. The concurrent-run check (four parallel single-test loops, as N25-D proposed) was not run in this lane.

## Other shared-path hits (not changed)

`grep -rn "outside-cards" tools/`: only the new line in this change (`tools/test_eval_export.py:569`). No other test uses the fixed `/tmp/outside-cards`.

`grep -rn "/tmp/" tools/test_*.py`: about 50 lines in 8 files. Most are the shared scratch root `/tmp/opencode` (per-run `mkdtemp` under it, or only a path check), or string literals and env values that are not file writes. The entries that name a fixed shared path a test writes or checks:

- tools/test_fetch_sources.py:485 and :480: fixed `/tmp/fetch-sources-test-index.txt`, asserted absent. Same class of collision as the one fixed here (not changed).
- tools/test_lab.py:4894, 4896, 4943, 4944, 5856, 7923: fixed `/tmp/lab-step.sh`, `/tmp/lab-setup`, `/tmp/lab-x` in command strings (text checks, not written by the test; not analysed further).
- The other hits: tools/test_check_man_out.py:6, 47-49, 90; tools/test_claimcheck.py:400; tools/test_eval_export.py:8, 28, 475, 479, 480, 487; tools/test_hedgelint.py:5, 24, 252, 255, 332, 333, 350; tools/test_kmsg.py:110; tools/test_lab.py:4826, 4832, 4920, 4924, 5462, 5748, 6303; tools/test_snapshot.py:4, 5, 25, 52, 133, 417. These are `/tmp/opencode` roots, `/tmp/opencode/man-check` (a fixed folder name, not a per-run one), or literals. Not analysed in depth.

## Verdict

VERDICT: fixed

STATUS: DONE
cost: in=60000 out=6000 (estimate)
