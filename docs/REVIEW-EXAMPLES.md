# Examples for a longer review

[Quick start](BEGINNERS-GUIDE.md) · [Install or update](INSTALLATION.md) · [Troubleshooting](TROUBLESHOOTING.md)

The short start request is enough. Use these examples to limit the scope or describe a particular page.
Earlier saved reviews can use longer approval text. Follow the request attached to that review.

### When your updates are ready

You’ll see **✅ Your updates are ready!** and a link called **Open your updated application**.
The message tells you which copy you’re opening. A preview lets you try the changes before customers see them.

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

Show me the complete style PDF and matching stylesheet first, then walk me
through Phase 1 design choices. Audit every accessible page automatically in Phase 2. Give me one summary. Explain what each choice changes for
someone using the site. Keep the wording, icons, meaningful colors and
workflows. Once I approve a revised package and its next phase, continue in
this chat. Ask me separately before sharing any changes.
```

[![Review the style PDF and approve the revised standard, approve selected fixes, then compare the local result before deciding whether to deploy to testing.](assets/guided-owner-workflow.png)](assets/guided-owner-workflow.png)

### Phase 1 · Choose the style

Phase 1 enables **Verify after page edits** if your project allows instruction changes and you haven’t turned it off. This includes Phase 1-only reviews. The assistant confirms the saved setting or explains why it couldn’t update the project instructions.

With Verify on, the assistant shows each edited page beside its approved reference once you approve the styles. Say “Turn off Verify after page edits” to check pages on demand. Your choice carries over when you restart Phase 1. [Manage page verification](PAGE-VERIFICATION.md#manage-verify-after-page-edits)

Open `STYLE-STANDARD.pdf` to compare the current design with the proposal. One file keeps the exact design choices together. Can you tell the main action from the secondary one? Are the wording and icons familiar? Compare text sizes and look at a whole table, including its header, rows and page controls. Check which pages and screen sizes the examples cover. [Sample style PDF](examples/cedar-studio/01-STYLE-STANDARD.pdf)

The assistant walks you through one illustrated choice at a time. You can approve it, ask for a revision or another example, keep an approved exception, or decide later. To review a few at once, say “Show me the next two choices together.” Name each choice and say where it applies.

Check the updated guide and any exceptions. You can approve these styles and ask the assistant to check the agreed pages.

Approve both to start the audit in the same chat. You can also limit the approval and pause. For example, “Approve this version for invoice forms only. Wait before starting Phase 2.”

### Phase 2 · Check the pages

The assistant checks every available page against your approved styles. It keeps your choices and exceptions.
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

Approving the pictures keeps the changes private. The assistant explains how to try them and asks for separate permission.

### Phase 4 · Try your updates

Phase 4 creates your [private dashboard](process/04-release.md). It shows what changed and which checks need attention.
The assistant asks before replacing any existing style rule. It shows you both versions and explains the effect.
Your approved instructions cover new and changed pages, reports and emails.

You decide whether to put the approved changes on the test site.
The assistant checks that the page opens and shows the right changes.
[See what to check and when you’re done](#when-your-updates-are-ready).

### Stop, resume or check one page

- Say “Stop” or “Quit” to pause and save your place. You can ask for a progress report while the review is paused. Say “Resume the guided review from the saved checkpoint” to continue. The assistant shows the current phase, last decision and next allowed action.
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
Keep the site read-only. Give me direct links to the versioned STYLE-STANDARD.pdf
and matching proposed.css. Stop after presenting the proposal for my review.
```

<a id="expanded-stage-1-prompt"></a>

### Expanded Phase 1 prompt

A full review covers the source and every page and relevant state in scope. The assistant can use a sample only for a URL-only review or when you explicitly limit the review. [Detailed Phase 1 guide](../skills/web-style-system/references/phase-one-source-and-visual.md)

```text
Use $web-style-system for Phase 1 only in this website repository.
Use our authorized local or test site at <my authorized test URL> and our
approved sign-in process. Preserve existing work, branding and past reviews.
Trace the source and inspect the in-scope rendered pages and states on mobile
and desktop. Account separately for public pages, sign-in, signed-in pages,
emails, print and generated PDFs. Explain any missing coverage.
Propose the theme with actual controls, heading and body roles, colors, table
families, pagination, forms, cards, images, headers and footers. Show the same
component and data before and after. Keep wording, icons and workflows.
Give me the versioned STYLE-STANDARD.pdf, matching proposed.css, decision
register and draft AI-AUDIT-PROMPT.md. Explain the choices and stop in Phase 1.
```

## If you request later phases separately

If you stopped at the end of a phase, you can request the next one in a new message. Point the assistant to your project’s review files and fill in the version, scope and IDs. Older handoff files may begin with `CODEX-` instead of `AI-`. [Detailed process guide](README.md)

| When you are ready | Example request |
| --- | --- |
| Audit an approved style | “Resume Phase 2 from my saved review. Keep earlier approvals and exceptions. Check every available page. Leave the application unchanged. Give me one summary.” |
| Implement selected fixes | “I approve implementing **[finding IDs and pages]** locally under **[reviewed plan and version]**. Use `AI-HANDOFF.md`, test the selected changes, and show me the comparison PDF. Stop before deployment.” |
| Release a reviewed version | “Deploy **[exact reviewed version]** with **[complete authorized scope]** to **[named testing environment]** under this project's release rules. Verify the version and destination and give me the release report.” |
