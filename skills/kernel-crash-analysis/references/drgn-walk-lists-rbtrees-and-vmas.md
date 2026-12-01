---
id: drgn-walk-lists-rbtrees-and-vmas
title: Walk kernel lists, rbtrees and memory areas in drgn across kernel versions
topic: vmcore
type: pitfall
families: [all]
releases: [all]
arch: [x86_64]
tools: [drgn]
artifacts: [vmcore, vmlinux]
symptoms: [list_head has no member vm_next, mm has no member mmap, drgn list loop never ends, FaultError while walking list]
verified: unverified
risk: read-only
updated: 2026-12-01
sources: [https://drgn.readthedocs.io/en/latest/helpers.html]
---

# Walk kernel lists, rbtrees and memory areas in drgn across kernel versions

## Summary
drgn has one helper per kernel container: `list_for_each_entry` for `list_head`, `hlist_for_each_entry` for hash lists, `rbtree_inorder_for_each_entry` for red-black trees. Failures come from passing a structure instead of a pointer, a cached rbtree root, or a field that no longer exists.

## Details
- `<HEAD>` is the list head pointer; pass `.address_of_()` for a member such as `init_task.tasks`. The call takes entry type, head and member name: `list_for_each_entry("struct task_struct", <HEAD>, "tasks")`.
- if the root is `struct rb_root_cached` -> pass its `rb_root` member, also via `.address_of_()`.
- if a walk never ends or raises a fault error -> the list is corrupt; `validate_list(<HEAD>)` raises `ValidationError` naming the bad link. Unreadable memory gives `FaultError`.
- Up to Linux 6.0 a process keeps its memory areas in the list `mm.mmap`. From 6.1 they are in the maple tree `mm.mm_mt`.
- if `vm_next` fails on a 6.1 or newer dump -> use `for_each_vma(<TASK>.mm)`; `<TASK>` is a `struct task_struct *`.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `from drgn.helpers.linux.list import list_for_each_entry, validate_list` | unverified |
| all | `from drgn.helpers.linux.mm import for_each_vma` | unverified |
| all | `from drgn.helpers.linux.mapletree import mt_for_each` | unverified |
| all | `for lo, hi, v in mt_for_each(<TASK>.mm.mm_mt.address_of_()): print(hex(lo), hex(hi))` | unverified |

## Pitfalls
- An old packaged drgn may lack the maple-tree helpers (Debian 12: 0.0.22 with a 6.1 kernel); the release that added them: not checked.
- An enterprise kernel can carry the maple tree on an older base version number, or keep the old list on a newer one. Test the field on the dump, not on the version string.

## Related
- drgn-list-uninterruptible-tasks-in-vmcore: a complete session that uses these helpers
