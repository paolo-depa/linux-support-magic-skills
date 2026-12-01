# Log fixtures for the interpretation eval

Each folder is one synthetic incident: `log.txt` is the pasted excerpt, `expect.json` holds `cards` (card ids a correct answer must use), `facts` (regexes it must contain), `forbidden` (regexes for conclusions it must not draw), `noise` (true when the correct answer is "nothing actionable") and `releases`.

Every line is synthetic: host `host-a`, users `alice` and `bob`, addresses from the documentation ranges. Customer data never enters this folder.

Kernel lines are instances of format strings checked with `tools/check-kmsg --offline`; the per-line table is in `dev/logs/T166.md`. Program text (sshd, systemd, sudo, audit) cannot be checked offline: those fixtures are marked "userspace lines unchecked" in `dev/logs/T166.md`, and their lines follow the fields the named card lists.
