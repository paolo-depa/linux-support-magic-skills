---
status: accepted
approved: 2026-11-30 (G7, with the targets in dev/log-inspection.md)
amends: 0005
---
# Log inspection: topic `system-log`, skill `log-triage`, recovered content

Proposed 2026-11-30 after the human observed that most of an L3 engineer's day is log reading and the plan barely covers it. Analysis and design: `dev/log-inspection.md`. This record is `proposed` until the human approves it; the schema and the skill set do not change before that.

## Decisions

1. **Topic.** Add `system-log` to the topics of ADR 0005, next to `kernel-log`. `kernel-log` keeps kernel messages and fault decoding; `system-log` holds log sources and retrieval, timestamps and timelines, filtering, service and boot lines, auth lines, noise, and reading method. Folder `deck/cards/system-log/`. The validator, `tools/convert` and the card spec list it.
2. **Skill.** Add `log-triage` to the skill set (23rd). It starts from pasted lines or a log file and deals cards from `kernel-log`, `system-log` and the subsystem topics. The overlap rule of `dev/skill-set.md` applies.
3. **Recovered content.** The log-reading parts of the runbooks deleted by T002 (`boot-log-analysis`, `boot-emergency-shell`, `initramfs-inspect-rebuild`, `filesystem-errors-xfs-ext4`, `multipath-path-failure`, `block-io-latency`) are inputs for the E15 cards. Only their Check first and Interpret parts are used; the repair steps stay dropped. They live as plain files under `dev/research/recovered/` (git-ignored); history keeps them at commit `9cc9291`.
4. **Evaluation.** Log inspection is evaluated at three levels: retrieval from pasted lines, message fidelity against upstream source (`tools/check-kmsg`), and interpretation of synthetic incident fixtures. No customer data enters the repository.
5. **Order.** Epic E15 runs first after the pilot gate.

## Considered options

- **Put system logs under `kernel-log`.** Rejected: sshd, systemd and audit lines are not kernel messages, and the topic name would mislead a reader and a retrieval filter.
- **Rename `kernel-log` to `logs` and keep one topic.** Rejected for now: it makes a three-week-old topic name change and hides the difference between kernel fault decoding and service reading.
- **No new skill; route log work through existing ones.** Rejected: no existing skill starts from a log, and a small model picks skills by trigger text.

## Consequences

- One more topic, one more skill, 38 more cards (26% more), and 64 points of work (31 H, 33 M, 2 human).
- `tools/check-kmsg` adds a second verification tool next to `check-man`, with its own cache and report.
- If the human rejects the topic, the cards go to `kernel-log` and `support-bundles` and the fixtures and tools stand unchanged.

## Note 2026-12-04

tools/convert was removed (T082); where this record names it, read the mention as history. The topic list now lives in tools/_lib.py, dev/card-spec.md and README.md.
