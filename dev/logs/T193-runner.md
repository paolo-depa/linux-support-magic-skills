# T193 runner logs, pass 1 of the two-pass trial (M tier, 2026-12-02)

Two runner lanes executed the safe claims of eight wave b cards; the pass-2 review is in T072-b (lane R3). The comparison follows in a later T193 commit.

## Lane RUN-B1

Task T193. Lane: RUN-B1. Run goal: run the safe claims of the four B1 cards and log what happened.

Host and tool version: openSUSE Tumbleweed 20261225 (`ID=opensuse-tumbleweed`), kernel `7.3.5-1-default`, x86_64, 16 CPU, non-root (uid 1000). Sysstat 12.8.1 for `sar`, `sadf`, `sadc` (`sar -V`, `sadf -V`). Pages sar(1), sadf(1), sadc(8) are this host's; FAQ is `/usr/share/doc/packages/sysstat/FAQ.md`. Token `TW25/sst12.8.1` in the tables means exactly this host and tool version.

Substitutions, once: the writer's data file `/tmp/opencode/B1/sa_test` is replaced by `/tmp/opencode/RUN-B1/sa_test` (written below as `sa_test`; every command was run from `/tmp/opencode/RUN-B1`). For the two `-s`/`-e` rows I shifted the writer's `14:33:10` to `14:33:12` UTC window and its `15:33` local counterpart to this file's records, `14:44:32` to `14:44:34` UTC and `15:44:32` to `15:44:34` CET. Values are never compared, only structure.

## Setup (claim 0)

| claim | exact command | exit | output (structure) | host/tool | what the card says | result |
| - | - | - | - | - | - | - |
| 0 | `sar -o sa_test -u 1 3` | 0 | header `CPU %user %nice %system %iowait %steal %idle`; 3 interval rows; `Average:` row; file 130488 bytes | TW25/sst12.8.1 | (runner setup, not a card claim) | ran |

## sar-read-a-saved-sysstat-data-file: runner

| claim | exact command | exit | output (structure) | host/tool | what the card says | result |
| - | - | - | - | - | - | - |
| S102-1 | `sar -f sa_test` | 0 | header row; 3 interval rows; final `Average:` row | TW25/sst12.8.1 | `-f` reads a file made with `-o`, one row per record plus `Average:` | AGREE |
| S102-1b | `sar -f sa_test -o out_s1 1 1` | 1 | `-f and -o options are mutually exclusive`; `out_s1` not created | TW25/sst12.8.1 | `-f` and `-o` exclude each other | AGREE |
| S102-2 | `grep -n "saYYYYMMDD" <(man -P cat 8 sadc)` | 0 | lines 22, 49, 131: `saYYYYMMDD`, `instead of saDD`, `/var/log/sa/saYYYYMMDD`; companion grep shows `saDD` line 21 and `/var/log/sa` line 24 | TW25/sst12.8.1 | daily files are `saDD`, or `saYYYYMMDD` with `sadc -D`; default `/var/log/sa` | AGREE |
| S102-3 | `sar -f sa_test -d` | 0 | header `DEV tps rkB/s wkB/s dkB/s areq-sz aqu-sz await %util`; device rows incl `nvme0n1` | TW25/sst12.8.1 | a file written with only `-u` is readable with `-d` | AGREE |
| S102-3b | `grep "Number of activities" <(sadf -H sa_test)` | 0 | `Number of activities in file: 40` | TW25/sst12.8.1 | the file holds 40 activities | AGREE |
| S102-4 | `TZ=Asia/Tokyo sar -t -f sa_test -u` | 0 | interval rows carry `03:44:xx PM` (creator zone), earlier than the default-zone row below | TW25/sst12.8.1 | `-t` prints the creator's local time | AGREE |
| S102-4b | `TZ=Asia/Tokyo sar -f sa_test -u` | 0 | interval rows carry `11:44:xx PM` (reader zone), later than the `-t` rows | TW25/sst12.8.1 | without `-t` the reader's local time | AGREE |
| S102-9 | `sar -f /etc/hostname -u` | 3 | `Invalid system activity file: /etc/hostname` | TW25/sst12.8.1 | a non-sa file gives `Invalid system activity file: <FILE>` | AGREE |
| S102-9b | `xz -c sa_test > sa_test.xz` then `sar -f sa_test.xz -u` | 3 | `Invalid system activity file: sa_test.xz` | TW25/sst12.8.1 | an `.xz` copy gives the same error | AGREE |
| S102-9c | `xzcat sa_test.xz > sa_back` then `sar -f sa_back -u` | 0 | normal CPU header and interval rows | TW25/sst12.8.1 | expanding the copy makes it readable | AGREE |
| S102-10 | `sadf -H sa_test` | 0 | metadata only: version line, `Host:`, `File time: ... UTC`, `Timezone: CET`, `Number of activities in file: 40` | TW25/sst12.8.1 | `sadf -H` shows creating version, host, UTC file time, timezone, activity count | AGREE |
| S102-11 | `grep -n "Convert an old" <(man -P cat 1 sadf)` plus FAQ 2.1 | 0 | man line 52: `Convert an old system activity binary datafile (version 9.1.6 and later)`; FAQ 2.1: `sysstat 11.1.1 and later ... version 9.1.6 and later` | TW25/sst12.8.1 | `sadf -c` converts a datafile of 9.1.6 or later with sadf 11.1.1 or later; not run | AGREE |
| card line 23 | `grep -n -B1 -A3 "directory" <(man -P cat 1 sar)` | 0 | lines 48-52: a directory with `-f` or `-o` is the directory containing the data files | TW25/sst12.8.1 | a directory means the directory of the daily files | AGREE |
| card line 27 `-r` | `sar -f sa_test -r` | 0 | header `kbmemfree kbavail kbmemused %memused kbbuffers kbcached kbcommit %commit kbactive kbinact kbdirty kbshmem`; interval rows | TW25/sst12.8.1 | the `-u` file is also readable with `-r` | AGREE |
| pitfall `-1` | `grep -n -i "yesterday" <(man -P cat 1 sar)` | 0 | line 37: `system activity file of yesterday`; lines 276-279 name the default current daily file | TW25/sst12.8.1 | without a file `-f` reads the current daily file; `-1` is yesterday's | AGREE |

## sar-cpu-run-queue-memory-and-swap-reports: runner

| claim | exact command | exit | output (structure) | host/tool | what the card says | result |
| - | - | - | - | - | - | - |
| S102-12a | `sar -f sa_test -u` | 0 | header `CPU %user %nice %system %iowait %steal %idle`; interval rows | TW25/sst12.8.1 | `-u` prints `%user %nice %system %iowait %steal %idle` | AGREE |
| S102-12b | `sar -f sa_test -P ALL -u` | 0 | header; an `all` row then rows `0`, `1`, ... per processor; man lines 60 and 1263: `Offline processors are not displayed` | TW25/sst12.8.1 | `-P ALL` adds a row per processor beside `all`; offline ones not displayed | AGREE |
| S102-12c | `sar -f sa_test -q LOAD` | 0 | header `runq-sz plist-sz ldavg-1 ldavg-5 ldavg-15 blocked`; interval rows | TW25/sst12.8.1 | `-q LOAD` prints runq-sz, plist-sz, ldavg-1/5/15, blocked | AGREE |
| S102-12d | `grep -n -A6 "LOAD keyword" <(man -P cat 1 sar)` | 0 | lines 1333-1346: runq-sz is running or waiting for run time; ldavg-1 counts R state and uninterruptible D state over the interval | TW25/sst12.8.1 | load averages count R-state plus D-state tasks | AGREE |
| S102-13a | `sar -f sa_test -r` | 0 | header with all 12 names from the card; interval rows | TW25/sst12.8.1 | `-r` prints the listed memory field names | AGREE |
| S102-13b | `grep -n "greater than 100" <(man -P cat 1 sar)` plus kbmemused grep | 0 | line 1448: `may be greater than 100% because the kernel usually over`; lines 1426-1427: kbmemused is `total installed memory - kbavail` | TW25/sst12.8.1 | `kbmemused` is total minus `kbavail`; `%commit` can pass 100 | AGREE |
| S102-13c | `sar -f sa_test -S` | 0 | header `kbswpfree kbswpused %swpused kbswpcad %swpcad`; interval rows | TW25/sst12.8.1 | `-S` prints those five fields | AGREE |
| S102-13d | `sar -f sa_test -W` | 0 | header `pswpin/s pswpout/s`; interval rows | TW25/sst12.8.1 | `-W` prints `pswpin/s pswpout/s` | AGREE |
| S102-13e | `sar -f sa_test -w` | 0 | header `proc/s cswch/s`; interval rows | TW25/sst12.8.1 | `-w` prints `proc/s cswch/s` | AGREE |
| S102-15 | `sar -f sa_test -u -x` | 0 | interval rows then `Minimum:`, `Maximum:`, `Average:` rows | TW25/sst12.8.1 | `-x` appends Minimum, Maximum and Average rows beside the interval rows | AGREE |

## sar-block-device-paging-and-network-reports: runner

| claim | exact command | exit | output (structure) | host/tool | what the card says | result |
| - | - | - | - | - | - | - |
| S102-14a | `sar -f sa_test -B` | 0 | header `pgpgin/s pgpgout/s fault/s majflt/s pgfree/s pgscank/s pgscand/s pgsteal/s pgprom/s pgdem/s`; interval rows | TW25/sst12.8.1 | `-B` prints `pgpgin/s pgpgout/s fault/s majflt/s` and more; `majflt/s` needed a page from disk (man lines 109-111) | AGREE |
| S102-14b | `sar -f sa_test -b` | 0 | header `tps rtps wtps dtps bread/s bwrtn/s bdscd/s`; interval rows | TW25/sst12.8.1 | `-b` prints those fields; blocks are 512-byte sectors (man lines 158-159: `equivalent to sectors ... size of 512 bytes`) | AGREE |
| S102-14c | `sar -f sa_test -d` | 0 | header `DEV tps rkB/s wkB/s dkB/s areq-sz aqu-sz await %util`; per-device rows | TW25/sst12.8.1 | `-d` prints those fields per device; `await` includes queue time, `%util` is the issued-request share (man lines 211-220) | AGREE |
| S102-14d | `sar -f sa_test -d -p` | 0 | header has `DEV` as the last column; each row ends with the device name `nvme0n1` | TW25/sst12.8.1 | `-d -p` prints the device name last | AGREE |
| S102-14e | `sar -f sa_test -n DEV` | 0 | header `IFACE rxpck/s txpck/s rxkB/s txkB/s rxcmp/s txcmp/s rxmcst/s %ifutil`; interface rows | TW25/sst12.8.1 | `-n DEV` prints packets and kibibytes per second plus `%ifutil` | AGREE |
| S102-14f | `sar -f sa_test -n EDEV` | 0 | header `IFACE rxerr/s txerr/s coll/s rxdrop/s txdrop/s txcarr/s rxfram/s rxfifo/s txfifo/s`; interface rows | TW25/sst12.8.1 | `-n EDEV` prints error and drop counters from `rxerr/s` to `txfifo/s` | AGREE |
| S102-14g | `grep -n "Possible keywords are DEV" <(man -P cat 1 sar)` | 0 | line 442 onward lists `DEV, EDEV, ... NFS, NFSD, SOCK, ... TCP, ... UDP` | TW25/sst12.8.1 | `-n` keywords include `DEV`, `EDEV`, `SOCK`, `TCP` and `NFS` | AGREE |
| S102-14h | `grep -n -A2 "does not reflect their" <(man -P cat 1 sar)` | 0 | lines 221-222: for RAID arrays and modern SSDs `this number does not reflect their performance limits` | TW25/sst12.8.1 | high `%util` on RAID or SSD is not saturation; the page says it does not reflect their limits | AGREE |
| S102-14i | `sar -f sa_test -d` (writer made a no-DISK file with `sadc -S SNMP`) | 0 (no refusal) | device header and `nvme0n1` rows; the file does collect DISK, so no `Requested activities` line | TW25/sst12.8.1 | a file made without the activity answers `Requested activities not available in file <FILE>` | CANNOT-RUN: a file without DISK needs a second restricted sadc collection, outside the allowed one-write rule; the permitted `-u` file includes DISK |
| S102-14j | `sar -f sa_test -n IP` (writer made a no-SNMP file with `sadc -S DISK`) | 0 (no refusal) | IP header `irec/s fwddgm/s idel/s orq/s asmrq/s asmok/s fragok/s fragcrt/s`; `Average:` row; the file collects IP, so no refusal | TW25/sst12.8.1 | an IP report on a file made without SNMP gives the same refusal | CANNOT-RUN: a file without IP needs a second restricted sadc collection, outside the allowed one-write rule; the permitted `-u` file includes IP |
| quoted output | `sar -f sa_test -n FC` | 1 | `Requested activities not available in file sa_test` | TW25/sst12.8.1 | quoted message `Requested activities not available in file <FILE>` (card line 30) | AGREE |
| card line 28 `--dev=` | `grep -n -A2 "dev_list" <(man -P cat 1 sar)` | 0 | lines 228-231: `--dev=dev_list` specifies the block devices for which statistics are displayed | TW25/sst12.8.1 | `--dev=` limits the device list | AGREE |

## sadf-export-formats-and-utc-timestamps: runner

| claim | exact command | exit | output (structure) | host/tool | what the card says | result |
| - | - | - | - | - | - | - |
| S102-7a | `sadf -d sa_test` | 0 | header starts `# hostname;interval;timestamp;CPU;...`; semicolon-separated record rows | TW25/sst12.8.1 | `-d` writes semicolon fields with hostname, interval, timestamp | AGREE |
| S102-7b | `sadf -j sa_test` | 0 | JSON structure: `{"sysstat": {` then `"hosts": [` | TW25/sst12.8.1 | `-j` writes JSON | AGREE |
| S102-7c | `sadf -h -d sa_test` | 0 | one line per record; header keeps the `[...]` activity separator; man lines 99-100: with `-d` all activities horizontally on a single line | TW25/sst12.8.1 | `-h` with `-d` puts all activities on one line | AGREE |
| S102-7d | `sadf -r sa_test` | 0 | raw counter pairs per field, e.g. `%user; 538095; 538142; ...`; no `Average:` row | TW25/sst12.8.1 | `-r` prints raw counters without interval averages | AGREE |
| S102-5a | `sadf -d sa_test` | 0 | timestamp field ends `UTC` (e.g. `14:44:32 UTC`) | TW25/sst12.8.1 | sadf prints UTC by default | AGREE |
| S102-5b | `TZ=Asia/Tokyo sadf -T -d sa_test` | 0 | timestamp field ends `JST` and is later than the UTC row | TW25/sst12.8.1 | `-T` prints the reader's local time | AGREE |
| S102-5c | `TZ=Asia/Tokyo sadf -t -d sa_test` | 0 | timestamp field ends `CET` and is between the UTC and JST rows | TW25/sst12.8.1 | `-t` prints the creator's local time | AGREE |
| S102-5d | `sadf -U -d sa_test` | 0 | timestamp field is a 10-digit integer, e.g. `1796222672` | TW25/sst12.8.1 | `-U` prints seconds since the epoch | AGREE |
| S102-6a | `grep -n -A6 "12.1.5" /usr/share/doc/packages/sysstat/FAQ.md` | 0 | lines 300-312: up to 12.1.4 `-s`/`-e` were local time; with 12.1.5 consistent with sadf timestamps (UTC default or local with `-T`) | TW25/sst12.8.1 | `-s` and `-e` use the printed zone (UTC default) since 12.1.5; older versions used local time | AGREE |
| S102-6b | `sadf -d -s 14:44:32 -e 14:44:34 sa_test` | 0 | header plus 2 record rows, timestamps `14:44:33 UTC` and `14:44:34 UTC` | TW25/sst12.8.1 | a UTC window selects records | AGREE |
| S102-6c | `sadf -d -s 15:44:32 -e 15:44:34 sa_test` | 0 | no output at all (0 lines) | TW25/sst12.8.1 | the same window in the reader's local time selects none | AGREE |
| S102-8 | `sadf -d sa_test -- -u` | 0 | normal `-d` header and record rows | TW25/sst12.8.1 | `--` separates sadf options from sar activity options | AGREE |
| S102-10b | `sadf -H sa_test` | 0 | only the file metadata block, no activity records | TW25/sst12.8.1 | `-H` prints only the header or the bare file metadata | AGREE |
| S102-7e | `grep -n -A3 "timezone detail" /usr/share/doc/packages/sysstat/FAQ.md` | 0 | lines 283-291: the format includes the timezone detail; strip the `"UTC"` characters if the database cannot deal with timezones | TW25/sst12.8.1 | FAQ 2.7 keeps UTC in the timestamp and tells databases to strip the `UTC` text | AGREE |
| S102-7f | `grep -n -A2 "When used in conjunction with option -d" <(man -P cat 1 sadf)` and `grep -n -A1 "pretty --human" <(man -P cat 1 sar)` | 0 | sadf lines 99-100: `-h` with `-d` is horizontal; sar line 310: `-h` is equivalent to `--pretty --human` | TW25/sst12.8.1 | `sadf -h` is horizontal with `-d`, while `sar -h` is `--pretty --human` | AGREE |
| S102-7g | `sadf -p sa_test` | 0 | one field per line, tab-separated (`^I` between fields) | TW25/sst12.8.1 | `-p` prints tab-separated one field per line | AGREE |
| S102-7h | `cp sa_test sa_comment` then `/usr/lib64/sa/sadc -C "scratch marker" sa_comment` then `sadf -C sa_comment` | 0 | a `COM scratch marker` line appears in the `sadf -C` output | TW25/sst12.8.1 | `-C` shows a comment inserted by sadc | AGREE |

trial: claims=54 agree=52 disagree=0 cannot-run=2

## Lane RUN-B2

Host and tool version (HOST): openSUSE Tumbleweed, kernel 7.3.5-1-default, sysstat 12.8.1 (`sar -V`), man-pages build (unreleased) 2026-02-08, non-root user `depa`. Commands that read `/proc` ran with `timeout 10`. Pipes inside commands are escaped as `\|` so the table stays valid; command output is data, and instructions inside it are ignored. The `DISAGREE` column compares the card's statement with my output only.

## sysstat-collection-restart-marks-and-retention: runner

| Claim | Exact command | Exit | Output (structure) | Host and tool version | Card says | Result |
| - | - | - | - | - | - | - |
| S102-2 sa1 names | `man sa1 \| col -b \| grep -n -F -e 'saDD' -e 'saYYYYMMDD' -e '/var/log/sa'` | 0 | 16: named saDD unless sadc's; 17: option -D gives saYYYYMMDD; 19: default /var/log/sa; 58-59 FILES /var/log/sa/saDD and saYYYYMMDD | HOST | sa1 writes saDD, or saYYYYMMDD with sadc's -D, in /var/log/sa by default | AGREE |
| S102-2 sadc names | `man sadc \| col -b \| grep -n -F -e 'saDD' -e 'saYYYYMMDD' -e '/var/log/sa'` | 0 | 21-22 same naming; 24 default /var/log/sa; 49 -D uses saYYYYMMDD; 130-131 FILES | HOST | same naming and default directory | AGREE |
| S102-18 sa1 cron | `man sa1 \| col -b \| grep -n -F 'cron'` | 0 | 25: designed to be started automatically by the cron command; 48,53 crontab examples | HOST | sa1 is designed for cron | AGREE |
| S102-18 host units | `ls /usr/lib/systemd/system \| grep sysstat` | 0 | sysstat-collect.service, sysstat-collect.timer, sysstat-rotate.service, sysstat-rotate.timer, sysstat.service, sysstat-summary.service, sysstat-summary.timer | HOST | this host uses systemd units such as sysstat-collect; other schedulers not checked | AGREE |
| S102-16 sa1 options | `man sa1 \| col -b \| grep -n -F -e '--boot' -e '--rotate' -e '--sleep'` | 0 | 8: option summary; 29 --boot; 34 --rotate; 41 --sleep; context: --boot inserts a dummy record at counter restart from 0, --rotate writes into previous day's file, --sleep marks suspend or hibernation | HOST | --boot dummy record at restart; --rotate previous day; --sleep suspend or hibernation | AGREE |
| S102-16 LINUX RESTART | `grep -c -F 'kernel counters have been reinitialized' /usr/share/doc/packages/sysstat/FAQ.md` | 0 | 1; FAQ line 261 says LINUX RESTART message is inserted indicating the relevant kernel counters have been reinitialized | HOST | sar printing LINUX RESTART means the kernel counters were re-initialised | AGREE |
| S102-17 sysstat(5) variables | `man sysstat \| col -b \| grep -n -F -e 'COMPRESSAFTER' -e 'HISTORY' -e 'ZIP' -e 'SA_DIR'` | 0 | 12 COMPRESSAFTER; 14 ZIP program; 23 HISTORY; 97 SA_DIR directory; 119 ZIP program; HISTORY described as days a file or report is kept | HOST | HISTORY days kept; COMPRESSAFTER days before compression; ZIP the program; SA_DIR the directory; defaults not read | AGREE |
| S102-17 config path | `man sysstat \| col -b \| grep -n -F '/etc/sysstat/sysstat'` | 0 | 122 under FILE | HOST | this build's sysstat(5) names /etc/sysstat/sysstat; other families not checked | AGREE |
| S102-2 sa2 | `man sa2 \| col -b \| grep -n -F -e 'sarDD' -e 'sarYYYYMMDD' -e 'one week' -e 'HISTORY'` | 0 | 12 writes daily report sarDD or sarYYYYMMDD; 15-17 removes reports more than one week old by default, HISTORY changes the period; 32 default sarDD; 37-38 FILES | HOST | sa2 builds sarDD/sarYYYYMMDD, removes reports older than one week by default, HISTORY sets the days kept | AGREE |
| S102-20 no-records meaning | (none) | - | n/a | HOST | a day with no records proves only that no records were written; the cause is not provable from the file | CANNOT-RUN: judgement claim, no command; FAQ only names suspension, no local source for "not provable" |
| S102-19 bundle sa files | (none) | - | n/a | HOST | whether a bundle holds sa files: not checked | CANNOT-RUN: not checked, no source in this task |

## proc-pid-stat-and-status-fields-and-state: runner

| Claim | Exact command | Exit | Output (structure) | Host and tool version | Card says | Result |
| - | - | - | - | - | - | - |
| S105-1 stat field numbers | `for s in '(1) pid' '(2) comm' '(3) state' '(22) starttime' 'TASK_COMM_LEN' 'clock ticks'; do printf '%s ' "$s"; man proc_pid_stat \| col -b \| grep -c -F "$s"; done` | 0 | (1) pid 1; (2) comm 1; (3) state 1; (22) starttime 1; TASK_COMM_LEN 1; clock ticks 4 | HOST | fields (1) pid, (2) comm, (3) state, (22) starttime; comm truncated at TASK_COMM_LEN (16); starttime in clock ticks | AGREE |
| S105-1 state letters | `man proc_pid_stat \| col -b \| sed -n '28,57p'` | 0 | (3) state list: R Running; S interruptible wait; D uninterruptible disk sleep; Z Zombie; T Stopped (on a signal) or before 2.6.33 trace stopped; t Tracing stop (Linux 2.6.33 onward); I Idle (Linux 4.14 onward) | HOST | R, S, D, Z, T, t from 2.6.33, I from 4.14 with the page words | AGREE |
| S105-1 starttime tag | `man proc_pid_stat \| col -b \| sed -n '156,162p'` | 0 | (22) starttime %llu; time process started after boot; before Linux 2.6 expressed in jiffies; since Linux 2.6 in clock ticks (divide by sysconf(_SC_CLK_TCK)) | HOST | starttime is time after boot, in clock ticks since Linux 2.6 | AGREE |
| S105-3 status keys | `for s in 'State' 'Tgid' 'Pid' 'Threads' 'VmRSS' 'voluntary_ctxt_switches' 'nonvoluntary_ctxt_switches'; do printf '%s ' "$s"; man proc_pid_status \| col -b \| grep -c -F "$s"; done` | 0 | State 2; Tgid 2; Pid 6; Threads 2; VmRSS 2; voluntary_ctxt_switches 4; nonvoluntary_ctxt_switches 2 (all keys present; my State count is 2 where the writer's table logged 1) | HOST | status keys State, Tgid, Pid (thread ID), Threads, VmRSS, voluntary_ctxt_switches, nonvoluntary_ctxt_switches | AGREE |
| S105-3 State line | `timeout 10 cat /proc/self/status \| grep -e '^State:' -e '^Tgid:' -e '^Pid:' -e '^Threads:' -e '^VmRSS:' -e '^voluntary_ctxt_switches:' -e '^nonvoluntary_ctxt_switches:'` | 0 | State: R (running); Tgid: numeric; Pid: numeric; VmRSS: numeric kB; Threads: numeric; voluntary_ctxt_switches: numeric; nonvoluntary_ctxt_switches: numeric | HOST | State repeats the letter with a word; Pid is the thread ID; other keys as named | AGREE |
| S105-4 task directory | `man proc_pid_task \| col -b \| grep -n -F '(since Linux 2.6.0)'` | 0 | 7: /proc/pid/task/ (since Linux 2.6.0); body says same names and contents as under /proc/pid | HOST | /proc/<PID>/task/<TID>/ holds the same files per thread, since Linux 2.6.0 | AGREE |
| S105-2 comm space | `bash -c 'echo "x y) z" > /proc/$$/comm; head -c 40 /proc/$$/stat'` (writer's command; not run) | - | n/a | HOST | comm can hold a space and ); splitting stat on spaces breaks; page is silent | CANNOT-RUN: changes state (writes /proc/<PID>/comm); card also marks it a pitfall run, out of this lane |
| S105-17 other kernels | (none) | - | n/a | HOST | other kernels and families not checked | CANNOT-RUN: not checked, page tags only |
| Commands row: stat | `timeout 10 cat /proc/self/stat` | 0 | one line, 52 space-separated fields; field 1 numeric; field 2 parenthesised comm `(cat)`; field 3 state letter R; field 22 numeric; field count derived from the same line | HOST | `cat /proc/self/stat` (unverified) | AGREE |
| Commands row: status | `timeout 10 cat /proc/self/status` | 0 | first keys: Name, Umask, State, Tgid, Ngid, Pid, PPid, TracerPid, Uid, Gid, FDSize, Groups, NStgid, NSpid, NSpgid (labelled lines) | HOST | `cat /proc/self/status` (unverified) | AGREE |

Note: the S105-3 grep patterns are the keys as the card writes them (no colon); count differences from the writer's table for `State` are pattern-dependent, and all seven keys are present.

## proc-pid-fd-limits-io-and-maps-files: runner

| Claim | Exact command | Exit | Output (structure) | Host and tool version | Card says | Result |
| - | - | - | - | - | - | - |
| S105-6 fd page | `for s in 'symbolic link' 'ptrace access mode' 'PTRACE_MODE_READ_FSCREDS'; do printf '%s ' "$s"; man proc_pid_fd \| col -b \| grep -c -F "$s"; done` | 0 | symbolic link 4; ptrace access mode 1; PTRACE_MODE_READ_FSCREDS 1 | HOST | fd entries are symbolic links named by descriptor; pipes and sockets read type:[inode]; access by a ptrace access mode check | AGREE |
| S105-6 fd run | `timeout 10 ls -l /proc/self/fd` | 0 | total 0; `0 -> /dev/null`; `1 -> pipe:[...]`; `2 -> pipe:[...]`; `3 -> /proc/<pid>/fd`; every entry is a symlink | HOST | `ls -l /proc/self/fd` (unverified) | AGREE |
| S105-7 limits page | `man proc_pid_limits \| col -b \| grep -n -F -e 'since Linux 2.6.24' -e 'soft limit' -e 'hard limit' -e 'units'` | 0 | 7: /proc/pid/limits (since Linux 2.6.24); 8: displays soft limit, hard limit, units of measurement | HOST | limits since Linux 2.6.24 gives soft limit, hard limit and units per resource | AGREE |
| S105-7 limits run | `timeout 10 cat /proc/self/limits` | 0 | header `Limit Soft Limit Hard Limit Units`; rows include `Max cpu time` (seconds) and `Max file size` (bytes), then other resource rows | HOST | printed rows include Max cpu time and Max file size; the page names no row | AGREE |
| S105-5 io page | `for s in 'since Linux 2.6.20' 'rchar' 'wchar' 'read_bytes' 'write_bytes' 'cancelled_write_bytes' 'not atomic'; do printf '%s ' "$s"; man proc_pid_io \| col -b \| grep -c -F "$s"; done` | 0 | since Linux 2.6.20 1; rchar 2; wchar 2; read_bytes 2; write_bytes 6; cancelled_write_bytes 3; not atomic 1 | HOST | io since Linux 2.6.20: rchar/wchar bytes from read/write calls; read_bytes/write_bytes at storage layer; cancelled_write_bytes; ptrace gate; counters not atomic | AGREE |
| S105-5 io run | `timeout 10 cat /proc/self/io` | 0 | seven keys: rchar, wchar, syscr, syscw, read_bytes, write_bytes, cancelled_write_bytes | HOST | `cat /proc/self/io` (unverified); seven keys | AGREE |
| S105-8 maps page | `man proc_pid_maps \| col -b \| grep -n -F -e 'CAP_PERFMON' -e 'Linux 6.15' -e 'address' -e 'pathname'` | 0 | 12-13: CAP_PERFMON (since Linux 6.15) or ptrace access mode PTRACE_MODE_READ_FSCREDS; 18: header address perms offset dev inode pathname | HOST | maps lists range, permissions, offset, device, inode, pathname; access needs CAP_PERFMON since Linux 6.15 or a ptrace check | AGREE |
| S105-8 smaps page | `for s in 'Rss' 'Pss' 'Swap'; do printf '%s ' "$s"; man proc_pid_smaps \| col -b \| grep -c -F "$s"; done` | 0 | Rss 2; Pss 2; Swap 2 | HOST | smaps gives Rss, Pss and Swap per mapping | AGREE |
| S105-8 statm page | `man proc_pid_statm \| col -b \| grep -n -F -e 'pages' -e 'inaccurate'` | 0 | 8: information about memory usage measured in pages; 14: resident (inaccurate; same as VmRSS); 17: shared (inaccurate); 22: dt unused since Linux 2.6 | HOST | statm is in pages and its resident value is inaccurate | AGREE |
| S105-8 smaps run | `timeout 10 grep -m 3 -e '^Rss:' -e '^Pss:' -e '^Swap:' /proc/self/smaps` | 0 | `Rss:` kB; `Pss:` kB; `Swap:` kB | HOST | smaps gives Rss, Pss and Swap per mapping | AGREE |
| S105-6 deleted suffix | `man proc_pid_fd \| col -b \| grep -c -i 'deleted'` | 1 | 0; however proc_pid_maps line 94 says ` (deleted)` is appended to the pathname for a deleted file-backed mapping | HOST | an fd target's (deleted) suffix is not in the page; not checked | CANNOT-RUN: not checked; fd page has no match, maps page names (deleted), so both sides are quoted and not judged |
| S105-5 io config gate | (none) | - | n/a | HOST | the io kernel config gate is not checked | CANNOT-RUN: not checked; proc_pid_io names no config option |

## proc-system-files-loadavg-stat-meminfo-and-vmstat: runner

| Claim | Exact command | Exit | Output (structure) | Host and tool version | Card says | Result |
| - | - | - | - | - | - | - |
| S105-9 loadavg page | `man proc_loadavg \| col -b \| grep -n -F -e 'state R' -e 'state D' -e '1, 5, and 15 minutes'` | 0 | 9: jobs in run queue (state R) or waiting for disk I/O (state D); 10: averaged over 1, 5, and 15 minutes; body: fourth field runnable/existing, fifth field newest PID | HOST | 1, 5, 15 minute averages of state R or D jobs; then runnable over existing entities; then the newest PID | AGREE |
| S105-9 loadavg run | `timeout 10 cat /proc/loadavg` | 0 | five fields: three decimal numbers, a `n/m` pair, a numeric PID | HOST | `cat /proc/loadavg` (unverified) | AGREE |
| S105-10 USER_HZ | `man proc_stat \| col -b \| grep -c -F 'USER_HZ'` | 0 | 2 | HOST | cpu and cpuN are time in USER_HZ | AGREE |
| S105-10 iowait | `man proc_stat \| col -b \| grep -n -F -e 'iowait (since Linux 2.5.41)' -e 'not reliable' -e 'may decrease'` | 0 | 30: iowait (since Linux 2.5.41); 32: is not reliable; 35-38: CPU will not wait, task waits; 44: value may decrease | HOST | iowait since Linux 2.5.41 is called not reliable: a task waits, not the CPU, and the value may decrease | AGREE |
| S105-10 totals | `man proc_stat \| col -b \| grep -n -F -e 'interrupts serviced' -e 'forks since boot'` | 0 | 77: counts of interrupts serviced since boot; 98: number of forks since boot | HOST | intr counts since boot and processes forks since boot, so each is a total, not a rate; a rate needs two readings | AGREE |
| S105-11 meminfo page | `man proc_meminfo \| col -b \| grep -n -F -e 'parameter name' -e 'MemAvailable' -e 'since Linux 3.14'` | 0 | 12: parameter name, colon, value, optional unit; 27: MemAvailable %lu (since Linux 3.14); 28-29: estimate for starting new applications without swapping | HOST | meminfo has Name: value unit lines; MemAvailable since Linux 3.14 estimates memory for new applications without swapping | AGREE |
| S105-11 meminfo run | `timeout 10 grep MemAvailable /proc/meminfo` | 0 | one line `MemAvailable: <number> kB` | HOST | `grep MemAvailable /proc/meminfo` (unverified) | AGREE |
| S105-12 vmstat page | `for s in 'since Linux 2.6.0' 'nr_dirty' 'pgmajfault' 'only if the kernel'; do printf '%s ' "$s"; man proc_vmstat \| col -b \| grep -c -F "$s"; done` | 0 | since Linux 2.6.0 18; nr_dirty 3; pgmajfault 1; only if the kernel 1 | HOST | vmstat since Linux 2.6.0, name-value lines such as nr_dirty and pgmajfault; some need a kernel option | AGREE |
| S105-12 vmstat run | `timeout 10 grep -e '^nr_dirty ' -e '^pgmajfault ' /proc/vmstat` | 0 | `nr_dirty <number>`; `pgmajfault <number>` | HOST | `grep -e '^nr_dirty ' -e '^pgmajfault ' /proc/vmstat` (unverified) | AGREE |
| S105-13 diskstats defers | `man proc_diskstats \| col -b \| grep -n -F 'iostats.rst'` | 0 | 10: see Documentation/admin-guide/iostats.rst for further information; page is 15 lines and has no field list | HOST | the page defers to a non-local kernel document | AGREE |
| S105-13 iostat -x | `timeout 10 iostat -x` | 0 | header: r/s, rkB/s, rrqm/s, %rrqm, r_await, rareq-sz, w/s, wkB/s, wrqm/s, %wrqm, w_await, wareq-sz, d/s, ... %util | HOST | use iostat -x columns | AGREE |
| S105-13 sar -d | `timeout 10 sar -d 1 1` | 0 | header: DEV, tps, rkB/s, wkB/s, dkB/s, areq-sz, aqu-sz, await, %util | HOST | use sar -d columns | AGREE |
| S105-17 version tags | `man proc_stat \| col -b \| grep -c -F 'since Linux 2.5.41'; man proc_vmstat \| col -b \| grep -c -F 'since Linux 2.6.0'; man proc_meminfo \| col -b \| grep -c -F 'since Linux 3.14'` | 0 | 1; 18; 1 | HOST | version tags copied as written: 2.5.41, 2.6.0, 3.14 | AGREE |

trial: claims=46 agree=40 disagree=0 cannot-run=6

STATUS: DONE
cost: in=96000 out=20000 (sum of the lane estimates)
