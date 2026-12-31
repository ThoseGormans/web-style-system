# Keep your design consistent

After editing a page, say **Check my changes.** When you come back, say **Where did we leave off?** Your assistant checks the saved evidence and tells you what to do next. [See a short example](../examples/quick-check/README.md).

[Install or update](INSTALLATION.md) · [See an example](EXAMPLES.md) · [Get help](TROUBLESHOOTING.md)

## Start the guided review

[Install the skill](INSTALLATION.md), then open a fresh assistant session in your project. Say **Start Web Style System.**

The assistant finds the project’s pages and shared styles.
It continues your saved review and keeps your approved choices and exceptions.
Starting a review gives no permission to edit your app or publish changes.
If you ask how it works, the assistant only explains the process.

## What you will see

These steps cover new V12 reviews. Earlier reviews keep their saved steps and approvals. [See how both workflows run](README.md#the-five-v12-review-phases)

1. **[Choose your design](process/01-define.md).** Compare your pages in the HTML guide or PDF. Approve the whole design or ask for changes.
2. **[Review the audit](process/02-audit.md).** Get one summary of differences and gaps. Your app stays unchanged. Choose which fixes to make.
3. **[Compare the results](process/03-implement.md).** See the approved design beside the local changes. Accept them or ask for a correction.
4. **[Get an independent check](#what-to-expect-during-the-v12-independent-audit).** A separate reviewer checks the local result you accepted and shows where it matches and what still needs attention.
5. **[Review the final results](FINAL-RESULTS.md).** Get both PDFs and a private dashboard. Decide which future checks to enable and whether to release.

Try the fictional Cedar Studio review. Open the [design guide](examples/cedar-studio/showcase/visual-guide.pdf), then see [which fixes passed](examples/cedar-studio/showcase/overview.pdf).

**For example**, your approved heading uses 26 px. A new page uses 14 px.
The assistant shows both versions, explains the difference and identifies the shared style.
An approved exception stays in place.

If a project rule conflicts, compare both rules. Choose **Keep**, **Replace** or **Defer**.
Only explicit permission allows replacement.

### Stop, resume or check one page

- Say **Stop** to pause the review.
- Say **Resume** to continue from the saved decision.
- Say **Check this page** to [compare one page](PAGE-VERIFICATION.md) with your approved design.
- Say **Turn off Verify after page edits** to keep checks on demand.

### When your updates are ready

At the end of Phase 5 in V12 (Phase 4 in earlier reviews), you automatically get a summary with links to a one-page overview PDF, a detailed PDF and your private dashboard. You get these even if the work stays local or a release is blocked. [Final results guide](FINAL-RESULTS.md)

Use **Open design dashboard** to see what changed and what needs attention.
[Review a difference](process/04-release.md#see-the-exact-difference) or [check the release](REVIEW-EXAMPLES.md#when-your-updates-are-ready).

### What to expect during the V12 independent audit

Once you accept the local result, a separate reviewer checks how the pages look against your approved design. If they find a problem you already approved fixing, your assistant fixes it and rechecks the affected pages without asking you to approve the same work again. If a repair needs a new choice or goes beyond the agreed work, you see the difference and get a copyable reply before that repair starts. You have the final say on the revised appearance and on release. [How the second audit saves time](README.md#how-the-second-audit-saves-time)

<a id="1-prepare-your-project-and-access"></a>

## Prepare your project and access

Use a test copy and an authorized test account. Sign in yourself when the assistant hands you control.
Keep passwords, access tokens and sign-in codes out of chat.

## Update an existing installation

[Update your project copy](INSTALLATION.md#update-a-project-copy) from the reviewed checkout.
Keep your saved review files in place.

<a id="2-paste-this-basic-phase-1-prompt"></a>

## Request Phase 1 only

> Start Web Style System. Phase 1 only. Show the current and proposed designs together in the HTML guide and PDF. Keep my approved exceptions.

You can reply **Approve the design package** and stop there. Or ask for an adjustment, such as “Keep the current Cancel button and show me the revised guide.”

[More examples and limited reviews](REVIEW-EXAMPLES.md) · [Compare pages, reports and emails](process/04-release.md)
