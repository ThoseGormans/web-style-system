# Your first Web Style System review

[Repository home](../README.md) · [Assistant setup](AI-COMPATIBILITY.md) · [Fictional sample reports](examples/cedar-studio/README.md)

Open your website project in your AI assistant. You’ll see how its pages look today, choose the styles you want, and decide which pages to fix. You can make those decisions by looking at examples. The assistant keeps the stylesheet and review records for you.

[Start the full review](#start-the-guided-review) · [Update an older copy](#update-an-existing-installation) · [Request Stage 1 only](#2-paste-this-basic-stage-1-prompt)

## 1. Prepare your project and access

1. Install or load the complete skill in your assistant. If you tried an older copy, follow the update steps below. [Assistant setup](AI-COMPATIBILITY.md#choose-a-loading-method)
2. Open the repository for the website you own or have permission to review. Have its local or authorized test address ready. If you only have a URL, use the Stage 1 starter further down. A URL-only review can describe visible pages and identify where source checks are missing.
3. Identify the areas you want reviewed, any approved brand material and any pages the test account cannot reach. The assistant reads project instructions and prior approvals. For actions that change data, use an isolated local environment with disposable records.
4. For sign-in, request a **browser handoff**. Enter your username, password and any verification code in the site’s login form, then return control. Keep passwords, cookies and tokens out of chat, screenshots, logs and reports.

If your project already uses Azure Key Vault or another secret manager, provide its approved account and secret **aliases**. Use that method only when the authorized integration passes the secret directly to the sign-in tool without displaying it. Otherwise use the handoff, or record the affected pages as blocked. [Key Vault access guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide#key-vault-access-model-overview)

## Update an existing installation

1. In a fresh assistant session, ask **“Which `web-style-system/SKILL.md` are you loading for this project?”** This identifies the installed copy, which can be different from the repository you downloaded.
2. Use a reviewed copy of the Web Style System repository that contains the updated [guided review instructions](../skills/web-style-system/references/guided.md) and [implementation evidence reference](../skills/web-style-system/references/implementation-evidence.md). The pinned `v0.3.1` installation commands reproduce an earlier release.
3. To keep a backup, move the entire old skill folder to a safe location outside your assistant’s skill directories. Its original destination is now available for the installer. Your website’s approved styles, reports and saved review folders belong with the project.
4. From the reviewed repository, follow the bundled installer steps for your assistant. Use its dry run to confirm the destination, then install the whole skill folder. The installer refuses an occupied destination. [Bundled installation instructions](AI-COMPATIBILITY.md#install-without-replacing-an-existing-skill)
5. Open a fresh session in your website project. Ask **“Show me the path to the loaded skill and its `references/implementation-evidence.md` file.”** Once it can open both from the intended installation, start the guided review below.

## Start the guided review

Paste this into **chat in Codex**. Replace `<my authorized test URL>` with your local or test address. In Claude Code, start with `/web-style-system` instead of `Use $web-style-system`. Other assistants can load the same skill and follow the same request. [Manual loading instructions](AI-COMPATIBILITY.md#assistants-without-a-skill-loader)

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

When you start Phase 1 in your project, the assistant saves **Verify after page edits** in the project instructions and confirms the setting. This also happens when you request Phase 1 by itself. After you approve the styles, each page edit comes back with the approved reference beside the updated page. Say **“Turn off Verify after page edits”** to keep checks on demand. Restarting Phase 1 respects that choice. A URL-only review has no project instructions to update. [Manage page verification](PAGE-VERIFICATION.md#manage-verify-after-page-edits)

Open **`STYLE-STANDARD.pdf`** and the matching **`proposed.css`**. The PDF shows the current interface beside the proposal. Look for familiar wording and icons, clear main and secondary actions, consistent text sizes, and a complete table with its header, rows and pagination controls. Check that the examples cover the pages and screen sizes that matter to you. [Sample style PDF](examples/cedar-studio/01-STYLE-STANDARD.pdf)

The assistant shows one illustrated choice at a time. You can approve it, request a different example, retain an existing approved exception, or defer it. You can also say **“Show me the next two choices together.”** Name each choice in your reply so the assistant can record its scope. Here is a fictional exchange.

> **Assistant:** “D-04. On the invoice form, Save and Cancel have the same fill. In the example, Save stays filled and Cancel has an outline. Both labels keep the reading size and Cancel still closes the form. Approve the outline, adjust it, or defer it?”
>
> **Owner:** “Approve D-04 for invoice forms. Leave dialogs for later.”

After the decisions, open the **revised** PDF and stylesheet. Check the version, selected rules, exceptions and gaps. The assistant then asks **“Do you approve this version and its stated scope as the visual standard, and approve proceeding directly to Phase 2?”** Approve both to begin the audit right away. To save the standard and pause, say **“Approve this version for invoice forms only. Wait before starting Phase 2.”**

### Phase 2 · Choose the fixes

The assistant checks the approved stylesheet’s digital fingerprint and audits the pages against that exact version. Open **`PAGE-AUDIT.pdf`** for the annotated comparisons and **`AFFECTED-PAGES.html`** or **`AFFECTED-PAGES.md`** for the list of pages, findings and coverage gaps. Each finding should show what someone experiences, where it happens and the proposed correction. A page can still have uninspected states even if the same control passed elsewhere. [Sample audit PDF](examples/cedar-studio/02-PAGE-AUDIT.pdf)

Approve, revise or defer each correction. Read the revised plan with the exact pages and finding IDs. The assistant asks **“Do you approve these selected fixes and proceeding directly to Phase 3 implementation?”** Approve both when you want that local work to begin. The assistant reads the prepared handoff itself.

### Phase 3 · Check the local result

Open **`IMPLEMENTATION-REVIEW.pdf`**. Compare the approved reference with the actual updated page at the same size and in the same state. For a changed Save button, for example, look for evidence of keyboard use, what happens after a second click, and recovery after a failed save. Check how many approved groups were implemented, which pages and states were verified, how many tests passed, and which gaps remain. PDF pages inspected have their own count. You give final visual acceptance. [Sample implementation PDF](examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf)

### Phase 4 · Decide whether to release

Guided implementation ends with a separate deployment question. Check the **exact version, complete release scope and named testing environment** in that question and in `AI-RELEASE-PROMPT.md`. You can leave the work local. If you authorize the release under your project’s rules, read `RELEASE-HANDOFF.pdf` for what reached that destination and the checks performed there. The Cedar Studio release example is simulated. [Sample release handoff](examples/cedar-studio/04-RELEASE-HANDOFF.pdf)

### Stop, resume or check one page

- **“Stop”** or **“Quit”** pauses the workflow and saves a checkpoint. You can ask what was completed while it is paused. Say **“Resume the guided review from the saved checkpoint”** when you are ready.
- For a one-time page check, use `$web-style-system verify` in Codex or `/web-style-system verify` in Claude Code. Your saved preference stays as you set it.

## 2. Paste this basic Stage 1 prompt

Choose this starter if you want the style proposal only. The example uses the fictional placeholder `https://xxx.cedarstudio.xxx`. Replace it with your authorized site before sending. For Claude Code, use `/web-style-system Stage 1 only.` as the first line.

```text
Use $web-style-system for Stage 1 only.
Review my authorized website at https://xxx.cedarstudio.xxx.
I have URL-only access. Use the approved test account process. Hand me the
browser to sign in, or use our approved secret-manager integration.
Use the visible pages and provided brand material to propose our colors, text
sizes, buttons, links and tables. Show real examples at comparable sizes.
Tell me which pages and states you saw and which source checks are missing.
Keep the site read-only. Give me direct links to the versioned STYLE-STANDARD.pdf
and matching proposed.css. Stop after presenting the proposal for my review.
```

### Expanded Stage 1 prompt

If the repository is available, use this version. For a narrower review, name the exact pages and states in the request. [Detailed Phase 1 guide](../skills/web-style-system/references/phase-one-source-and-visual.md)

```text
Use $web-style-system for Stage 1 only in this website repository.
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

After a limited request, you can authorize the next phase in a new message. Point the assistant to your project’s files and fill in the actual version, scope and IDs. Earlier project handoffs may use the prefix `CODEX-` in place of `AI-`. [Detailed process guide](README.md)

| When you are ready | Example request |
| --- | --- |
| Audit an approved style | “Run Phase 2 only using our recorded approval for version **[version]** and its `AI-AUDIT-PROMPT.md`. Audit **[pages and states]**. Show me the PDF, affected pages and open findings. Stop before implementation.” |
| Implement selected fixes | “I approve implementing **[finding IDs and pages]** locally under **[reviewed plan and version]**. Use `AI-HANDOFF.md`, test the selected changes, and show me the comparison PDF. Stop before deployment.” |
| Release a reviewed version | “Deploy **[exact reviewed version]** with **[complete authorized scope]** to **[named testing environment]** under this project's release rules. Verify the version and destination and give me the release report.” |
