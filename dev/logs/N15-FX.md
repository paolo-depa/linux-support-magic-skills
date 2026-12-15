# N15-FX: correct two stale cache-coverage claims in the martian and TCP-memory cards

Lane N15-FX, tier M, batch N15. Card-fix worker. Input: dev/logs/N15-M.md
(verified evidence), dev/logs/N15-R.md (review note), dev/AUDIT.md,
dev/card-spec.md. Every claim written into a card below was re-grepped in
`dev/cache/kmsg-check/` before the edit; tags v4.18, v5.14, v5.15, v6.1, v6.4,
v6.8, v6.12. No network, no commit.

Files changed by this lane: the two cards, `dev/AUDIT.md`, this log, and the
generated `deck/index.jsonl` plus the two
`skills/network-drop-analysis/references/*.md` copies (build/export output).
No Commands row, symptom, title, id or Related line was touched; `verified:`
stays `unverified` on both cards.

## What the cache shows (re-checked here)

`net/ipv4/route.c`, all seven tags, `ip_handle_martian_source`:

| tag | line | statement |
| - | - | - |
| v4.18 | 1684 | `pr_warn("martian source %pI4 from %pI4, on dev %s\n",` |
| v5.14 | 1766 | same |
| v5.15 | 1762 | same |
| v6.1 | 1777 | same |
| v6.4 | 1775 | same |
| v6.8 | 1777 | same |
| v6.12 | 1754 | same |

- function body: `#ifdef CONFIG_IP_ROUTE_VERBOSE` then
  `if (IN_DEV_LOG_MARTIANS(in_dev) && net_ratelimit())` (v6.12 lines 1748-1749,
  v4.18 lines 1675-1676). That is the logging switch and the rate limit.
- caller at v6.12: the `martian_source:` label of `ip_route_input_slow` calls
  `ip_handle_martian_source` at line 2173 (v4.18 line 2111).
- `pr_fmt` in route.c: `"IPv4: "` at line 65 (v4.18) and line 61 (other tags).

`net/ipv4/fib_frontend.c`: `grep -n martian` gives no match at v4.18, v5.14,
v5.15; line 439 only at v6.1, v6.4, v6.8, v6.12, and it is the comment
`/* Within the same container, it is regarded as a martian source,`. The fast
path and the full check that the card's Details describe are in
`fib_validate_source` / `__fib_validate_source` (v6.12 lines 421 and 344, v4.18
lines 412 and 326); the `full_check:` label is v6.12 line 450.

`net/ipv4/tcp.c`, `tcp_check_oom` (v4.18 2304, v5.14 2693, v5.15 2690,
v6.1 2847, v6.4 2843, v6.8 2746, v6.12 3032):

| tag | orphan line | memory line |
| - | - | - |
| v4.18 | 2312 | 2314 |
| v5.14 | 2701 | 2703 |
| v5.15 | 2698 | 2700 |
| v6.1 | 2855 | 2857 |
| v6.4 | 2851 | 2853 |
| v6.8 | 2754 | 2756 |
| v6.12 | 3040 | 3042 |

Exact strings: `net_info_ratelimited("too many orphaned sockets\n");` and
`net_info_ratelimited("out of memory -- consider tuning tcp_mem\n");`.
`pr_fmt` in tcp.c is `#define pr_fmt(fmt) "TCP: " fmt` at line 248 (v4.18) and
line 244 (other tags), so the logged line is
`TCP: out of memory -- consider tuning tcp_mem`.

`include/net/tcp.h`, `grep -c tcp_out_of_memory` per tag: v4.18 1 (line 280),
v5.14 1 (283), v5.15 1 (283), v6.1 1 (287), v6.4 1 (287), v6.8 1 (297),
v6.12 0. Body (v6.8 lines 297-302): `sk->sk_wmem_queued > SOCK_MIN_SNDBUF &&
sk_memory_allocated(sk) > sk_prot_mem_limits(sk, 2)`.

## Card 1: deck/cards/kernel-log/martian-source-and-reverse-path-drops.md

Front matter: `updated: 2026-12-01` -> `updated: 2026-12-15`.

Line 20, Summary, old (verbatim):

> A martian source line reports a packet whose source address failed the kernel's source validation, so the packet is dropped. The validation is in `net/ipv4/fib_frontend.c`; the message text, its logging switch and the caller that logs it are not in the cached tree.

new (verbatim):

> A martian source line reports a packet whose source address failed the kernel's source validation, so the packet is dropped. The validation is in `net/ipv4/fib_frontend.c`; `ip_handle_martian_source` in `net/ipv4/route.c` formats the line.

Why: the first sentence is kept. The file attribution is now the verified one
(route.c formats the line) and the false "not in the cached tree" half is gone.
The function name is from the cache, not memory.

Line 29, Details, old (verbatim):

> - which of `conf/all` and the per-interface setting wins is not in the cached tree; read both, do not infer the rule.

KEPT UNCHANGED, because the claim is still true. `fib_validate_source` calls
`IN_DEV_RPFILTER(idev)` (v6.12 line 425, v4.18 line 416) and
`IN_DEV_ACCEPT_LOCAL(idev)`; `grep -n "conf/all\|IPV4_DEVCONF(" ` on the cached
route.c and fib_frontend.c finds no precedence code, and the macros are defined
in `include/linux/inetdevice.h`, which both files `#include` and which is not
under `dev/cache/kmsg-check/` (`find -name inetdevice.h` -> nothing). The rule
is therefore still outside the cached tree; no change, nothing inferred.

Line 40, Pitfalls, old (verbatim):

> - no cached file formats the `martian source` line; the words appear only in a comment of `fib_frontend.c` at v6.1 and later, so the text is unverified.

new (verbatim):

> - the `martian source` line is formatted in `net/ipv4/route.c` at all seven tags from v4.18 to v6.12 with the same wording; `fib_frontend.c` names it only in a comment at v6.1 and later.

Why: the "no cached file formats it" half was false; the fib_frontend.c
comment note is kept, reworded so it is no longer presented as the only
occurrence. The "same wording at all seven tags" is the drift result from the
table above.

## Card 2: deck/cards/kernel-log/nf-conntrack-table-full-and-tcp-memory-lines.md

Front matter: `updated: 2026-12-01` -> `updated: 2026-12-15`.

Line 20, Summary, clause old (verbatim):

> TCP socket memory limits are a separate event; the line for them is not in the cached tree (unverified).

new (verbatim):

> TCP socket memory limits are a separate event; their line is formatted in `tcp_check_oom` in `net/ipv4/tcp.c`.

Why: the clause only, as asked; the nf_conntrack half of the line is untouched.

Line 27, Details, old (verbatim):

> - `tcp_out_of_memory()` in `include/net/tcp.h` tests write memory above `SOCK_MIN_SNDBUF` and charged memory above the protocol limit (index 2); present at v4.18 to v6.8, not found at v6.12; the message it feeds is not cached.

new (verbatim):

> - `tcp_out_of_memory()` in `include/net/tcp.h` tests write memory above `SOCK_MIN_SNDBUF` and charged memory above the protocol limit (index 2); present at v4.18 to v6.8, absent at v6.12; the line it feeds is formatted in `net/ipv4/tcp.c`.

Why: the presence claim was checked per tag and HOLDS (grep counts 1,1,1,1,1,1,0
in tag order), so it stays; "not found" became "absent" for wording only, the
meaning is the same. "the message it feeds is not cached" was false and is
replaced by the file that formats it. The test body was re-read at v4.18
(include/net/tcp.h lines 280-285) and v6.8 (297-302) and matches the card.

Line 28, Pitfalls, old (verbatim):

> - no cached file formats `TCP: out of memory`: unverified; read socket memory with `ss -m -t` (`-m` shows socket memory usage).

new (verbatim):

> - `TCP: out of memory -- consider tuning tcp_mem` is formatted in `tcp_check_oom` in `net/ipv4/tcp.c`; read socket memory with `ss -m -t` (`-m` shows socket memory usage).

Why: the first clause was false. The quoted string is the grepped source
literal plus the `TCP: ` pr_fmt prefix; the ss advice is kept.

Size note: both cards now sit close to the 700-token ceiling (martian 2445
bytes, nf-conntrack 2448 bytes, validator estimate 699 and 700). The rewrites
were trimmed to fit; nothing else was cut to make room.

## dev/AUDIT.md

Appended `## N15 D3 fetch: cache-coverage corrections (2026-12-15)`: one
intro line and a table `| Old claim | Finding | Source |` with seven rows:

1. martian Summary old text -> validation in fib_frontend.c, line formatted by
   `ip_handle_martian_source` in route.c; source route.c line per tag.
2. martian Details `conf/all` line -> no change, claim still holds; the macros
   are called but not defined in the cached files, `linux/inetdevice.h` not
   cached.
3. martian Pitfalls old text -> formatted in route.c at all seven tags, same
   wording; fib_frontend.c line 439 comment at v6.1+.
4. nf-conntrack Summary clause -> line formatted in `tcp_check_oom` in tcp.c;
   source line per tag.
5. nf-conntrack Details -> presence claim holds (counts 1x6, 0 at v6.12); the
   message claim was wrong.
6. nf-conntrack Pitfalls -> exact `net_info_ratelimited` string in tcp.c, with
   the `TCP: ` pr_fmt prefix.
7. boundary row as specified: AUDIT line 21 last sentence -> re-run in N15,
   v5.1 line 647 old wording, v5.2 line 635 new wording, confirmed; source
   dev/cache/kmsg-check/v5.1 and /v5.2 arch/x86/mm/fault.c (N15-M, N15-B).
   Re-grepped here:
   `v5.1/arch/x86/mm/fault.c:647: pr_alert("BUG: unable to handle kernel %s at %px\n",`
   and
   `v5.2/arch/x86/mm/fault.c:635: pr_alert("BUG: unable to handle page fault for address: %px\n",`.

## Build, export, validate

Run in this order from the repository root:

- `python3 -B tools/build.py` -> `20 skills, 183 references: 2 written, 0
  removed`
- `python3 -B tools/export.py` -> `wrote 212 records to deck/index.jsonl`
- `python3 -B tools/validate.py` -> `212 cards, 20 skills, 0 errors, 2
  warnings` (the two pre-existing CONFIRM WITH HUMAN heuristics on
  kernel-module-identity-vermagic-modinfo-and-module-symvers and
  stuck-process-first-split-by-state-letter-and-syscall).

Earlier intermediate runs hit the 700-token hard limit (747 and 743) on the
first, longer wording; the final wording above is what validates at 0 errors.

`git status --short`: modified are the two cards, `deck/index.jsonl`,
`dev/AUDIT.md`, the two skill reference copies, and (from lane N15-M, not this
lane) `tools/kmsg-check/sources.txt` and `tools/test_kmsg.py`. Untracked:
this log and the N15 lane logs/report files. Nothing outside the may-change set
was modified; no temporary file was created.

STATUS: DONE
cost: in=42000 out=6000 (estimate)
