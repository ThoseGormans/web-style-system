[Previous: implement](03-implement.md) / **04 Release** / [Process home](../README.md)

# 04 - Release and protect your design

Phase 4 creates a **private dashboard** as soon as you accept the local changes.
It shows new edits, affected pages, checks, fixes and repeat problems.
It leaves your application home page unchanged.

Open **Buttons and other objects** to see the [verification counts](../OBJECT-WORKSHEET.md).
Expand **Object and style IDs** for all open rows from the current check.
Select **Review measurements and images** when the comparison is available.
A new measurement can change the match count without adding an edit.
The dashboard identifies a full recheck or a check of selected views.

## See the exact difference

![The approved Order summary heading uses 26px. The current page uses 14px. Smaller text can be harder to read.](../assets/phase4-orders.png)

This fictional example shows what the owner sees. You can compare both headings before deciding how to fix the problem.
The assistant recommends the shared heading style and checks the other pages that use it after an approved correction.

## Keep future work consistent

With your approval, the assistant adds one section near the top of your project instructions.
It tells future assistants to reuse the shared stylesheet for new and updated pages, components, reports, PDFs and emails.
Where necessary, email and print templates use the approved values in their own format.

If an existing rule can override the shared style, you see the proposed change first.

| Current rule | Proposed rule | Effect |
| --- | --- | --- |
| Use 14px for headings. | Use the approved shared font size for headings. | Headings use the approved size when the shared style changes. |

Choose **Yes**, **No** or **Decide later**. You can also decide separately for each rule.
If the file changes, the assistant checks it again before making an edit.
Your release settings, existing exceptions and choices about automatic checks remain in force.

## Open the dashboard

Use **Open design dashboard** in the Phase 4 handoff. Refresh the page after the next check.
You can also open `.local/web-style-system/v2/dashboard.html` in your working copy.
It starts empty if you have no previous checks.
Read the [automatic check status](../TROUBLESHOOTING.md) first.
Open **How we counted** for timing and correction evidence.
Expand **Edit history and technical details** for individual results.

- **Pages** show measured styles, differences and the approved and current views.
- **Reports and emails** show comparisons of approved and current previews. The assistant needs both rendered outputs.
- **Unverified** means the evidence is missing, outdated or incompatible. No comparison counts as a pass without valid evidence.

[Page checks and automatic setup](../PAGE-VERIFICATION.md) · [Report and email checks](../../skills/web-style-system/references/visual-mismatch.md) · [Instruction decisions and metrics](../../skills/web-style-system/references/phase4-protection.md)

## Decide when to release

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
