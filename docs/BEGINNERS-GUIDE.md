# Your first Web Style System review

[Repository home](../README.md) · [Assistant setup](AI-COMPATIBILITY.md) · [Fictional sample reports](examples/cedar-studio/README.md)

If a heading looks right on one page and too small on another, which size should the site use? Web Style System shows you examples from your own pages so you can decide. Your assistant records your choices in the project, prepares the stylesheet and uses the approved version to find pages that need work.

[Start the full review](#start-the-guided-review) · [Update an older copy](#update-an-existing-installation) · [Request Phase 1 only](#2-paste-this-basic-phase-1-prompt) · [Verify an edited page](#stop-resume-or-check-one-page)

## 1. Prepare your project and access

1. Install or load the complete skill from Web Style System’s `main` branch. If you already have a copy, follow the update steps below. [Assistant setup](AI-COMPATIBILITY.md#choose-a-loading-method)
2. Open the website’s repository in your assistant and provide a local or test address you’re authorized to review. If you only have the address, use the basic Phase 1 prompt below. The review will cover what the assistant can see and identify which checks require source access.
3. Tell the assistant which pages to review, where to find approved brand materials and which pages the test account can’t access. It reads the project instructions and previous approvals. Test any action that changes data in an isolated local environment with disposable records.
4. If the site requires sign-in, ask the assistant to hand you the browser. Enter your username, password and any verification code on the site, then return control. Keep passwords, cookies and tokens out of chat, screenshots, logs and reports.

If your project uses Azure Key Vault or another secret manager, give the assistant the approved aliases for the account and secret. Use this option only if the authorized integration can pass the secret directly to the sign-in tool without displaying it. If neither the integration nor a browser handoff is available, ask the assistant to mark those pages as blocked. [Key Vault access guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide#key-vault-access-model-overview)

## Update an existing installation

The folder your assistant loads may be separate from the repository you downloaded. To update the right copy, check its location first.

1. Open a fresh assistant session in your website project and ask, “Which `web-style-system/SKILL.md` are you loading for this project?”
2. Download or pull Web Style System from `main` and review the files. Commands pinned to `v0.3.1` install an earlier release. Check that your copy includes both guides. [Guided review](../skills/web-style-system/references/guided.md) · [Implementation evidence](../skills/web-style-system/references/implementation-evidence.md)
3. Move the old skill folder to a backup location outside your assistant’s skill directories. Keep your website’s approved styles, reports and saved reviews in the website project.
4. Run the bundled installer from the copy you reviewed. Preview the destination with a dry run, then install the whole skill folder. The destination folder must be new. [Installer steps](AI-COMPATIBILITY.md#install-without-replacing-an-existing-skill)
5. Start another session in your website project and ask, “Show me the path to the loaded skill and its `references/implementation-evidence.md` file.” Check that both open from the new installation.

## Start the guided review

Paste the prompt into Codex chat and replace `<my authorized test URL>` with your local or test address. In Claude Code, replace `Use $web-style-system` with `/web-style-system`. Other assistants can follow the same request once you load the skill. [Manual loading instructions](AI-COMPATIBILITY.md#assistants-without-a-skill-loader)

```text
Use $web-style-system to guide me through the complete visual review of this
project at <my authorized test URL>. Read our project instructions and existing
brand decisions. Use our approved access process and hand the browser to me
for sign-in if needed. Keep earlier review folders.

Show me the complete style PDF and matching stylesheet first, then walk me
through one visual decision at a time. Explain what each choice changes for
someone using the site. Keep the wording, icons, meaningful colors and
workflows. Once I approve a revised package and its next phase, continue in
this chat. Ask me separately before deploying anything.
```

[![Review the style PDF and approve the revised standard, approve selected fixes, then compare the local result before deciding whether to deploy to testing.](assets/guided-owner-workflow.png)](assets/guided-owner-workflow.png)

### Phase 1 · Choose the style

Phase 1 enables **Verify after page edits** if your project allows instruction changes and you haven’t turned it off. This includes Phase 1-only reviews. The assistant confirms the saved setting or explains why it couldn’t update the project instructions.

With Verify on, the assistant shows each edited page beside its approved reference once you approve the styles. Say “Turn off Verify after page edits” to check pages on demand. Your choice carries over when you restart Phase 1. [Manage page verification](PAGE-VERIFICATION.md#manage-verify-after-page-edits)

Open `STYLE-STANDARD.pdf` to compare the current design with the proposal. The matching stylesheet, `proposed.css`, gives the exact values. Can you tell the main action from the secondary one? Are the wording and icons familiar? Compare text sizes and look at a whole table, including its header, rows and page controls. Check which pages and screen sizes the examples cover. [Sample style PDF](examples/cedar-studio/01-STYLE-STANDARD.pdf)

The assistant walks you through one illustrated choice at a time. You can approve it, ask for a revision or another example, keep an approved exception, or decide later. To review a few at once, say “Show me the next two choices together.” Name each choice and say where it applies.

Your individual choices go into a revised PDF and stylesheet. Review the version, rules, exceptions and gaps before giving final approval. In a guided review the assistant asks, “Do you approve this version and its stated scope as the visual standard, and approve proceeding directly to Phase 2?”

Approve both to start the audit in the same chat. You can also limit the approval and pause. For example, “Approve this version for invoice forms only. Wait before starting Phase 2.”

### Phase 2 · Choose the fixes

The assistant checks the stylesheet’s digital fingerprint to confirm it’s auditing against the version you approved. Open `PAGE-AUDIT.pdf` to see each issue, where it appears and how the proposed fix would affect someone using the page. `AFFECTED-PAGES.html` and `AFFECTED-PAGES.md` list the findings by page and show what the assistant couldn’t check. A button that passed on one page still needs checking on the others. [Sample audit PDF](examples/cedar-studio/02-PAGE-AUDIT.pdf)

**[Cedar Studio F-06](examples/cedar-studio/owner-review/README.md) · Can you tell which project name opens a page?**

“Botanical identity” looks like ordinary text. An underline helps readers see which name opens the project.

> **Assistant** · F-06 · LINK-01 · Projects / first project link / default view
>
> Underline the link and use the existing green. Keep the 16 px label and its project.html destination.
>
> Select this change, ask for a revision or defer it?
>
> **Owner** · Select F-06 for the first link. Wait for my approval before implementation.

The assistant saves your choice and updates the plan. Selecting a fix leaves implementation on hold.

Check the page names and finding IDs in the revised plan. The assistant asks, “Do you approve these selected fixes and proceeding directly to Phase 3 implementation?” Once you approve both, it reads the handoff and starts work locally.

### Phase 3 · Check the local result

In `IMPLEMENTATION-REVIEW.pdf`, compare the approved reference with the updated page at the same size and in the same state. If Save changed, check whether you can reach it with the keyboard, what a second click does and how you recover from a failed save.

Check how many groups of approved fixes were implemented and which pages and states were verified. The report separates tests passed, failed and skipped from PDF pages inspected. You decide whether the page looks and works as intended. [Sample implementation PDF](examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf)

You can open a finished report even when quality assurance (QA) is blocked. If **0 of 1 selected fixes** are verified, look first for the missing evidence and the next check. The assistant asks about deployment only when your project’s QA requirements are met.

At handoff, the assistant confirms the Verify setting for future edits. If the rule is missing and the project allows it, the assistant adds it once. If you turned it off, it stays off.

### Phase 4 · Decide whether to release

When the work is ready for QA, the assistant asks separately about deployment. Check that the version, testing environment and full list of changes agree with `AI-RELEASE-PROMPT.md`. You can keep the changes local. If you authorize a release under your project’s rules, `RELEASE-HANDOFF.pdf` records what reached that environment and which checks ran there. [Simulated Cedar Studio release](examples/cedar-studio/04-RELEASE-HANDOFF.pdf)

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
| Audit an approved style | “Run Phase 2 only using our recorded approval for version **[version]** and its `AI-AUDIT-PROMPT.md`. Audit **[pages and states]**. Show me the PDF, affected pages and open findings. Stop before implementation.” |
| Implement selected fixes | “I approve implementing **[finding IDs and pages]** locally under **[reviewed plan and version]**. Use `AI-HANDOFF.md`, test the selected changes, and show me the comparison PDF. Stop before deployment.” |
| Release a reviewed version | “Deploy **[exact reviewed version]** with **[complete authorized scope]** to **[named testing environment]** under this project's release rules. Verify the version and destination and give me the release report.” |
