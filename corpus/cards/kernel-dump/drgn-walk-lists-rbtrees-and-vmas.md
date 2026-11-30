---
id: drgn-walk-lists-rbtrees-and-vmas
title: Walk kernel lists, rbtrees and memory areas in drgn across kernel versions
topic: kernel-dump
kind: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [drgn]
artifacts: [vmcore, vmlinux]
signals: [list_head has no member vm_next, mm has no member mmap, drgn list loop never ends, FaultError while walking list]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://drgn.readthedocs.io/en/latest/helpers.html]
---

# Walk kernel lists, rbtrees and memory areas in drgn across kernel versions

## Summary
drgn has one helper per kernel container: `list_for_each_entry` for `list_head`, `hlist_for_each_entry` for hash lists, `rbtree_inorder_for_each_entry` for red-black trees. Most failures come from three traps: a structure passed where a pointer is needed, a cached rbtree root, and a memory-area field that no longer exists.

## Details
- Arguments: entry type, container head, node member name, as in `list_for_each_entry("struct task_struct", <HEAD>, "tasks")`.
- `<HEAD>` must be a pointer. A member such as `init_task.tasks` is a structure, so pass `.address_of_()` of it.
- if the root has type `struct rb_root_cached` -> pass its `rb_root` member, also with `.address_of_()`.
- if a walk never ends or raises a fault error -> the list is corrupt; run `validate_list(<HEAD>)`, which reports the broken link.
- Up to Linux 6.0 a process keeps its memory areas in the list `mm.mmap`. From 6.1 they are in the maple tree `mm.mm_mt`.
- if code follows `vm_next` and fails on a 6.1 or newer dump -> switch to `for_each_vma(<MM>)`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `from drgn.helpers.linux.list import list_for_each_entry, validate_list` | unverified |
| all | `from drgn.helpers.linux.mm import for_each_vma` | unverified |
| all | `from drgn.helpers.linux.mapletree import mt_for_each` | unverified |
| all | `for v in for_each_vma(<TASK>.mm): print(hex(v.vm_start.value_()))` | unverified |
| all | `for a, b, e in mt_for_each(<TASK>.mm.mm_mt.address_of_()): print(hex(a), hex(b))` | unverified |

## Pitfalls
- An enterprise kernel can carry the maple tree on an older base version number, or keep the old list on a newer one. Test the field on the dump, not on the version string.

## Related
- drgn-list-uninterruptible-tasks-in-vmcore: a complete session that uses these helpers
