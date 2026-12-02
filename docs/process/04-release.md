[Previous: implement](03-implement.md) / **04 Release** / [Process home](../README.md)

# 04 - Release, verify and maintain

**The owner should know what version reached which destination, what was verified there and what still needs acceptance.**

![Preview of the human release handoff](../assets/sample04-preview.png)

Deployment is a separate operation governed by the target project. A selected design, green tests, skill invocation or generated release prompt does not authorize it. Obtain the required explicit instruction for the exact destination and release scope. Follow the project's rules for branches, commits, pushes, automation and Production.

## Make the release traceable

Before publication, inspect the complete release scope required by the project. Preserve preexisting queued work and report exclusions such as secrets, private sessions and machine-specific files. Do not silently narrow a complete-work release to the current visual task's files.

Release the reviewed committed version through the authorized mechanism. Verify that the remote source commit, deployment commit and assigned destination agree. Check basic availability at the authorized destination; do not create an extra deployment as a testing shortcut when the project requires local testing.

| Evidence | The release record should say |
| --- | --- |
| Authorization | Who authorized the release, when, scope and exact destination |
| Source | Repository, branch, committed version and style-pack version |
| Deployment | Actual deployment identity, state, destination and timestamp |
| Availability | Checks actually performed at the authorized destination |
| Acceptance | What the owner accepted and what remains pending |
| Recovery | Project-approved rollback/recovery reference, without secrets |
| Continuation | Open findings, exceptions, coverage gaps and the next safe task |

Link the release candidate to its exact Step 1 decision record and local build results. A page can match its approved table and paginator while storage, currency or duplicate-save checks still lack evidence. Carry each outstanding check forward with its consumer, fixture and reason. The next person editing that page can run `$web-style-system verify` against the recorded version.

Keep **built**, **tested**, **deployed** and **accepted** separate. A successful deployment does not close a visual decision or an untested role/state. If release is not authorized, issue a clearly marked **prepared / not deployed** handoff rather than inventing a deployment result.

## Human PDF and ongoing maintenance

`RELEASE-HANDOFF.pdf` provides a concise owner-facing record: the visual change, deployed version or prepared status, destination, verification, exclusions and remaining decisions. Retain the HTML/specification, original finding ledger and source references alongside it. Include `AI-CONTINUATION-PROMPT.md` for the next assistant; an existing `CODEX-CONTINUATION-PROMPT.md` is also accepted. Update the documentation index so the next contributor can find the selected standard and current status.

New pages should reuse the accepted tokens, table variants, header/footer and component recipes. Check the named symmetry groups and relevant states before review. A new exception needs a reason and owner decision; it should not emerge accidentally from another one-off override. Changes to the style standard are versioned and audited against affected consumers.

## Cedar Studio sample

- [Open the sample release-handoff PDF](../examples/cedar-studio/04-RELEASE-HANDOFF.pdf).
- [Read the sample continuation prompt](../examples/cedar-studio/04-CODEX-CONTINUATION-PROMPT.md).
- [Return to all sample outputs](../examples/cedar-studio/README.md).

**The Cedar Studio release is simulated.** No application is hosted or deployed by that example; no live domain, release commit, provider check or owner acceptance is fabricated. It shows the structure of a useful release document. A real run fills it with independently verified facts after separately authorized operations.

**Complete:** the publication status is factual, source and destination identity are verified when applicable, the final PDF is inspected, the documentation index is current and the owner receives a clear next action. Final visual and usability acceptance remains with the owner.
