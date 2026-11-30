## What changes

<!-- Card ids or skill names touched. One card per PR is easiest to review. -->

## Checklist

- [ ] Wording is original; no copied man page, vendor doc or kernel `Documentation/` text
- [ ] Every command is real and tagged (`man` or `unverified`); I did not set `lab` or `lab_record`
- [ ] Rows cover `rhel`, `sles` and `debian` (or `all`, or `n/a: <reason>`), release differences checked
- [ ] Version differences are in `Pitfalls` or per-release rows, not stated as universal
- [ ] Steps that change state sit behind `CONFIRM WITH HUMAN:` and `risk` matches
- [ ] A quoted log message has a `tools/check-kmsg` report, or the reason it is not checkable
- [ ] `python3 tools/validate.py` reports 0 errors
- [ ] `python3 tools/export.py --check` is clean and `deck/index.jsonl` is committed
- [ ] `python3 tools/test_validate.py` and `tools/test_kmsg.py` pass
- [ ] No customer data (dumps, cores, sosreports, real logs, hostnames, addresses)

## Needs maintainer approval (ADR required)

- [ ] Not applicable
- [ ] Changes supported releases, license, copyright policy, card schema, topics, top-level folders, personas or the skill set
