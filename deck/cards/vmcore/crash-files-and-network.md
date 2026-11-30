---
id: crash-files-and-network
title: Inspect files, mounts and network state in a vmcore
topic: vmcore
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [crash]
artifacts: [vmcore]
symptoms: [which files were open at the crash, mounts in the dump, sockets and network devices in the dump, which device backed this mount]
verified: unverified
risk: read-only
updated: 2026-11-30
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Inspect files, mounts and network state in a vmcore

## Summary
A hang often leaves its cause in the VFS or the network stack, not in the crashing stack. crash can list the open files of a task, the mounts the kernel had, and the sockets and devices that existed at crash time.

## Details
- `<PID>` is the task from `ps` or from the blocked-task list.
- `files <PID>` lists that task's open file descriptors and the path behind each one.
- `mount` lists the mounted filesystems the kernel knew about, which shows whether a network or SAN mount was present.
- `net -a` lists sockets in all states; `net -n <PID>` narrows to one task's sockets.
- `dev -p` lists block and character devices, which connects a hung I/O to a device name.
- if a task waits in a filesystem frame and `mount` shows that filesystem remote -> look at the network side before the disk.
- if a socket is in a closing state while a task waits on it -> the peer or the fabric disappeared.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> files <PID>` | unverified |
| all | `crash> mount` | unverified |
| all | `crash> net -a` | unverified |
| all | `crash> net -n <PID>` | unverified |
| all | `crash> dev -p` | unverified |

## Pitfalls
- `files` shows descriptors that existed at crash time; a file that was closed just before is not there.
- A mount that is present does not mean it was healthy; correlate with the blocked stack.

## Related
- crash-blocked-task-forensics: the list that points at these tasks
- crash-triage-first-commands: the order of the session
