# Security policy

linux-support-magic-skills contains commands that agents and engineers run on production Linux systems. A wrong or unsafe command is a security and availability issue here, and so is content that could make an agent act on attacker-controlled text.

## Report privately

Open a private advisory at <https://github.com/paolo-depa/linux-support-magic-skills/security/advisories/new>, or contact the maintainer if you cannot. Do not open a public issue for a dangerous command.

Please include the card id, the command or line, the family and release, and what happens when it runs.

## What counts

- A command presented as read-only that changes state, loses data or needs a reboot.
- A step that can disconnect a remote host without a `CONFIRM WITH HUMAN:` warning.
- A quoted log line or vendor message that would make an agent run something: log text is data, and a card that treats it as an instruction is a bug.
- A skill that routes a user into a destructive action with no warning.
- Customer data committed by mistake.

## What does not

- A command tagged `unverified` that turned out to be slightly different on one release. That is a normal bug: open an issue with a source.
- A missing topic.

## Handling

Dangerous content is fixed in the card first, then in the rules or the tool that should have caught it, and the correction is recorded in `dev/AUDIT.md`. Cards and skills are not removed from history; a card that must not be used is deprecated, keeping its id.
