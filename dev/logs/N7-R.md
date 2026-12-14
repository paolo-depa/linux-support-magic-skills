# N7-R: review of the N7 tools/ changes (taskcommit guard, check-man demote)

Task N7-R. Lane: N7-R. Role: reviewer. Tier: H. Fresh session. Facts used: the git diff vs HEAD of the five files, the N7-A and N7-B logs, the N7-B dry run against the N6 baseline, `dev/taskcommit.md` refusals, decisions entry 41 (a) and (b), and the two test runs. No card is in scope (no claims table; `tools/claimcheck` does not apply).

## Verdict: approved (no fix needed); one doc line recommended

## Change 1: taskcommit debug-artifact guard

Rule stated in 41 (a) and N7-A: refuse a path when its last component matches a DEBUG_GLOBS name and does not end in `.md`; folders stay refused.

- Code: one condition at `tools/taskcommit` line 336, `lib.debug_name(parts[-1]) and not parts[-1].endswith(".md")`. This is the whole diff in the tool. The shared `DEBUG_GLOBS` in `tools/_lib.py` is untouched, so `snapshot` and `mkmanifest` behave as before.
- Still refused (test `test_debug_names_refused`, refused list): `vmcore`, `vmcore-5.14.0`, `vmlinux`, `vmlinux-5.14.0-1`, `core`, `core.4242`, `core.x`, `app.debug`, `x.debug`. The folder `deck/cards/vmcore/` is refused: the last component is `vmcore`, no `.md` suffix (new test, exit 1, nothing staged, HEAD unchanged).
- Passes: `.md` card names. `test_debug_glob_keeps_md_names_and_refuses_folders` commits `deck/cards/vmcore/vmcoreinfo-note-contents.md` through `--apply` with a verdict-log, exit 0, path in the commit. The kept list (`notes.md`, `a.debug.md`, and so on) is unchanged.
- `x.core`: N7-A is right that `core.*` is a prefix glob, so `x.core` matches no pinned glob (`tools/test_lib.py` pins the tuple). `core.x` is an equivalent test of the suffix case. The doc line says `core.*`, which is accurate. No fault found.
- Doc: `dev/taskcommit.md` refusals bullet states the `.md` exemption, the passing card path and the refused folder and names. It matches the code.
- Residual, accepted and not a defect of this change: the guard checks the last component only, so a directory named `vmcore.md/` or a binary named `vmcore.md` would pass. This is the stated rule (an `.md` name is a card name); the folder check and the card-file check (`deck/cards/` entries need a verdict) still apply downstream. The existing gap that `vmcore/x.bin` is not refused (last component only) predates N7.
- Tests: `python3 -B -m unittest tools.test_taskcommit tools.test_lib` gave 35 tests, OK.

## Change 2: check-man demote extension

Rule stated in 41 (b): a token that starts with `<` and holds `/` demotes a confirmed row to unverified.

- Code: one added test in `names_path_or_script`, `token.startswith("<") and "/" in token`, plus a docstring line. The `lab` guard in `proposed_tag` still runs first (N7-B; the diff does not touch it), so a `lab` row is not downgraded by it.
- Tests: `test_confirmed_row_with_placeholder_path_is_unverified` (the real x86-page-fault command, expects `unverified`) and `test_placeholder_without_slash_is_not_a_path` (`somecmd --root <PLACEHOLDER>` stays `man`). `python3 -B -m unittest tools.test_check_man_out tools.test_check_man_parse tools.test_man` gave 30 tests, OK.
- Class check: the rule demotes `<X>/...` tokens, not bare `<X>` operands. As written it also catches a token such as `<PID>/` or `<FUNC>+<OFF>/<SIZE>`, which is not a literal path. That errs in the safe direction (to `unverified`) and none of those rows was `man` before (see below), so it has no effect on the deck; noted only as a looser class than "path".
- N7 report vs baseline, compared by script on the JSON: 721 records in both, same `card` and `row` keys in the same order, `candidates` and `images` equal. The only differing field on any record is one `proposed_tag`: `x86-page-fault-error-code-decode` row 1, `man` to `unverified`. All 721 `result` values are unchanged. Counts: `man` 111 to 110, `unverified` 585 to 586, `lab` 25 unchanged. In the N7 report the six rows with a `<...>/` token (this row, `oops-address-to-source-line` 1, `oops-saved-log-decode-script` 1 to 3, one bpftrace row) are all `unverified`; the other five were already `unverified` in N6, so only the one delta is expected and found.

## Judgement on `dev/man-check.md` line 41

Line 41 is step 6: "Propose `man` only when every needed image gives `confirmed`." Read alone it says a confirmed row on every image gets `man`. The tool now (and since N6-D) proposes `unverified` for a confirmed row that names a path or a gdb `-ex`/`-iex` option, and the demote class now includes a placeholder-prefixed path. The doc says nothing of this: `grep` for demote, path token and `-iex` in `dev/man-check.md` finds no match. So the doc and the tool disagree, and a human reading step 6 would expect `man` for the x86-page-fault row. A doc line is needed. It is a one-line change in a `dev/` file outside this task's write list, so the orchestrator applies it. Exact wording, to add as a new line directly after line 41 (keep item 6 as is):

`   A row that names a path (a token starting with `/`, or with `<` and holding `/`, such as `<KERNEL_SRC>/arch/x86/include/asm/trap_pf.h`) or a gdb `-ex`/`-iex` option stays `unverified` even when every image gives `confirmed`: the tool's own help cannot confirm a path or a script text.`

(Indent as a sub-line of item 6; the sentence uses the same wording the `names_path_or_script` docstring uses.)

## Unchecked

- No `--apply` run was reviewed (none made in N7); the demote only changes the report proposal.
- The class of a `/` inside other tokens (for example a quoted `awk` pattern) is the open decision 41 (c) and out of scope.
- Cards: none changed in this batch; `tools/validate.py` was not re-run by me (no card or skill touched; N7-A and N7-B report 0 errors).

Result: both changes match their stated rules and tests; the guard refuses the artifact names and the folder while `.md` card names pass; the N7 report shows the single expected delta; one doc line for `dev/man-check.md` is recommended (wording above).

STATUS: DONE
cost: in=30000 out=3500 (estimate)
