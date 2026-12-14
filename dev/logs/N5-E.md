# N5-E: Run economy section in the orchestrator checklist

Files changed: dev/orchestrator-checklist.md (this log: dev/logs/N5-E.md).

## Edit
Appended after the last section (`## Tools instead of typed commands`), 7 lines (blank line, H2, blank line, four bullets):

```
## Run economy

- Build every prompt of a run in a single helper dispatch, or call `tools/mkprompt` directly when the human allows the shell; never spend one helper on each prompt.
- When the previous handoff note was already verified in this session, run no separate preflight lane; put the state check into the acceptance lines of the first lane instead.
- A check or preflight lane opens no more than three files and runs each command only once.
- A job of four commits or fewer without parallel lanes goes to one worker session plus the commit steps, not to a plan split into many lanes.
```

## Checks
- diff against a copy taken before the edit: 0 removed lines, 8 added, no pipe character in the added lines.
- `git diff --numstat dev/orchestrator-checklist.md` shows `8 1`: the `1` removed line and 1 of the added lines come from a change that another lane made before this lane started (the file was already ` M` with `1 1`); this lane removed no line.
- Lane rule 6 (prompts built with tools/mkprompt): bullet 1 keeps mkprompt as the builder and only sets the number of helper dispatches. Lane rule 11 (provider-error retries): no bullet touches retries.
- `git status --short`: other modified paths (AGENTS.md, dev/digest.md, dev/backlog/*, dev/GLOSSARY.md, dev/card-spec.md, dev/decisions.md, dev/man-check.md, dev/worker-brief.md, CONTRIBUTING.md, .github/PULL_REQUEST_TEMPLATE.md, dev/adr/0014) were already changed before this lane and are not mine.
- `tools/validate.py`: 211 cards, 20 skills: 0 errors, 2 warnings (pre-existing card heuristics).

Result: Run economy section added with four rules, no existing line changed.
STATUS: DONE
cost: in=14000 out=1500 (estimate)
