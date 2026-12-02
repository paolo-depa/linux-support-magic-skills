# PI-3 validator lint warnings

Three new lints in `tools/validate.py`. Each one only calls `rep.warn`; the
exit code is unchanged (0 on the deck). Messages name the lint so a reader can
find it in this log and in `dev/card-spec.md`.

## Heuristics as implemented

### `placeholder-defined`

- A placeholder is `<[A-Z][A-Z0-9_]*>`: upper case only. Lower-case angle forms
  such as `<pid>` are not placeholders. The front matter is never scanned
  (`card.body` starts after it).
- Scan the body in file order, after the H1. The first occurrence of each
  placeholder must be on a defining line.
- A defining line is a `Summary` or `Details` line that holds the placeholder
  and, after the line's first placeholder, one of ` is `, ` are `, ` means `,
  ` names `, ` holds `, ` stands for `, ` is the `, or a colon.
- Tuning: the marker is checked after the FIRST placeholder on the line, not
  after each one. That makes a definition list (`- `<A>` is ..., `<B>` the
  rest`) define every entry on it. Without this, the many compressed definition
  lists in the deck were false positives.
- Warn: `placeholder <X> is used before it is defined`.

### `man-tag-evidence`

- For a `## Commands` row tagged `man`, warn when the command text holds a path
  token (a word starting with `/`), `crash> `, `gdb> `, ` -ex `, ` -iex `, or
  the substring `-ex '`.
- Warn: `row tagged man names a path or a session; the brief says unverified`.

### `confirm-before-change` (heuristic, documented as such in the code)

- A row matches when it has `sysctl -w`; `sysctl` with a `key=value` argument;
  a `>`/`>>` redirection whose target starts with `/proc` or `/sys`; `echo`
  with a redirection; `rpcdebug`; `--vacuum`; `--rotate`; `--flush`;
  `systemctl` with restart/stop/start/enable/disable/mask/reload; `kill`;
  `rmmod`; `modprobe`; `mount`; `umount`; `swapoff`; `drop_caches`; `reboot`;
  `shutdown`.
- Warn when no line holding `CONFIRM WITH HUMAN` appears earlier in the
  `## Commands` section than the matching row.
- Tuning: a session row (`crash> `, `gdb> `) is skipped: `crash> mount` runs
  inside crash, not the host shell. The `echo` rule only looks after `echo`, so
  arithmetic `t>>i` no longer counts. `--vacuum` matches the `--vacuum-size=`
  form too.
- Warn: `command may change state; no CONFIRM WITH HUMAN line before it
  (heuristic, check)`.

## Counts on the deck (105 cards)

| Lint | Cards warning, before tuning | Cards warning, after tuning | Warning lines, after |
| - | - | - | - |
| `placeholder-defined` | 51 | 31 | 71 |
| `man-tag-evidence` | 4 | 4 | 4 |
| `confirm-before-change` | 2 | 0 | 0 |

"Before" is the first form of the rule (marker checked after each placeholder,
literal redirection match, no session skip). Under a third of the deck warns
after tuning for `placeholder-defined` (31/105); the two other lints were
already quiet or small.

### Example cards

`placeholder-defined` (after tuning):

- `deck/cards/binary-analysis/dwarf-sections-and-split-debug-files.md` line 30:
  `- if gdb prints ... -> `set substitute-path <OLD> <NEW>` maps ...` (`<OLD>`
  first used in an example command).
- `deck/cards/binary-analysis/faulting-instruction-to-fault-address.md`
  line 35: `| all | `gdb ... -ex 'info registers <REG>' <BIN> <CORE>` |
  unverified |` (`<REG>`, `<BIN>`, `<CORE>` first used in a command row).
- `deck/cards/vmcore/read-kernel-release-from-vmcore.md` line 31:
  `- use the release as `<KVER>` when installing packages ...` (used, defined
  later).

`man-tag-evidence` (all four are the same defect class as the brief, section 4:
a path or an `-ex` session tagged `man`):

- `deck/cards/kernel-log/oops-address-to-source-line.md` line 35:
  `| all | `gdb -batch -ex "list *(<FUNC>+<OFF>)" <VMLINUX>` | man |`
  (`-ex`).
- `deck/cards/vmcore/kdump-capture-chain.md` line 38:
  `| rhel | `grep -v "^#" /etc/kdump.conf` | man |` (path).
- `deck/cards/vmcore/kdump-failure-modes.md` line 39:
  `| all | `df -h /var/crash` | man |` (path).

`confirm-before-change` (before tuning, both false positives; after tuning 0):

- `deck/cards/kernel-log/kernel-taint-flags-decode.md` line 39:
  `| all | `t=$(cat ...); for i in $(seq 0 19); do [ $((t>>i&1)) = 1 ] && echo "bit $i"; done` | unverified |`
  (matched `echo` + the `>>` inside `$(( ))`; the deck is clean).
- `deck/cards/vmcore/crash-files-and-network.md` line 38:
  `| all | `crash> mount` | unverified |` (a read-only crash session command;
  the deck is clean).

## Tuning done

- `placeholder-defined`: moved the marker test to the line's first placeholder
  so a definition list defines all its entries. 51 -> 31 cards. The remaining
  hits are mostly placeholders first used in log-format templates or in command
  rows without a definition line; a few are definitional prose lines placed in
  `## Commands` (e.g. `glibc-malloc-abort-messages-decode.md`, `<LIBC>`), which
  the rule does not accept because a definition line is a Summary/Details line.
- `man-tag-evidence`: no tuning needed; 4/105, all real per the brief.
- `confirm-before-change`: skipped `crash> `/`gdb> ` rows, scoped the `echo`
  rule to text after `echo`, and let `--vacuum` match `--vacuum-size=`. 2 -> 0
  cards; both former hits were false positives.

No card was edited and no lint was silenced to make it quiet.

STATUS: DONE
cost: in=52000 out=6500 (estimate)
