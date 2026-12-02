# PI-4 kgrep helper

New read-only helper `tools/kgrep`, plus `tools/test_kgrep.py`. Standard library
only, no network code, never downloads. The default cache is the same directory
`tools/check-kmsg` fills (`dev/cache/kmsg-check`); tags are the cached tag
directories, listed in version order (`v6.4` before `v6.12`).

CLI as implemented:

```
tools/kgrep [--cache DIR] [--tags v4.18,v5.14,...] [-F | -E] [--lines] STRING KERNEL_PATH
```

- `STRING` is a fixed string by default (`-F`); `-E` treats it as a Python regex.
- One line per tag: `<tag> present <match count>` or `<tag> absent 0`, where
  `absent` means only that the file is not in the local cache for that tag.
  `--lines` adds the matching line numbers, first 5 per tag.
- Last line is a `summary:` line naming the tags with a hit, the tags without
  one and the tags where the file is absent, and saying a boundary between two
  cached tags is not provable from the output.
- Exit 0 when the search ran, 2 for a usage error or a missing cache. The cache
  is never created and nothing is fetched.

Tests: `python3 tools/test_kgrep.py` - 10 tests, OK.

Real run 1, `tools/kgrep 'Memory cgroup out of memory' mm/oom_kill.c` (exit 0):

```
v4.18 present 1
v5.14 present 1
v5.15 present 1
v6.1 present 1
v6.4 present 1
v6.8 present 1
v6.12 present 1
summary: hit at v4.18, v5.14, v5.15, v6.1, v6.4, v6.8, v6.12; no hit at no tag; absent at no tag; a boundary between two cached tags is not provable from this output
```

Real run 2, `tools/kgrep 'Fatal machine check' arch/x86/kernel/cpu/mce/core.c` (exit 0):

```
v4.18 absent 0
v5.14 present 3
v5.15 present 3
v6.1 present 3
v6.4 present 3
v6.8 present 3
v6.12 present 3
summary: hit at v5.14, v5.15, v6.1, v6.4, v6.8, v6.12; no hit at no tag; absent at v4.18; a boundary between two cached tags is not provable from this output
```

The first case confirms the string at all 7 cached tags. The second is absent at
the oldest tag only because `arch/x86/kernel/cpu/mce/core.c` is not cached there;
that absence proves nothing about v4.18 itself.

STATUS: DONE
cost: in=14000 out=5000 (estimate)
