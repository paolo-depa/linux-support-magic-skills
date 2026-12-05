# Review core: shared rules of every pass-2 reviewer lane

`dev/backlog/templates/reviewer2.md` points here. These rules hold for every pass-2 lane; the lane brief adds what differs.

## Evidence

- Use these sources: the brief, the cards, the runner log, local man pages and help, `tools/kgrep`, stored fetched files, and public pages read by HTTPS GET or web search under the network rule of `dev/worker-brief.md` section 1; a fact that comes only from an unstored page is only `unverified`, with Quote `none`.
- A fetched file proves only what that file says, on the branch or version it names, never a distro package or kernel.
- A quote that wraps a line in a stored file is faithful once the lines are joined, and must match after joining.

## Log and audit files

- Log: the file the dispatch prompt names (a lane file such as `/tmp/opencode/<LANE>/log.md` that `tools/taskcommit` merges later), an H1, one `## <card-id>: <verdict>` heading per card, one STATUS line, one cost line, and a `## For the human` section for anything unsettled.
- Audit: the audit file the prompt names (such as `/tmp/opencode/<LANE>/audit.md`), an H1, then per changed card `## <card-id>` and a table `| Old claim | New claim | Source |`, one row per changed claim.
- Write an audit block for a correction the task names even when the verdict is approved.

## Size and Related links

- A reviewed card may reach 700 tokens: `tools/lanecheck --limit 700 --no-stray`.
- `Related` lines only between the lane's own cards or to existing ids, one short line each, truthful, within the size limit, and never edit a card outside the lane.

## Hardest checks

- a claim broader than the quote: any, all, only, always, a default, a version, a family
- reversed logic
- a command or flag meaning taken from memory
- a statement true on one host only
- a state-changing command with no `CONFIRM WITH HUMAN: <impact>` line before it
- a number or threshold the sources do not print
- a per-family claim
- a placeholder not defined where first used
- a vendor catalog paraphrased only: no table, no copied sentence

## Never

- write or change a question unless the prompt names the question draft
- run `tools/export.py` or `tools/build.py`
- commit
- delete a file you did not create, or delete `prompt.txt`
