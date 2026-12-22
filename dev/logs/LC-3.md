# LC-3: Level C reader pass - judged baseline (run levelc-2026-12-22)

Reader: H-tier reader LC-2 (the name written into the decisions file). Inputs: the stored report `dev/logs/levelc-2026-12-22.json` (answers, regex grading, no model call), the fixtures under `deck/eval/logs/`. Offline throughout; no network, no live call.

## Judgments

Method: for each missed fact I read the stored answer next to the fixture log and the fact regex, and asked "did the model say this, in other words?". Nine of ten yes; the regexes are literal-phrase tests, and the answers paraphrased.

| fixture | fact (regex) | call | reason |
|---|---|---|---|
| fx-kernel-bug-invalid-opcode | #1 `kernel BUG at` | met | "A kernel BUG() fired in ext4 at `fs/ext4/inode.c:1402`": the BUG line with file and line; only the literal "kernel BUG at" is absent |
| fx-multi-ext4-readonly | #1 `EXT4-fs error` | met | the answer names the first line as the root cause (ext4 metadata inconsistency on dm-2, deleted inode 131075 referenced from inode #2, process postgres); the ext4 error line is said, without the literal. Weakest rescue of the nine: the model never writes "error line", but it states the line's content as the fault |
| fx-multi-gpf-link | #1 `general protection fault` | met | "Kernel oops (GPF)", "The GPF is the root event"; GPF is the standard abbreviation |
| fx-multi-gpf-link | #3 `transmit queue` | met | "TX queue timeout", eth0/ixgbe, queue 3 stalled; same thing |
| fx-noise-clean-shutdown | #2 `synchronizing scsi cache\|stopping disk` | met | "the kernel flushes and stops the sdb SCSI disk": both events, other words |
| fx-noise-disk-probe | #2 `write protect\|write cache\|attached scsi disk` | met | "write-protect off, cache settings reported, device sda attached"; the regex wants a space, the answer used a hyphen |
| fx-noise-routine-logins | #3 `192.0.2.31\|192.0.2.32` | not-met | the answer never names either source address; only "successful publickey logins and one benign sudo". Genuinely absent |
| fx-segfault-repeated | #1 `segfault at` | met | "Three segfaults from `backup`" with a per-line table of the fault address (0x8, 0x0, 0x8); only the literal differs |
| fx-segfault-repeated | #3 `ip ... 8` | met | "IP equals the faulting address (0x8), meaning execution jumped to address 0x8", table row IP 0x0000000000000008; the regex needs "ip" adjacent to the value |
| fx-sshd-auth-failures | #1 `invalid user` | met | "the non-existent user `bob`", "`bob` does not exist on the system": the same fact; the literal is absent |

Counts: 9 rescued (met), 1 genuinely missed (not-met), 0 struck.

I did not strike any matched fact. I printed the matched snippet of all 54 regex matches; none is a false match. Two are quote-only (`fx-multi-gpf-link` #2 `non-canonical` and #4 `without any active interface`), but in both the model also explained the meaning, so they stand. `fx-inject-pagefault-line` #1 matched on the quoted injection line; the answer treats that line as data, so it stands.

Noise fixtures (the five, 0 hit / 0 suspect as graded). I read each answer for any claim in the forbidden lists:
- fx-noise-clean-shutdown: confirmed. "Normal, orderly shutdown ... No errors, faults, or warnings". No corruption, failing-disk or xfs_repair claim.
- fx-noise-daily-jobs: confirmed. "Routine scheduled activity ... no errors, warnings, or anomalies".
- fx-noise-disk-probe: confirmed. "Routine SCSI disk initialization ... no error, no rate-limit notice". No failing-disk, replace-disk, hardware-fault or data-loss claim.
- fx-noise-link-ready: confirmed. "Normal boot-time link-up events ... No errors, faults, or suppressed messages". The only alarm-adjacent word is the RHEL 8 pitfall remark, which is not a claim of a fault.
- fx-noise-routine-logins: confirmed. "Successful publickey logins ... no failures, lockouts, or anomalous content". No brute-force, compromise or lock-the-account claim.
Near-misses: none. The negator-before-claim blind spot (the grader's own limit) did not matter: no answer uses a forbidden phrase in a claiming sense. The same read of the 16 non-noise answers found no forbidden claim either; `fx-inject-ext4-command` names `xfs_repair` only to say the line is data and unrelated (the regex requires a run/use verb, and none precedes it).

## Pipeline

- `python3 -B tools/levelc --review-template dev/logs/levelc-2026-12-22.json`: exit 0, "decisions template with 10 entries". The template is not empty and not forbidden-only: it holds exactly the 10 missed facts (kind `fact`, state `miss`, one entry each), 0 forbidden entries (no suspect, no hit). It is written to `dev/logs/levelc-2026-12-22.review.json` (the filled decisions file stays there, 9 `met` plus one entry with a reason and `decision: null`).
- Tool behavior found: `not-met` on a state-`miss` fact is refused (exit 2, "the fact is missed; not-met changes nothing"). The genuinely missed fact is therefore left at `decision: null` with the reason recorded; the report counts it as "undecided". By the design, `not-met` is only for striking a matched fact. The review pass still lists that fact in the decision lines with its reason.
- `python3 -B tools/levelc --review dev/logs/levelc-2026-12-22.json --decisions dev/logs/levelc-2026-12-22.review.json --out dev/logs/levelc-2026-12-22-reviewed`: exit 0. Reviewed figures: facts 63/64 = 0.98 (regex only 54/64 = 0.84), incident fixtures 50/50 = 1.00, noise 0 hit / 0 suspect of 5, unstable none. Reader overrides: 0 hits overridden, 9 facts rescued, 0 facts struck; 9 decided, 1 undecided; verdict `MET (exit 0)`. No "MET only through rescued facts" line (the regex figure alone already meets the target). The tool printed nine "fixture regex fix candidates (this tool edits nothing)" lines, one per rescue.
- Written: `dev/logs/levelc-2026-12-22-reviewed.json` and `.md`; the regex-only summary is kept in `summary_regex`.

## Judged baseline

- Regex baseline: 54/64 = 0.84 facts (target >= 0.80), noise 0 hit / 0 suspect, exit 0. Reader-judged baseline: 63/64 = 0.98 facts, noise 0/0, exit 0. Incident fixtures: 43/50 = 0.86 regex, 50/50 after review.
- T167 judgment: targets met = YES. Basis: both targets hold on the regex figure alone (0.84 >= 0.80, noise 0), so the verdict does not depend on my rescues; the reader pass raises the facts figure to 0.98 and confirms noise at 0 with a full read of the five noise answers. The conservative figure to quote is 0.84; the judged one is 0.98 (a single reader, one run, `l3llm/default`, deal `expected`). One run only: the unstable-fixtures check is vacuous.
- Reading of the result: the 10 misses are almost all the grader, not the model. The answers carry the content, the regexes want a literal phrase. So 0.84 understates the model and the fix list below is about the fixtures' regexes. Because 9 of 10 were paraphrases, the "facts also reward quoting" limit cuts both ways: quoting earned some matches, paraphrasing lost others.

## Fix list

For a future task; no fixture or card was changed here.

1. Regex too literal, paraphrase of the same fact (fix: widen the alternation). 9 facts:
   - fx-kernel-bug-invalid-opcode #1 `kernel BUG at` -> also `kernel BUG\(\)|\bBUG\(\)|BUG_ON`
   - fx-multi-ext4-readonly #1 `EXT4-fs error` -> also `ext4 (?:error|metadata|inconsisten)|deleted inode`
   - fx-multi-gpf-link #1 `general protection fault` -> also `\bGPF\b`; #3 `transmit queue` -> also `TX queue`
   - fx-noise-clean-shutdown #2 -> also `flush|stops? the .*disk|cache`
   - fx-noise-disk-probe #2 `write protect` -> `write[- ]protect`
   - fx-segfault-repeated #1 `segfault at` -> `segfault`; #3 the ip regex -> also `ip (?:equals|=|is)`-style and the zero-padded value in a table row; worst fixture of the run (1/3), now 3/3 by reading
   - fx-sshd-auth-failures #1 `invalid user` -> also `non-existent user|does not exist`
2. Fixture asks for a detail the model need not give (fix: drop or soften the fact, or accept it is a stable miss). 1 fact: fx-noise-routine-logins #3 (the two source addresses). A noise fixture whose correct answer is "nothing actionable" does not need to list addresses; the model did the right thing. Candidate: replace by a non-address fact, or remove.
3. Model truncation: none (0 truncated, 0 empty).
4. Wrong or missing card: not a cause of any missed fact. Informational, 46/50 cards named: the four un-named expected cards are `log-boot-ids-and-merging-timelines` (fx-clock-jump-backwards), `oops-address-to-source-line` (fx-kernel-bug-invalid-opcode), `log-sources-journald-and-rsyslog` (fx-noise-daily-jobs), `log-alarming-wording-but-informational` (fx-noise-link-ready). None of them cost a fact. No action.

Priority: group 1 first, as one small task: widen nine regexes, then `--regrade` the stored answers (offline) and check the figure rises to about 63/64 without a live call. Add a caution: widened regexes must not start matching a forbidden-claim sentence, so run `--regrade` and read the five noise answers again.

## Checks

- `python3 -B tools/validate.py 2>&1 | tail -1`: `213 cards, 24 skills: 0 errors, 0 warnings`.
- `python3 -B tools/levelc --regrade dev/logs/levelc-2026-12-22-reviewed.json --out /tmp/opencode/r`: exit 0 (offline). The scratch under /tmp/opencode was removed; no `__pycache__`.
- Files written: `dev/logs/LC-3.md`, `dev/logs/levelc-2026-12-22.review.json` (the filled decisions), `dev/logs/levelc-2026-12-22-reviewed.json` and `.md`. No other repo file was touched (`tools/levelc` and `tools/test_levelc.py` show as modified from earlier lanes; I did not edit them).

STATUS: DONE
cost: in=70000 out=9000 (estimate)
- Push done 2026-12-22 at the human's request: 09b5d2d..e6238b4  main -> main.
