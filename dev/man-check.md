# Man-check design (T015)

Purpose: earn the `man` command tag with a script, so reviewers only look at what the script could not confirm.

## Meaning of the tags

- `man`: the tool exists in the family's release environment and every flag and subcommand in the row appears in that tool's man page or `--help` output there.
- `unverified`: not confirmed by the script and not confirmed by a reviewer.
- `lab`: a lab run written by `tools/lab`, recorded as a run id in `lab_record`. The script never sets it and keeps an existing valid `lab` tag.

A script result is evidence, not proof of behavior: it shows syntax is documented, not that the command does what the card says. Reviewers still judge meaning.

## Environments

Upstream public repositories matching each release, run as containers (podman or docker). Candidates, to be confirmed for availability by T016:

| Release scope | Candidate image | Proxy? |
| - | - | - |
| debian12, debian13 | `debian:12`, `debian:13` | no |
| ubuntu2204, ubuntu2404 | `ubuntu:22.04`, `ubuntu:24.04` | no |
| rhel8, rhel9, rhel10 | AlmaLinux 8, 9, 10 (CentOS Stream for 9 and 10 as a cross-check) | yes, a rebuild or upstream of RHEL |
| sles15sp6, sles15sp7 | SLE BCI 15.6 and 15.7 from the public SUSE registry, else openSUSE Leap 15.6 | partly |
| sles16 | openSUSE Leap 16.0 | yes |

The man-check keeps its containers even though the lab runs kernel-dependent steps in VMs: it only reads manuals and help text (ADR 0014 decision 6).

The report records the exact image and marks results from proxies as `proxy`. A `man` tag needs confirmation on the proxy of the same major version; a `proxy` flag stays in the report, not in the card.

## Procedure per command row

1. Parse the Commands table. Skip `n/a:` rows. Split chains on ` then `. Drop backticks, placeholders `<X>` and shell redirections.
2. Per command take the tool (first word, skipping `sudo` and variable assignments), its flags (tokens starting with `-`) and any subcommand words. A negative number such as `-1` is an argument, not a flag.
3. Select images from the row's family or release; an `all` row needs every family's image.
4. In the image: install the package that provides the tool (map in `tools/man-check/packages.txt`, maintained by tier L), install the man pages (`man-db`), then collect `man <tool>` as text and `<tool> --help` output.
5. Classify:
   - `confirmed`: tool found, every flag and subcommand present in the man or help text.
   - `tool-missing`: not installable from the image's repositories.
   - `flag-missing` or `subcommand-missing`: names the missing token.
   - `not-checkable`: interactive sessions (`crash>`, `gdb`), kernel paths, sysctl keys, pipelines.
   A row that names a subcommand is checked only against that subcommand's own help text, so a flag found only in the tool's global options is not enough and a missing subcommand help makes the row `not-checkable`.
6. Propose `man` only when every needed image gives `confirmed`. Mixed results propose `unverified` plus a suggestion to split the row by family.
   A row that names a path (a token starting with `/`, or with `<` and holding `/`, such as `<KERNEL_SRC>/arch/x86/include/asm/trap_pf.h`) or a gdb `-ex`/`-iex` option stays `unverified` even when every image gives `confirmed`: the tool's own help cannot confirm a path or a script text.

## Out of scope

Kernel facts (`/proc`, `/sys`, `sysctl` keys, kernel messages) are not in man pages; they stay `not-checkable` and go to the reviewer, who may confirm them against kernel.org documentation.

## Output and use

- `dev/logs/man-check-<date>.json`, one record per row with image, result and missing tokens, plus a short Markdown summary.
- Dry run by default. `--apply` rewrites Verified cells and the card-level `verified` field deterministically (by the rule of ADR 0015); git is the backup.
- Container images and fetched man texts are cached in `dev/cache/man-check/` (git-ignored), so reruns work offline.
- Review tasks (T060 to T063) read this report and examine only rows that are not `confirmed`.

## Limits to state in every report

Proxy images, release minor-version drift, and that flag presence is not behavior.
