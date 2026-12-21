# FU-4: FU pass-2 review (8 cards)

Reviewer: strongest tier, fresh session. Judged against `dev/card-spec.md`, AGENTS.md Truth and Safety, and the T068 findings. Checks are read-only: host man pages (proc_sys_kernel(5), sar(1), zypper(8), rpm(8)), `sar -V` (sysstat 12.8.1), `strings /usr/bin/sar`, and the caches `dev/cache/kmsg-check/*`, `dev/cache/e12-sources/G5`, `dev/cache/e13-sources/P` and `R`. This host has no ipmitool, nvme, sos, dpkg, dnf or apt.

## Verdicts

### sysrq-letters-that-crash-sync-remount-or-reboot: approved
- T068 findings: Summary now holds for all four session-ending letters (c, b, e, i); "seven tags" is replaced by the seven named versions; `tools: [echo]`. All three addressed.
- Checked: `drivers/tty/sysrq.c` at all seven cached versions (v4.18 to v6.12): `send_sig_all(SIGTERM)` and `SIGKILL` skip kernel threads and global init; `console_loglevel = CONSOLE_LOGLEVEL_DEBUG` appears twice in each (term and kill); `OOM request ignored. No task eligible` is present in each; the trigger write calls `__handle_sysrq(c, false)` (mask skipped); `CONFIG_VT` guards `k` and `r` in each; the `b` handler is `emergency_restart()` only. Mask bits match proc_sys_kernel(5) (dump 8, sync 16, remount 32, signals 64, boot 128, keyboard 4).
- Risk `disruptive`, one CONFIRM per letter ahead of the one row, tag `unverified`, Related ids exist.
- Defects left: none. tools/room 698 (unchanged).

### nfs-mountstats-rtt-versus-execution-time-per-operation: approved
- T068 findings: Summary is three sentences; the default-report claim now says per-operation sections for READ, WRITE and READ_PLUS; the `/proc/PID/mountstats` owner-only claim is demoted to "To verify (unverified)". All addressed.
- Checked: `nfsiostat.man` (default report READ, WRITE, READ_PLUS; avg RTT, exe and queue definitions; first report since mount), `mountstats.man` (`-f`, `-S`), `nfs-iostat.py` (per-op indexes queue 5, RTT 6, exe 7, errors 8), `mountstats.py` (backlog wait, RTT and execute time per op).
- Remark, no fix: the "To verify" bullet is an unusual form in Details but it is honest and stays inside the token limit. tools/room 673.

### sosreport-collect-low-impact-archive: approved
- T068 findings: front matter now omits sles and no row mentions sles (family mismatch gone); the `--estimate-only`, profile and `-n` advice is reworded to the one `sos report` row that exists. Addressed.
- Checked: row tags (`rpm -q`, `dpkg -s` man; sos rows unverified; card `verified: unverified`), `risk: intrusive` with CONFIRM lines for `sos report` and `sos clean` above the table, placeholders `<CASE>` and `<ARCHIVE>` defined in Details before use, Related ids exist (the supportconfig card is the SLES pointer). No sos tool or cache here, so sos flags stay unchecked, as the card says. tools/room 680.

### nvme-smart-log-critical-warning-bit-and-field-texts: fixed
- T068 findings: second command row for the pre-3.0 form, "below" removed, field-name difference noted. Addressed.
- Defects found and fixed (Pitfalls l.38 and l.40):
  - the first Pitfall stated a release split as fact ("3.0 and later use `log smart`") while saying the mapping was unchecked, and the sibling card says the first release with `log smart` is not checked; now it reports what the 3.2 man page says (`smart-log` was the form before 3.0, a deprecated alias in 3.x) and leaves the first release unchecked;
  - "the nvme 3.2 binary prints `available_spare` and `percentage_used`" overstated a `strings` check (output needs root, not run); now "contains the names ... (found with strings)".
- Checked: bit texts and field texts against `dev/cache/e13-sources/R/libnvme-types.h` (`struct nvme_smart_log` docs: current-state bits, Kelvins, available spare 0 to 100, threshold 101 to 255 reserved, percent used 100 and 254 rule, enum nvme_smart_crit texts); header field names against `P/nvme.h`; T075b rows NV-1 and NV-7 for the 3.2 alias and strings facts.
- Open: the release that introduced `nvme log smart` is not checked (nvme absent here). tools/room 669 before, 686 after. AUDIT entry added.

### debuginfo-package-per-family: fixed
- T068 findings: CONFIRM line moved out of Details and placed in front of the state-changing rows (addressed); "install vmlinux" symptom replaced by a searchable phrase (addressed); Summary no longer says only RHEL needs a repository, but no SLES enable step exists, so the gap is now disclosed in Pitfalls (fixed here); the AlmaLinux-only RHEL claim is kept with "(checked on AlmaLinux)" (accepted, already scoped).
- Defect fixed (Pitfalls l.47): the SLES pitfall only said SP7 and SLES 16 enablement was unchecked and implied SP6 was fine; now "SLES may need a Debuginfo repository enabled before the install row works (not checked for SP6, SP7 or SLES 16)".
- Checked: zypper(8) install syntax on this host. Documented capability form is `NAME=VERSION`; the card writes `kernel-default-debuginfo-<VERSION>` (name-version). The man page does not document that form; libzypp likely accepts it but I could not verify. Row stays `unverified`. Open: confirm or change to `kernel-default-debuginfo=<VERSION>` in a lab run. `rpm -q` and `dpkg -s` rows are `man` (checked in the T-run, man-check cache); the other rows `unverified`.
- Layout note: this is the only card whose CONFIRM lines sit between table rows (it breaks a rendered Markdown table into two blocks; the validator reads it correctly and raw text for the model is fine). See Deviations.
- tools/room 684 before, 698 after (2 spare).

### sar-block-device-paging-and-network-reports: fixed
- T068 findings: `artifacts` now `live` (addressed, valid enum); Summary has two sentences (addressed; spec asks two to three, accepted); one-host limit stated in Pitfalls (addressed).
- Defect fixed (Details l.24): the `-B` line presented `pgpgin/s pgpgout/s fault/s majflt/s` as the columns; sar(1) continues with pgfree/s, pgscank/s and more. Now "`-B` begins with ...".
- Checked against host sar(1) (sysstat 12.8.1): `-B`, `-b` (512-byte blocks, bdscd/s), `-d` (areq-sz, aqu-sz, await, %util text and the RAID/SSD caveat), `--dev=`, `-p, --pretty`, `-n` keywords and `%ifutil`, `-S DISK/XDISK/SNMP/IPV6` dependencies, `-o` saves everything; `strings /usr/bin/sar` holds `Requested activities not available in file %s`. The `-d -p` line is a run observation, not documentation, and stays labelled "printed".
- tools/room 690 before, 693 after. AUDIT entry added.

### ipmi-bmc-in-band-access-and-sel-read-first-pass: approved
- T068 findings: symptoms are user phrases; Details has four if-lines; Pitfalls source matches a `sources` key. All addressed by the FU-8 split.
- Checked against `dev/cache/e13-sources/P/ipmitool.1.in` and `ipmi.rst`: module roles, `/dev/ipmi0` and `/dev/ipmi/0`, `sdr elist` fields and the default full+compact types, `mc info` fields, `mc reset <warm|cold>`, `mc setenables`, `sdr fill` (clears the SDR repository), `-I open`, hotmod parameter. `risk: read-only` is consistent: the state changers appear only as a "state changes for the human" prohibition list in Pitfalls, not as rows. Related ids exist (including the new SEL card).
- tools/room 682. No `man` tags (ipmitool absent).

### ipmi-sel-read-triage-clock-and-clear: approved
- Checked against `ipmitool.1.in` (sel info, clear "cannot be undone", elist, `first`/`last <count>` with zero meaning all, `sel time get/set`, Pre-Init note, "can take a long time over the system interface") and `R/ipmitool-ipmi_sel.c` (info fields: version, entries, free space, percent used, last add and del time, overflow, supported cmds; `elist`, `last`, `clear`, `time get/set` dispatch).
- `risk: intrusive` is consistent with the two CONFIRM-guarded rows; both CONFIRM lines precede the table and name their command; `<COUNT>` and `<TIME>` are defined in Details before the table; six rows all `unverified`; Related ids all exist; tools/room 696. Symptoms are user phrases.
- Remark: `sel clear` destroys evidence irreversibly. `intrusive` fits the definition "changes state"; `disruptive` has no definition in the glossary and is used for service-affecting actions (reboot), so I kept `intrusive`. A human may raise it.
- Open: the format of `<TIME>` for `sel time set` is declared "not checked" (man says only `<time string>`). No ipmitool here to run it.

## Housekeeping
- `deck/eval/questions.jsonl` lines 335 and 336: `expect` changed from `ipmi-bmc-in-band-access-and-sel-read-first-pass` to `ipmi-sel-read-triage-clock-and-clear`; nothing else changed; every line still parses as JSON. Remark: line 336 also asks about `sdr elist`, which the in-band card holds; with k=3 both cards can be retrieved, but the task asked for a plain repoint, so only the SEL card is expected.
- `skills/hardware-memory-evidence/SKILL.md`: body 1011 to 994 tokens (validator estimate; `python3 -B tools/room` on the whole file prints 1164, front matter included). Edits, all hand-written parts:
  - intro l.10 shortened to "Read the evidence in order; separate a software cause from a hardware one." (the description already names the scope);
  - Workflow step 5 (l.18) now names `ipmi-sel-read-triage-clock-and-clear.md` and routes "SES pages, then BMC access and sensors, then the SEL; SEL clear or clock set is the human's"; the SEL read does route differently from in-band access, so step 5 was extended; "Done when all three are recorded";
  - Rules last line (l.47): the old line repeated the standard "unverified" rule and stated "two cards" and "kernel cards on cached base tags", which was no longer accurate; now "Some cards rest on upstream master text; say so.";
  - Gotchas last line (l.55): "BMC codes from memory" pointed at the in-band card, which no longer holds codes; replaced by "SEL clock read as event time: ipmi-sel-read-triage-clock-and-clear" (a trap the SEL card covers, no shared words with it).
  - `python3 -B tools/skeleton --check`: "19 skills, up to date", exit 0. The validator no longer warns about this skill (the two remaining warnings are the known CONFIRM heuristics in other cards).
- `dev/AUDIT.md`: new section "FU-4" with three narrowed claims (nvme, debuginfo, sar).
- Build and export not run (FU-5 owns them).

## Deviations judged
- sosreport sles-row deletion (FU-2): accepted. The row said only `n/a: not checked`, the card has no sles content, `families` and the rows now agree, and the Related line points SLES readers to the supportconfig card. AGENTS "all three families" applies to cards that declare all three.
- nvme pre-3.0 row with family `all` and the split in Pitfalls (FU-3): accepted. The split is by nvme-cli version, not distro release, and no release mapping is known, so a per-release row would be invented. Pitfalls now carries the evidence-based wording (see the nvme verdict).
- debuginfo install rows sharing one CONFIRM line (FU-3): accepted with a note. The impact text ("installs a multi-gigabyte debuginfo package") fits all three install rows that follow it, and the validator treats a line as covering the rows below it. The weaker point is the Markdown layout, since the lines sit between table rows. Not changed: moving them above the table would hide which rows are read-only, and one-line-per-row would cost tokens the card does not have (2 spare).
- SEL rows moving from Pitfalls to CONFIRM-guarded rows, SEL card `intrusive` (FU-8): accepted. The original card named `sel clear` and `sel time set` only as prose; a row with its CONFIRM line is the spec form, and the in-band card keeps `read-only` with prohibition-list text only. The FU-1 decision to leave ipmi unfixed and let FU-8 split the card is accepted (the split is the T068 fix).

STATUS: DONE
cost: in=230000 out=25000 (estimate)
