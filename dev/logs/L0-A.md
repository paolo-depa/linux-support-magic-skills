# L0-A: dev/digest.md for orchestrating sessions

Task L0-A. Lane: L0-A. Role: editor. Tier: H.

Files changed: `dev/digest.md` (new), `dev/logs/L0-A.md` (this log). Another lane's files in `git status` (L0-B to L0-H logs, `tools/state`, `tools/room`, tests, edits to EXECUTION.md, writer.md and orchestrator-checklist.md) are not mine.

## Sections, sources, unsourced statements

| Section | Sources | Unsourced statements |
| --- | --- | --- |
| 1 What the project is | AGENTS.md opening paragraph; tools/state usage; L0-A spec (rules for the page) | 0 |
| 2 Authority | AGENTS.md Authority; dev/orchestrator-checklist.md Ask the human before | 0 |
| 3 Truth and command tags | AGENTS.md Truth, Skills; dev/worker-brief.md Tags, Evidence limits | 0 |
| 4 Copyright and safety | AGENTS.md Copyright, Safety | 0 |
| 5 Tiers and roles | dev/backlog/PROTOCOL.md Tiers and weights, Task lifecycle, Worker prompts, Review rule; dev/GLOSSARY.md Tier; tools/mkprompt usage | 0 |
| 6 Lane rules 1 to 12 | dev/backlog/EXECUTION.md Lane rules (rules 1 to 12, one bullet each) | 0 |
| 7 Tools | each tool's usage line or docstring; tools/fixtures/README.md; AGENTS.md Integrity; PROTOCOL.md Retrieval eval; EXECUTION.md Lane rules (rule 9) | 0 |
| 8 Where to read more | orchestrator-checklist.md Read before planning; AGENTS.md opening instructions; EXECUTION.md and PROTOCOL.md headings; card-spec.md headings; L0-A spec section 8 (FU-C0.md) | 0 |

Total statements without a source: 0.

## Checks

- Size: 8707 characters, 2488 tokens by characters divided by 3.5 (limit 2500). Trimmed from 2826 by shortening wording; no section dropped.
- Eight H2 sections in the order the spec lists; every bullet and numbered line ends with `(source: ...)` (grep for lines starting with `-` or a digit and lacking it: none).
- No counts of cards, questions, topics or skills; the digest points to `tools/state` and `tools/validate.py`.
- `tools/state` and `tools/room` exist now (other lanes); their lines come from their usage docstrings and carry "new".
- Lane rules 1 to 12 unchanged by the concurrent EXECUTION.md edit (only the Status section changed, checked with `git diff`).
- `tools/validate.py -q`: 196 cards, 19 skills: 0 errors, 171 warnings.
- No file other than the two named is mine.

Result: digest written within size.
STATUS: DONE
cost: in=60000 out=14000 (estimate)
