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
updated: 2026-12-01
sources: [https://docs.kernel.org/admin-guide/kdump/kdump.html]
---

# Inspect files, mounts and network state in a vmcore

## Summary
A hang often leaves its cause in the VFS or the network stack, not the crashing stack. crash shows the open files, mounts, sockets and devices from the dump.

## Details
- `<PID>` is a task from `ps` or the blocked-task list.
- `files <PID>` prints the task's root and current directory, then each open descriptor with its path.
- `mount` lists the mounted filesystems; its TYPE column tells an nfs mount from a block filesystem.
- plain `net` lists the network devices and their IP addresses; `net -a` prints the ARP cache.
- `net -n <PID>` lists the network devices in that task's network namespace; `net -s <PID>` lists the sockets the task has open; `net -S <PID>` also dumps the socket structures, which show a socket's state.
- `dev` lists character and block device data; `dev -d` shows in-flight I/O per disk, which ties a hung I/O to a device; `dev -p` is the PCI list.
- if a task waits in a filesystem frame and `mount` shows that filesystem remote -> look at the network side before the disk.
- if `net -S <PID>` shows a socket the task waits on in a closing state -> the peer or the fabric went away.

## Commands

| Family | Command | Verified |
| - | - | - |
| all | `crash> files <PID>` | unverified |
| all | `crash> mount` | unverified |
| all | `crash> net` | unverified |
| all | `crash> net -a` | unverified |
| all | `crash> net -n <PID>` | unverified |
| all | `crash> net -s <PID>` | unverified |
| all | `crash> net -S <PID>` | unverified |
| all | `crash> dev` | unverified |
| all | `crash> dev -d` | unverified |
| all | `crash> dev -p` | unverified |

## Pitfalls
- `files` shows descriptors that existed at crash time; a file closed just before is not there.
- A mount that is present need not be healthy; correlate with the blocked stack.

## Related
- crash-blocked-task-forensics: the list that points at these tasks
- crash-triage-first-commands: the order of the session
