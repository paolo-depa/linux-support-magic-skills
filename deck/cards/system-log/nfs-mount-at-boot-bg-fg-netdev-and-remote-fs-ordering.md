---
id: nfs-mount-at-boot-bg-fg-netdev-and-remote-fs-ordering
title: Why an NFS fstab entry waits at boot with fg, bg and _netdev
topic: system-log
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [findmnt, systemctl]
artifacts: [live]
symptoms: [boot hangs on NFS mount, NFS mount fails at boot, remote-fs.target waits for NFS]
verified: unverified
risk: intrusive
updated: 2026-12-03
---

# Why an NFS fstab entry waits at boot with fg, bg and _netdev

## Summary
`fg` is the default, so a boot-time NFS entry can wait and fail. systemd orders network mount units against the network and remote-fs targets.

## Details
- `fg` is the default: `mount` exits with an error on timeout or failure (host nfs(5)).
- `bg` forks a child that keeps trying while the parent returns zero; systemd's fstab generator treats `bg` as a long mount timeout with retries plus `fg,nofail` (host nfs(5), systemd.mount(5)).
- A network mount unit is ordered after remote-fs-pre.target and network.target, after and wanting network-online.target, and before remote-fs.target, unless `nofail`, `x-systemd.wanted-by=` or `x-systemd.required-by=` is set; `_netdev` forces it when the type is not enough (host systemd.mount(5)).

## Commands

CONFIRM WITH HUMAN: editing `/etc/fstab` changes the next boot's mounts; `daemon-reload` rebuilds the generated units.

| Family | Command | Verified |
| - | - | - |
| all | `findmnt -t nfs,nfs4 -o TARGET,OPTIONS` | unverified |
| all | `systemctl list-dependencies --after remote-fs-pre.target` | unverified |
| all | `systemctl daemon-reload` | unverified |

## Pitfalls
- A bind mount does not copy userspace options such as `_netdev`; state them again (host mount(8)).
- `findmnt -t` matches type names exactly (host: `-t tmp` listed no tmpfs); list `nfs4` too.
- systemd.mount(5) here is 262.2; older systemd: not checked.

## Related
- fstab-nofail-and-device-timeout-against-emergency-mode: nofail and device timeout
- nfs-mount-options-in-effect-attribute-cache-lookupcache-and-nconnect: read the options the boot mount uses
