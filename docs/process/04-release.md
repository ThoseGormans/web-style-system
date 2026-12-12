[Previous: implement](03-implement.md) / **04 Release** / [Process home](../README.md)

# 04 - Release, verify and maintain

You decide whether to deploy the reviewed changes. After an authorized release, you can see which version reached the destination, which checks passed there and what still needs your review.

![Preview of the human release handoff](../assets/sample04-preview.png)

Deployment requires separate approval for the exact version, scope and destination. That applies even if you approved the design, local tests passed and the assistant prepared a release prompt. Your project's rules govern branches, commits, pushes, automation and production releases.

## Make the release traceable

Before publishing, the assistant checks which changes the project requires for this release. If the project requires all queued work, that includes changes made before the visual review. The assistant lists exclusions such as secrets, private session data and machine-specific files.

The assistant releases the reviewed commit through the authorized process. It checks that the deployed version matches the remote commit, that the assigned destination is correct and that the application is available there. If your project requires local testing, the assistant runs those tests locally without creating another deployment.

| Evidence | What to look for in the release record |
| --- | --- |
| Authorization | Who approved the release, when, which changes were included and the exact destination |
| Source | Repository, branch, commit and approved style version |
| Deployment | Deployment identifier, status, destination and timestamp |
| Availability | Checks performed at the authorized destination and their results |
| Acceptance | What you've accepted and what still needs your review |
| Recovery | Where to find the project's approved rollback or recovery instructions, with secrets omitted |
| Continuation | Open findings, exceptions, gaps and the next task the assistant can safely perform |

The release record links the candidate version to your Phase 1 decisions and the local build results. For example, a table and its page controls might match the design while saving a record, formatting currency or preventing a duplicate save still needs testing. Each open check identifies the affected page or component, test data and reason. A future contributor can run `$web-style-system verify` against the approved version.

The report distinguishes what was built, tested, deployed and accepted. Open design choices and untested roles or states remain visible even after a successful deployment. Without release authorization, the handoff says **prepared / not deployed**.

## Human PDF and ongoing maintenance

`RELEASE-HANDOFF.pdf` shows the visual changes, the version deployed or prepared, its destination, checks, exclusions and open decisions. The assistant inspects the final PDF and keeps it with the HTML specification, original finding ledger and source references. It updates the documentation index so the next contributor can find the approved standard and release status.

`AI-CONTINUATION-PROMPT.md` tells the next assistant where to pick up. An existing `CODEX-CONTINUATION-PROMPT.md` file is also accepted.

When you add a page, reuse the approved style values, table designs, headers, footers and component layouts. Check which elements should line up and how they look in each relevant state. If a page needs an exception, record the reason and get the owner's approval. When the standard changes, give it a new version and audit the affected pages.

## Cedar Studio sample

- [Open the sample release-handoff PDF](../examples/cedar-studio/04-RELEASE-HANDOFF.pdf).
- [Read the sample continuation prompt](../examples/cedar-studio/04-CODEX-CONTINUATION-PROMPT.md).
- [Return to all sample outputs](../examples/cedar-studio/README.md).

The Cedar Studio release is simulated. It shows how to document a release without hosting or deploying an application. There is no live domain, release commit, hosting-provider check or owner sign-off.

For an actual release, the assistant records what it independently verified at the authorized destination, flags any gaps and identifies the next action. Final visual and usability acceptance is yours.
