# Examples for a longer review

[Quick start](BEGINNERS-GUIDE.md) · [Install or update](INSTALLATION.md) · [Troubleshooting](TROUBLESHOOTING.md)

The short start request is enough. Use these examples to limit the scope or describe a particular page.
Earlier saved reviews can use longer approval text. Follow the request attached to that review.

### When your updates are ready

You receive the [final results](FINAL-RESULTS.md) even if your changes stay local. If you authorize delivery and the assistant verifies the changes at the agreed address, you’ll also get a link. The assistant calls the updates ready only after the required checks pass.

**What to check**

- Buttons and colors
- Text size and spacing
- Menus and page controls
- How pages look on your phone and computer

**What’s next?**

Use your application as usual. If something looks wrong, send me a screenshot and tell me what you’d like changed.
If everything looks good, you’re done!

### When checks are still open

I’ll tell you what I could confirm, what remains and whether I need your help.
If I can see your updates but a check remains, you can open the link while I finish checking.
If I cannot confirm your updates are there, I’ll say so and leave out the link.
I’ll only say your customer website stayed the same if I checked it.

## Start the guided review

Paste the prompt into Codex chat and replace `<my authorized test URL>` with your local or test address. In Claude Code, replace `Use $web-style-system` with `/web-style-system`. Other assistants can follow the same request once you load the skill. [Manual loading instructions](AI-COMPATIBILITY.md#assistants-without-a-skill-loader)

```text
Use $web-style-system to guide me through the complete visual review of this
project at <my authorized test URL>. Read our project instructions and existing
brand decisions. Use our approved access process and hand the browser to me
for sign-in if needed. Keep earlier review folders.

Show the complete design guide in HTML and PDF with the shared stylesheet.
Let me approve the package or name adjustments. Preserve wording, icons,
meaningful colors and workflows. Once I approve the design and the audit,
check all accessible pages without editing them. Give me one summary.
Ask before making changes. Keep approved updates local unless I separately
authorize publication.
```

[![Review the style PDF and approve the revised standard, approve selected fixes, then compare the local result before deciding whether to deploy to testing.](assets/guided-owner-workflow.png)](assets/guided-owner-workflow.png)

### Phase 1 · Choose the style

If you allow changes to project instructions, Phase 1 can save your **Verify after page edits** preference. A read-only request or an existing opt-out takes priority. A saved setting alone does not prove that checks ran. [Check your setup](PAGE-VERIFICATION.md#check-what-actually-runs)

Open the [sample design guide](examples/cedar-studio/showcase/visual-guide.pdf). Can you spot the main action? Are the icons familiar? Compare a whole table, including its headings, rows and page controls. Check which pages and screen sizes the examples cover.

**You can approve everything together.** To change one detail, name the item and page. For example, “Keep the Invoices table compact, and show me the revised guide.” For individual review, the default groups are 100 different choices or 25 page comparisons. Ask for a smaller group whenever you like.

Check the updated guide and any exceptions. You can approve these styles and ask the assistant to check the agreed pages.

To approve the displayed package and start the audit, say **“Approve the design package and start Phase 2. Keep my application unchanged.”**

For a smaller scope, ask “Limit the guide to invoice forms and show me the revised package.” Check the new guide and stylesheet. To approve without starting the audit, say **“Approve the design package.”**

### Phase 2 · Check the pages

The assistant checks each accessible page and state against your approved styles. It keeps your choices and exceptions.
It leaves the application unchanged. You can ask for the full report at any time.

If the assistant needs your help, it asks all remaining questions together after the checks.
You receive one summary. It lists your standards, important concerns and any checks that could not finish.

A shared stylesheet keeps your design choices in one place. Phase 3 applies and tests them in a private copy.
You can approve the work in one reply or copy the prompt into the same review.
If you only ask for a review, the assistant stops without changing anything.

### Phase 3 · Compare the changes

The assistant makes the approved changes in a private working copy. It keeps your decisions and exceptions.
It compares the finished screens with the examples you approved. It fixes differences and repeats the checks.
The assistant also tests existing features and checks for security problems.

You get one summary with a small table and a few pictures side by side.
If you ask for corrections, the assistant checks everything affected. You see only the corrected items.
You can request the full reports at any time.

Approving the pictures accepts the local result. In the V12 preview, Phase 4 starts a separate visual check. Your assistant handles repairs you already approved and asks first if a repair needs a new decision. Phase 5 opens after the required independent checks pass. [See the five V12 review phases](README.md#the-five-v12-review-phases)

<a id="phase-4--try-your-updates"></a>

### Phase 4 in earlier reviews · See your results

Open the [one-page overview and full report](FINAL-RESULTS.md). You’ll see what changed, how much was verified and what remains open. The [private dashboard](process/04-release.md) shows which future checks are working. The assistant asks before replacing a project rule. Approved instructions cover edited and new pages, reports, emails and other outputs.

You decide whether to put the approved changes on the test site. After authorized delivery, the assistant checks that the page opens and shows the right changes.
[See what to check and when you’re done](#when-your-updates-are-ready).

### Stop, resume or check one page

- Say “Stop” or “Quit” to pause and save your place. You can ask for a progress report while the review is paused. Say “Resume the guided review from the saved checkpoint” to continue. The assistant continues from the last saved step. Phases 2 and 3 run quietly until a summary or a decision is needed.
- For a one-time read-only check, use `$web-style-system verify` in Codex or `/web-style-system verify` in Claude Code. This leaves your automatic Verify setting as you chose it.

<a id="2-paste-this-basic-stage-1-prompt"></a>

## 2. Paste this basic Phase 1 prompt

Use this prompt when you have only a website address and want to stop after the style proposal. Replace the fictional `https://xxx.cedarstudio.xxx` with the address you’re authorized to review. In Claude Code, use `/web-style-system Phase 1 only.` as the first line.

```text
Use $web-style-system for Phase 1 only.
Review my authorized website at https://xxx.cedarstudio.xxx.
I have URL-only access. Use the approved test account process. Hand me the
browser to sign in, or use our approved secret-manager integration.
Use the visible pages and provided brand material to propose our colors, text
sizes, buttons, links and tables. Show real examples at comparable sizes.
Tell me which pages and states you saw and which source checks are missing.
Keep the site read-only. Link the HTML guide, PDF and matching stylesheet.
Stop after presenting the proposal for my review.
```

<a id="expanded-stage-1-prompt"></a>

### Expanded Phase 1 prompt

A full review covers the source and every page and relevant state in scope. The assistant can use a sample only for a URL-only review or when you explicitly limit the review. [Detailed Phase 1 guide](../skills/web-style-system/references/phase-one-source-and-visual.md)

```text
Use $web-style-system for Phase 1 only in this website repository.
Use our authorized local or test site at <my authorized test URL> and our
approved sign-in process. Preserve existing work, branding and past reviews.
Trace the source and inspect the in-scope rendered pages and states on mobile,
tablet and desktop. Account separately for public pages, sign-in, signed-in pages,
emails, print and generated PDFs. Explain any missing coverage.
Propose the theme with actual controls, heading and body roles, colors, table
families, pagination, forms, cards, images, headers and footers. Show the same
component and data before and after. Keep wording, icons and workflows.
Show the interactive guide, PDF and matching stylesheet. Keep the decision
register and draft AI-AUDIT-PROMPT.md. Explain the choices and stop in Phase 1.
```

## If you request later phases separately

**Resuming a guided review?** Use the reply shown in your review only if the scope is right. Otherwise, ask for a revised plan. If you approved the design and paused, say “Proceed to Phase 2, audit only.”

The examples below are separate requests. Use your own project, version and scope. Older handoff files may begin with `CODEX-` instead of `AI-`. [Detailed process guide](README.md)

| When you are ready | Example request |
| --- | --- |
| Audit an approved style | “Resume Phase 2 from my saved review. Keep earlier approvals and exceptions. Check every available page. Leave the application unchanged. Give me one summary.” |
| Implement selected fixes | “I approve implementing **[finding IDs and pages]** locally under **[reviewed plan and version]**. Use `AI-HANDOFF.md`, test the selected changes, and show me the comparison PDF. Stop before deployment.” |
| Finish locally in a four-phase review | “Complete Phase 4 with the final results and private dashboard. Do not publish or deploy.” |
| Release a reviewed version after all required checks | “Deploy **[exact reviewed version]** with **[complete authorized scope]** to **[named testing environment]** under this project's release rules. Verify the version and destination and give me the release report.” |
