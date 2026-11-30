# Audit log

Corrections to existing claims: old claim, new claim, source. The original twelve topic modules were discarded rather than audited (see `docs/adr/0002-runbooks-with-fixed-template.md`); spot checks before removal found these problems, recorded so they are not reintroduced:

| Old claim (discarded) | Finding | Source |
| - | - | - |
| drgn snippet read `task.state` | Field is `state` up to v5.13 and `__state` from v5.14; use `task_state_to_char()` to avoid the difference | include/linux/sched.h at tags v5.13 and v5.14; drgn helpers documentation |
| Xid 62 described as an NVLink internal failure | Meaning must be taken from NVIDIA's catalog, not memory | to verify when the GPU runbook is written |
| `nvidia-smi -pm 0` flushes InfoROM | Unsupported claim; omit unless a primary source confirms it | to verify when the GPU runbook is written |

Found by the research audit (T017) and checked against a primary source. The research files are not part of the deck, so the old claim is the research text.

| Old claim (research) | Finding | Source |
| - | - | - |
| Taint flag M is bit 5 (value 32) | M is bit 4 (value 16); bit 5 is B | docs.kernel.org/admin-guide/tainted-kernels.html |
| drgn `prog.task_iterator()` lists tasks | Not a drgn API; use `for_each_task(prog)` from `drgn.helpers.linux.pid` | drgn.readthedocs.io helpers |
| `/proc/net/softnet_stat` column 4 is cpu_collision | Columns 4 to 9 are always zero; received_rps is column 10, flow_limit_count column 11 | net/core/net-procfs.c |
| `xfs_metadump -o` makes an anonymized snapshot | `-o` disables obfuscation; only unmounted or read-only mounted filesystems are supported | xfs_metadump(8) |
| NFS `hard,intr` is the enterprise standard | `intr` is ignored since kernel 2.6.25 | nfs(5) |
| Process memory areas are always in `mm.mmap` | Replaced by the maple tree `mm.mm_mt` in v6.1 | include/linux/mm_types.h at tags v6.0 and v6.1 |
| Oops headline quoted as `BUG: unable to handle kernel paging request` everywhere | The wording depends on the base kernel: 4.18 renders `BUG: unable to handle kernel paging request at` with `paging request` as a run-time argument, 5.14 and later say `BUG: unable to handle page fault for address`. The card now says so in Pitfalls. | arch/x86/mm/fault.c at tags v4.18 and v5.14, found by `tools/check-kmsg` (`dev/logs/kmsg-check-2026-11-30.md`) |
