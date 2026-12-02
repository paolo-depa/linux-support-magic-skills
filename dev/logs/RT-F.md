# RT-F test independent of card tags

## What changed and why

`tools/test_validate.py` -> `test_defect_pipe_inside_cell` seeded its defect by
replacing the literal `"| man |\n"` in
`deck/cards/kernel-log/oops-address-to-source-line.md`. That card's only `man`
row was re-tagged `unverified`, so the literal no longer existed and the test
failed on `mutate`'s fixture-drift assertion. A test must not depend on a real
card's tag value.

The test now reads the card, splits at `## Commands`, and uses one regex with
`re.subn(count=1)` on the first data row:
`^(\| [^|\n]+ \| `[^`\n]*`) \| ([^|\n]+) \|$` replaced by `\1 | grep . | \2 |`.
That keeps whatever tag the row carries and adds an extra pipe and cell, so the
seeded defect (a pipe inside a cell / a four-cell row) is still produced and the
validator still reports `a pipe inside a cell is not allowed`. The assertion text
and the test's intent are unchanged; an `assertEqual(count, 1)` guard turns a
future card-shape change into a clear fixture-drift failure. `import re` was
added. Diff is confined to this one test plus the import.

## Scan of tools/test_validate.py for hard-coded card references

No test hard-codes a token count or a line number; token/card counts in
`test_six_cards_pass` are computed from the tree. The remaining literals:

- test_defect_tokens_over_limit: anchor `"\n## Commands"` in
  vmcore/task-struct-state-field-rename.md. Structural heading, no tag value.
  Holds (passes).
- test_defect_pipe_inside_cell: was `"| man |\n"` (tag value); now a tag-agnostic
  regex over the first Commands data row. Holds (passes).
- test_defect_verified_above_lowest_tag: `"verified: unverified"`
  front-matter field of vmcore/task-struct-state-field-rename.md. A `verified`
  field, not a row tag. Holds (passes).
- test_defect_related_link_missing: `"- oops-address-to-source-line:"` Related
  bullet of kernel-log/oops-saved-log-decode-script.md. Holds (passes).
- test_defect_topic_not_matching_folder: `"topic: kernel-log"` of
  kernel-log/kernel-taint-flags-decode.md. Holds (passes).
- test_family_row_repeating_all_command_warns: full row
  `"| sles | `systemctl status kdump` | unverified |"` of
  vmcore/kdump-failure-modes.md. Contains the tag `unverified`, so tag-dependent
  but the tag is incidental to the warning. Holds (passes).
- test_artifact_log_accepted and test_defect_unknown_artifact:
  `"artifacts: [vmcore]"` front matter of vmcore/kdump-failure-modes.md. Holds
  (passes).
- test_placeholder_used_before_defined_warns: full row
  `"| all | `crash --osrelease <VMCORE>` | man |"` of
  vmcore/read-kernel-release-from-vmcore.md. Contains the tag `man`,
  incidental to the placeholder lint. Holds (passes).
- test_placeholder_defined_in_commands_text_before_table_is_quiet: Details line
  "`<PID>` is the process ID of a task shown in `D`." in
  kernel-log/nfs-hang-d-state-and-killable-waits.md. Holds (passes).
- test_man_tag_with_path_warns: full row `"| all | `crash --osrelease <VMCORE>`
  | man |"` of vmcore/vmcoreinfo-note-contents.md. Tag `man` is required by the
  lint under test, so not incidental. Holds (passes).
- test_state_change_without_confirm_warns: full row
  `"| all | `cat /proc/cmdline` | unverified |"` of
  vmcore/kdump-failure-modes.md. Tag `unverified` is incidental to the
  state-change warning. Holds (passes).
- test_lints_warn_without_changing_the_exit_code: the same three rows as the
  three cases above (read-kernel-release, vmcoreinfo, kdump-failure-modes).
  Tag-dependent only where the lint under test needs that tag. Holds (passes).
- Quiet checks (test_mixed_table..., test_placeholder_defined_before_use_is_quiet,
  test_placeholder_defined_by_bullet_list_is_quiet,
  test_log_notation_placeholder_outside_commands_is_quiet,
  test_man_tag_without_path_or_session_is_quiet,
  test_state_change_after_confirm_is_quiet) name a card only and assert a
  message is absent; no row text or tag literal. Holds (passes).
- test_state_changing_heuristic_matches_verbs_not_patterns: unit test of
  validate.state_changing on command strings, no card. Holds (passes).

Per the task, only the failing test was changed. The other tag-value literals
above still pass; they were left as-is because the tag is either required by the
lint under test or incidental, and changing them was out of scope.

STATUS: DONE
cost: in=41000 out=3200 (estimate)
