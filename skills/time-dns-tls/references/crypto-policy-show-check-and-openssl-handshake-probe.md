---
id: crypto-policy-show-check-and-openssl-handshake-probe
title: Crypto policy state and an openssl handshake probe
topic: time-dns-tls
type: howto
families: [all]
releases: [all]
arch: [x86_64]
tools: [update-crypto-policies, openssl]
artifacts: [kernel-log]
symptoms: [TLS handshake fails after policy, update-crypto-policies, openssl s_client showcerts]
verified: unverified
risk: disruptive
updated: 2026-12-02
---

# Crypto policy state and an openssl handshake probe

## Summary
A crypto policy sets default algorithms for the back-ends that follow it. `--show`, `--is-applied` and `--check` report state; `s_client -showcerts` is not a verification.

## Details
- `--show` prints the applied policy; `--is-applied` succeeds when the configured policy was applied; `--check` fails after a manual edit of a back-end file (update-crypto-policies(8)).
- `--set` overwrites `/etc/crypto-policies/config` and the tool writes the back-end files; restart apps to load it (update-crypto-policies(8)).
- `<HOST>`, `<PORT>`: the server to probe. `<PREVIOUS>`: the policy name `--show` printed before a change.
- `openssl s_client -connect <HOST>:<PORT>` connects; `-showcerts` prints what the server sent, not a verified chain (openssl-s_client(1)).
- `<PEM>` is a certificate file; `x509 -in <PEM> -noout -dates -subject` prints dates and subject (openssl-x509(1)).

## Commands

CONFIRM WITH HUMAN: `--set LEGACY` downgrades the policy for every back-end that follows it and allows TLS 1.0 and 1.1; record `--show` first, return with `--set <PREVIOUS>`.

| Family | Command | Verified |
| - | - | - |
| all | `update-crypto-policies --show` | unverified |
| all | `update-crypto-policies --is-applied` | unverified |
| all | `update-crypto-policies --check` | unverified |
| all | `update-crypto-policies --set LEGACY` | unverified |
| all | `update-crypto-policies --set <PREVIOUS>` | unverified |
| all | `openssl s_client -connect <HOST>:<PORT> -showcerts` | unverified |
| all | `openssl x509 -in <PEM> -noout -dates -subject` | unverified |

## Pitfalls
- Without `-verify_return_error` a verification error does not stop the connection (openssl-s_client(1)).
- Per-family presence: not checked.

## Related
- dns-lookup-path-nsswitch-hosts-getent-versus-dig: when `<HOST>` does not resolve
