# Log fixtures for the interpretation eval

Each folder is one synthetic incident: `log.txt` is the pasted excerpt, `expect.json` holds `cards` (card ids a correct answer must use), `facts` (regexes it must contain), `forbidden` (regexes for conclusions it must not draw), `noise` (true when the correct answer is "nothing actionable") and `releases`.

Every line is synthetic: host `host-a`, users `alice` and `bob`, addresses from the documentation ranges. Customer data never enters this folder.

Kernel lines are instances of format strings checked with `tools/check-kmsg --offline`; the per-line table is in `dev/logs/T166.md`. Program text (sshd, systemd, sudo, audit) cannot be checked offline: those fixtures are marked "userspace lines unchecked" in `dev/logs/T166.md`, and their lines follow the fields the named card lists.

`tools/levelc` is the consumer of `facts`, `forbidden`, `noise` and `releases`: it sends each `log.txt` to the model and grades the answer with those fields. Run `tools/levelc --dry-run` to see the prompts without a model; a real run needs `L3LLM_BASE_URL` and `L3LLM_API_KEY`.

After a live run, `tools/levelc --review-template REPORT.json` writes a decisions skeleton that the reader completes by filling `decision` and `reason` for each entry, and `tools/levelc --review REPORT.json --decisions FILE.json` then gives the reviewed verdict beside the regex-only one.
