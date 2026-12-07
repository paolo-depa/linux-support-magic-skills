---
status: accepted
approved: 2026-12-05 (human approval in the lab grill session; dev/decisions.md item 7)
amends: 0004
---
# The lab: an unattended local test lab, lab runs, and a new meaning of the `lab` tag

ADR 0004 gives the command tag `lab` to a person who ran a command and recorded it in `lab_record`. No card uses it yet; `dev/decisions.md` item 7 is open. The human wants an unattended local test lab (**the lab**) on the workstation (bare metal, KVM available, no public cloud) where a new tool, `tools/lab`, runs card commands. This record writes down the decisions of the grilling session of 2026-12-05. It changes the command tags, which AGENTS.md reserves to a human, the human approved it on 2026-12-05.

## Decisions

1. **New meaning of `lab`.** A **lab run** is one run of one command row by `tools/lab`. The tag `lab` means: the command ran on that row's family and release; it exited cleanly; the scenario declared an expected output check and that check passed; and the environment (image, kernel, date, stand-in or not) was recorded. It does not prove that the card's explanation is true. Only `tools/lab` writes `lab` from its own lab run. A person may still set `lab` and `lab_record` by hand where a recorded run exists (see decision 3 and the open details). Proposed glossary terms: **Lab**, **Lab tool**, **Lab run**.
2. **The guard.** `tools/lab` writes `lab` only when the scenario declares an expected output check, for example a pattern or a field. A scenario with only a clean exit leaves the tag at its previous value, `man` or `unverified`. Reason: with no review gate (decision 5), the tool must not label a command that exits 0 and prints nothing useful.
3. **Only the tool writes the tag.** For every row tagged `lab`, the validator requires an existing result file for the run id in `lab_record` and a matching fingerprint (a hash of the normalized command row). A `lab` cell or a `lab_record` edited by hand without such evidence is a validator error. The validator checks evidence, not authorship (see Risks).
4. **Keeping the tag honest.** The card holds only a short run id in `lab_record`, because it counts against the 700-token limit. The evidence is a tracked file `dev/lab/results/<run-id>.json` with: image name and digest, kernel release, date, family and release, stand-in yes or no, the output check, and the command fingerprint. If the command text no longer matches the fingerprint, the tag drops to `unverified` (not to the previous value: the previous `man` was earned by the old text; `tools/check-man --apply` earns `man` again) and the validator reports it. Open question: one card has rows for several families and releases, so `lab_record` must carry several run ids; LB1-1 decides the encoding.
5. **No review gate for lab tags.** The human decided that a tag written by `tools/lab` needs no strong-tier review. This is a deliberate exception to the rule of AGENTS.md and ADR 0004 item 4 that weaker-tier work enters the deck only after the strongest tier logs `approved` or `fixed`. It is acceptable because a deterministic tool writes the tag from recorded evidence that the validator re-checks; no weaker-tier worker writes it. The review gate stays unchanged for every edit of card text, including a correction found by a lab run; such a correction is logged in `dev/AUDIT.md` as today.
6. **Isolation per step.** A step may run in a container only if it is read-only and its answer does not depend on the kernel or boot (package queries, man pages, file-format tools). A step that may change state, or whose answer depends on the kernel, boot, `/proc`, `/sys`, sysctl, mounts, namespaces, MAC policy or systemd, runs in a virtual machine with the family's own kernel. A state-changing step runs only in a VM that has a snapshot to roll back to. The scenario declares the kind of each step and the tool refuses a mismatch. The lab does not test real hardware (GPU, BMC, SES, InfiniBand, physical disks) beyond what QEMU emulates. Nothing from a card is ever run directly on the workstation. `tools/check-man` keeps its containers as an explicit exception: it only reads manuals and help text.
7. **Network and installs.** Image pulls and package installs are allowed in the lab lane only inside the lab's containers and VMs, only through `tools/lab`, and only from a written source list, `dev/lab/sources.txt` (the same spirit as `dev/fetch/<name>.txt`). Each download is logged with its digest. Size, disk and time caps apply and temporary files are cleaned. **Install approval protocol (human decision):** whenever something must be installed or downloaded that is not on the approved list, the worker stops and asks the human. With approval it proceeds; without approval it drafts alternatives or asks to abandon the current run. The lab never installs on the workstation itself; `tools/lab doctor` only reports what is missing and the human decides. An epic plan that the human approves names every image and package it needs, and that approval covers exactly that list (the Standing approval rule of `dev/backlog/PROTOCOL.md`, applied to installs). Still forbidden for every worker: credentials of any kind (registration codes, tokens, keys), sending project data out, and pushing the repository.
8. **SLES license.** The human holds one SLES subscription that can be registered once and registers the VM by hand; no worker sees the code. The tool owns snapshots and their deletion, with one exception: it keeps one untouched snapshot of the registered state and never deletes it on its own. The tool never writes to a registered base image; any attempt stops the whole run. SUSE Multi-Linux Support, activated on that SLES, is the planned stand-in for Red Hat. Until then AlmaLinux is the stand-in. Results from AlmaLinux and openSUSE Leap are marked stand-in used in the result file and are used only for rows whose release matches the stand-in. Whether SUSE's license terms allow clones of the registered machine is not known; until the human decides, no more than one overlay of the registered base runs at a time.
9. **Unattended running.** A scenario stops (only that scenario) on a failed check, an unlisted source, or a time or disk cap. The whole run stops on host failure, on less than 20 GB of free disk, or on any write to a registered base. A morning report lists what ran, what failed, what was refused, and which tags were written.

## Considered options

- **Let an agent type `lab` by hand.** Rejected: the tag would be a claim, not a record.
- **Keep `lab` human only.** Rejected by the human.
- **A new tag `sandbox`.** Rejected: it is a schema change, and the human wants one tag.
- **Clean exit only, without the guard.** Rejected: a command that exits 0 and prints nothing would earn the strongest tag.
- **A strong-tier review gate on lab tags.** Waived by the human. The risk is recorded below.
- **Run every step in a container.** Rejected for kernel-dependent and state-changing steps: a container shares the workstation's kernel, not the family's.

## Conflicts with AGENTS.md

Once approved, this record changes exactly these sentences:

- AGENTS.md line 21, the definition of `lab` ("a person ran it; recorded in `lab_record`").
- AGENTS.md line 22, "Only a human sets `lab` and `lab_record`".
- AGENTS.md Truth, last bullet: work from a weaker tier enters the deck only after the strongest tier logs `approved` or `fixed`. Decision 5 makes lab tags an exception; the sentence keeps its force for card text.
- ADR 0004 item 3 ("`lab` (human-set with a recorded run)") and item 5 ("Only a person sets `lab_record`"). Item 4, the review gate, is excepted for lab tags only.

AGENTS.md Authority requires a human's recorded approval to change the command tags; the approval is recorded in the front matter above, so the files in Consequences may now be edited.

## Consequences

Later tasks must change:

- `AGENTS.md` lines 21-22 and the Authority list (the lab and its tag rules).
- `CONTRIBUTING.md` line 14 and `.github/PULL_REQUEST_TEMPLATE.md` line 8 ("Never set `lab`..." gains: only `tools/lab` writes it).
- `dev/card-spec.md` lines 45 (`lab_record` holds run ids) and 82 (validator rule for `lab`); `dev/man-check.md` line 9.
- `dev/GLOSSARY.md`: the Command tag entry, and new entries Lab, Lab tool and Lab run.
- `dev/digest.md` lines 17 and 25. The digest has a cap of 3,000 tokens and is now at 2,911, so the edit must not exceed it.
- `dev/worker-brief.md` lines 6 and 32 (network rule and tags); `dev/backlog/PROTOCOL.md` lines 60 (command tags) and 92 (Hard stops: "No `lab` ... markers set by any worker" becomes "no worker edits a `lab` cell, a `lab_record` or a file under `dev/lab/results/` by hand").
- `dev/backlog/templates/dispatch.md`, both NETWORK RULE copies (lines 11 and 73); `dev/orchestrator-checklist.md` line 11; `dev/backlog/EXECUTION.md` lane rule 9 area (the rule for `tools/fetch-sources` needs a counterpart for `tools/lab`).
- `dev/workflow-v4.md` line 5, the common-conventions paragraph: `tools/lab` is the one tool that uses subprocesses and the network, and it needs a section of its own.
- `tools/validate.py` lines 339-371 (`lab_record` is no longer "human-recorded evidence"; add the result-file and fingerprint checks), `tools/test_validate.py`, `tools/_lib.py` (shared fingerprint and normalization, so the validator and the tool cannot disagree).
- `tools/check-man` lines 607 and 823 keep an existing `lab` unchanged; LB1-1 must confirm the validator still catches a changed command row.
- New: `tools/lab`, `tools/test_lab.py`, `dev/lab.md`, `dev/lab/sources.txt`, `dev/lab/results/`.

No card uses `lab` today, so no card changes tag. `dev/lab-sheet.md` and `dev/decisions.md` item 7 remain the by-hand path.

## Risks

- A lab tag is weaker than a human lab run. It proves the command ran and printed what the scenario expected; a person would also judge meaning. Nobody should read `lab` as "the explanation is true".
- A check can pass for the wrong reason (a pattern that matches an error message, a field present in every output). Nobody reviews the check before the tag is written. The guard makes a check mandatory, not good.
- Stand-ins differ from the real release in packages, defaults and patches. The card does not show a stand-in; only the result file does.
- A snapshot may not restore everything. A state-changing step that leaves traces outside the rolled-back disk would bias later runs.
- The SLES registration happens once. A damaged registered base needs a new registration; hence the untouched snapshot and the stop on any write to a base.
- The validator cannot tell who typed a `lab` cell. An agent could forge a result file and its fingerprint. Result files are tracked and visible in diffs, and the Hard stops rule forbids it: a rule plus a visible trail, not a lock.
- No review gate means a wrong tag reaches the deck unseen. A lab run that contradicts a card yields a text correction, and that correction goes through the review gate.

## Open details for tools/lab design (task LB1-1)

- Encoding of `lab_record` when one card has rows for several families and releases.
- Exact normalization and hash for the command fingerprint (family cell, command cell, whitespace, backticks).
- Where the previous tag (`man` or `unverified`) is kept so the drop-back is exact, and whether the tool or the validator performs it; whether a stale `lab` row is an error or a warning.
- Result file for a human-recorded run: decision 1 allows a hand-set `lab`, decision 3 requires a result file for every `lab` row, so a person needs a way to create one.
- Scenario format: forms of the output check (pattern, field), the step kind, the declaration of read-only, state-changing and kernel-dependent, and the cross-check against the card's `risk` and `CONFIRM WITH HUMAN:` lines.
- Whether a stand-in run earns the same tag as a real run, and how a consumer sees it.
- How an unattended run asks for an install approval (decision 9 stops the scenario; where the request is recorded for the morning report).
- Cap values (size, disk, time), cleanup order, and how the base-image write guard works.
- Whether writing a tag changes the card `updated` date.
- KVM access without root, against the "runs without root" convention of `dev/workflow-v4.md`.
- Source list row format and the download log.

## Amendment 2026-12-05

- Drop-back goes to `unverified`; the previous tag is kept in the result file as `previous_tag` (human decision, after dev/lab.md section 7b).
- Cards get their `all` rows split into family rows before they are labelled, because an `all` row earns `lab` only with a passing run for each of rhel, sles and debian (dev/lab.md section 7a); the split is a text edit of the card and goes through the review gate (human decision, 2026-12-05). Rows that need an injected fake kernel log line get no `lab` tag until the human decides otherwise.
