---
status: accepted
approved: 2026-12-03 (human decision after E11)
amends: 0004
---
# Artifact value `live`

The card schema is fixed by ADR 0004 and `dev/card-spec.md`; changing the allowed values of a key needs a human decision recorded here. ADR 0009 and entry 21 of `dev/decisions.md` left the cards that read live host state with `kernel-log` as the nearest value, because no better value existed. The human approved a new value on 2026-12-03.

## Decisions

1. **New `artifacts` value `live`.** It means the output of commands run on a live host. It is distinct from `kernel-log` (the kernel ring buffer text) and `log`. All existing values stay valid.
2. **Where the change is made.** A separate task adds `"live"` to `ARTIFACTS` in `tools/_lib.py`, adds the value to the `artifacts` row of the front-matter table in `dev/card-spec.md`, and adds tests in `tools/test_validate.py`: a card with `artifacts: [live]` validates, and an unknown value still fails.
3. **Relabelling is not part of this record.** The old cards that use `kernel-log` as the nearest value keep it for now. Relabelling them is decided later, after a re-check of topics and values.

## Considered options

- **Keep `kernel-log` for live-tool cards.** Rejected: the label is wrong, and a retrieval filter on `kernel-log` returns live-tool cards.
- **Add the value and relabel at once.** Rejected for now: wait for the re-check of topics and values.

## Consequences

- Retrieval metadata gains one value. `deck/index.jsonl` and `dist/` change only when cards are relabelled; `tools/export.py` regenerates them.
- No card ID, topic or tag changes, so nothing is deprecated.
