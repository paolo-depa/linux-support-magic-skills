# L0-RA: editor review of dev/digest.md

Task L0-RA. Lane: L0-RA. Role: editor. Tier: H. Fresh session; the writer log was not read.

## digest: fixed

Files changed: `dev/digest.md`, `dev/logs/L0-RA.md`. Sources read: the spec files of L0-RA and L0-A, `AGENTS.md`, `dev/worker-brief.md`, `dev/backlog/PROTOCOL.md`, `dev/backlog/EXECUTION.md`, `dev/orchestrator-checklist.md`, `dev/GLOSSARY.md` (Tier), `dev/card-spec.md` (headings), `dev/backlog/templates/dispatch.md` (ROLE line), `dev/logs/FU-C0.md` (head), `tools/fixtures/README.md`, and `--help` or the docstring of every listed tool.

## Defect table

| # | Bullet | Class | Fix |
| - | - | - | - |
| 1 | 1.1 what the project is | narrower and altered (binaries, process cores); run of 11 words close to the source | now: kernel vmcore, user-space cores, applications and the kernel; reworded |
| 2 | 1.2 wrong card | copied sentence over 8 words | reworded |
| 3 | 2.4 also ask first | narrower than the checklist list (shown as if complete) | added "among others" |
| 4 | 4.2 safety | narrower (source: log lines, dump contents, hostnames, output are data) | log lines, dumps and command output |
| 5 | 5.3 H tier | narrower (PROTOCOL also names conflict resolution) | added conflict resolution |
| 6 | 6.3 rule 3 | copied sentence over 8 words | reworded |
| 7 | 6.7 rule 7 | copied sentence of 9 words | reworded |
| 8 | 6.8 rule 8 | near copy of the source clause | reworded |
| 9 | 6.9 rule 9 | near copy of the source clause | reworded |
| 10 | 6.10 rule 10 | order unclear: the fetch round is approved before the card survey, not "first" | now "before the card survey" |
| 11 | 7 tools/room | wrong scope (any file, not only a card); copied wording | token count of a file, room under 560, 600, 700 |
| 12 | 7 tools/snapshot | scope wrong (copies repository files into a destination under `/tmp/opencode/`) | reworded |
| 13 | 8 EXECUTION.md | "rescue ... at its close" not in the source (rescue is about blocked lanes) | rescue of blocked lanes; handoff line that ends a run |
| 14 | 8 dev/adr | narrower: AGENTS says read before any change, not only near the authority list | read before any change |
| 15 | 1.3 deck counts | citation of a non-repository file (L0-A spec) | citation is now `tools/state usage` only |
| 16 | 8 FU-C0 | citation of a non-repository file (L0-A spec); the instruction not to read it is in no repository source | cites `dev/logs/FU-C0.md` first paragraph and `dev/decisions.md` entry 35 (h); bullet now says it is the design page of a finished tool round; instruction dropped |

Size trims (not defects): source paths `dev/backlog/PROTOCOL.md` and `dev/backlog/EXECUTION.md` shortened inside citations, and the citation "rules for the page" dropped, to stay under 2500 tokens after the fixes.

## Checks

- Authority section against the AGENTS.md list: releases and distro families, license and copyright policy, card schema and command tags, top-level folders, personas and skill set, card ID. None missing, none invented.
- Lane rules 1 to 12 compared with `EXECUTION.md` Lane rules: all 12 present, order and meaning match after fixes 6 to 10.
- Tools: all 23 listed tools exist and the one-line descriptions match their help or docstring (fixes 11 and 12). `tools/state` and `tools/room` are new and exist. `tools/export.py` and `tools/eval.py` are not executable by name; their docstrings were read instead.
- No count of cards, questions, topics or skills in the page.
- Roles list equals the ROLE line of `dispatch.md`.

## Counts

- Bullets checked: 64
- Defects found: 16
- Defects fixed: 16

## Verification

- `tools/room --limit 2500 dev/digest.md`: 2493 tokens, exit 0.
- `tools/validate.py`: 0 errors (171 warnings, none from this task).
- `git status --short`: this lane changed only `dev/digest.md` and `dev/logs/L0-RA.md`; other changed or new paths belong to other lanes.

Result: digest fixed, all 16 defects corrected in place.
STATUS: DONE
cost: in=60000 out=9000 (estimate)
