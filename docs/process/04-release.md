[Previous: implement](03-implement.md) / **04 Release** / [Process home](../README.md)

# 04 - Release and protect your design

This guide covers the published four-phase review. V12 puts Release and Protect in Phase 5, after the required independent checks pass for the accepted version. Release and changes to project instructions still require their own approvals. [V12 release procedure](../../skills/web-style-system/references/release.md)

After you accept the local changes, your assistant prepares a **private dashboard**. You choose which project instructions to update and whether to publish. You can keep everything on your computer.

## Get your final results

At the end of Phase 4 you automatically get one summary with three links, even when work stays local or a release is blocked.

Explore the fictional Cedar Studio results.

- **[One-page overview](../examples/cedar-studio/showcase/overview.pdf)** shows what changed, what passed and what still needs attention.
- **[Detailed report](../examples/cedar-studio/showcase/final-report.pdf)** compares the original pages, approved design and finished work.
- **[Interactive dashboard](https://github.com/ThoseGormans/web-style-system/raw/refs/heads/main/docs/examples/cedar-studio/showcase/cedar-studio.zip)** lets you explore checks and comparisons. Unzip the folder, open `dashboard.html` and choose **Final results**.

One Save button still counts as one object after checks at three widths. Missing evidence stays visible. If the assistant can't generate a file, it explains the gap and retries the local report without repeating a release. [How final results work](../FINAL-RESULTS.md)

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

Use **Open design dashboard** in the Phase 4 handoff. Your assistant updates the dashboard after each review. Reload the page to see the latest check.
You can also open `.local/web-style-system/v2/dashboard.html` in your working copy.
Keep the adjacent `final-results` folder with it. Check the [automatic check status](../TROUBLESHOOTING.md). A saved setting alone cannot confirm that a check ran.

Open **Buttons and other objects** to see the [verification counts](../OBJECT-WORKSHEET.md).
Expand **Object and style IDs** for all open rows from the current check.
Select **Review measurements and images** when a comparison is available.
A recheck can change the match count without adding an edit. The dashboard distinguishes a full recheck from a check of selected views.

Open **How we counted** for timing and correction evidence.
Expand **Edit history and technical details** for individual results.

- **Pages** show measured styles, differences and the approved and current views.
- **Reports and emails** show comparisons of approved and current previews. The assistant needs both rendered outputs.
- **Unverified** means the evidence is missing, outdated or incompatible. No comparison counts as a pass without valid evidence.

[Page checks and automatic setup](../PAGE-VERIFICATION.md) · [Report and email checks](../../skills/web-style-system/references/visual-mismatch.md) · [Instruction decisions and metrics](../../skills/web-style-system/references/phase4-protection.md)

## Decide when to release

Deployment requires separate approval for the exact version, scope and destination. That applies even if you approved the design, local tests passed and the assistant prepared a release prompt. Your project's rules govern branches, commits, pushes, automation and production releases.

A request to push code alone grants no permission to deploy. The assistant prevents automatic deployments from a code-only push. After an authorized release, you get an application link once the assistant confirms access and the correct version at the agreed address. It calls the result ready only when every required check passes.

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

The record distinguishes what was built, tested, deployed and accepted. Open design choices and untested roles or states remain visible even after a successful deployment. A preparation-only handoff says **prepared / not deployed**.

## Human PDF and ongoing maintenance

The assistant keeps the technical `RELEASE-HANDOFF.pdf`, approvals and testing records private unless you ask for them. It inspects this PDF separately from the two [final results PDFs](../FINAL-RESULTS.md). It records the release status alongside the approved standard so the next contributor can find both.

`AI-CONTINUATION-PROMPT.md` tells the next assistant where to pick up. An existing `CODEX-CONTINUATION-PROMPT.md` file is also accepted.

When you add a page, reuse the approved style values, table designs, headers, footers and component layouts. Check which elements should line up and how they look in each relevant state. If a page needs an exception, record the reason and get the owner's approval. When the standard changes, give it a new version and audit the affected pages.

## Cedar Studio sample

- [Open the historical release-handoff PDF](../examples/cedar-studio/04-RELEASE-HANDOFF.pdf).
- [Read the historical continuation prompt](../examples/cedar-studio/04-CODEX-CONTINUATION-PROMPT.md).
- [Return to all sample outputs](../examples/cedar-studio/README.md).

The Cedar Studio release is simulated. It shows how to document a release without hosting or deploying an application. There is no live domain, release commit, hosting-provider check or owner sign-off.

For an actual release, the assistant records what it independently verified at the authorized destination, flags any gaps and identifies the next action. Final visual and usability acceptance is yours.
