# Start here: your first Web Style System review

[Repository home](../README.md) · [AI setup](AI-COMPATIBILITY.md) · [Detailed process](README.md) · [Fictional sample documents](examples/cedar-studio/README.md)

You do not need to write CSS to start. Ask your AI assistant to describe your site's visual language, review its PDF, then decide whether to continue. Codex, Claude Code and other capable assistants follow the same stages and style decisions.

![Define, audit, implement and release](assets/workflow.svg)

The address **`https://xxx.cedarstudio.xxx` is a placeholder**, not a deployed Cedar Studio website. Replace it with a website you are authorized to inspect before running the example. The repository's Cedar Studio demo is fictional; its colors and approvals are not automatically your site's brand.

## 1. Prepare your project and access

1. Choose your assistant and follow its [setup instructions](AI-COMPATIBILITY.md#choose-a-loading-method). Keep an existing installation until you have a deliberate update plan.
2. Open the application's repository in that assistant if you have it. It should read the project's instructions, such as `AGENTS.md` or `CLAUDE.md`, and existing branding before reviewing the site. If you have only a URL, say so; source/component bindings may remain unverified.
3. Choose the test site, a representative test account and the devices/views you care about. Use synthetic data when possible. Say which areas or roles are outside the review.
4. Choose one of the access methods below. **Do not paste a password into the prompt.**

### Easiest access: sign in yourself

Ask the assistant to open the authorized site and request a browser handoff when sign-in is needed. Enter your credentials and any verification code in the site's sign-in form, then return control and tell the assistant to continue. This avoids putting a password in the conversation or audit files.

The browser must support that handoff. If it does not, ask the assistant to explain the available approved sign-in method. An already authenticated session can be used only within the project's access rules; do not export its cookies or session tokens into the repository.

### Optional access: an approved secret manager

A project may already provide Azure Key Vault or another approved secret manager. Give the assistant the **reference to the account/secret**, not its value. For example, use your actual approved vault alias and secret alias; names such as `<approved-vault-alias>` and `<test-account-secret-alias>` are placeholders, not a vault configured by this skill.

The assistant must have an existing authorized connector or identity, and the browser/authentication tool must be able to consume the secret without printing it in model-visible output. The skill does not create vault access or grant permissions. Do not ask it to run a command that echoes a secret, put it in a command argument, or copy it into chat, source, logs, screenshots or reports. If that secure path is unavailable, use the browser handoff instead. A secret store protects a stored password; it does not make every retrieval method safe. [Microsoft's Key Vault access overview](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide#key-vault-access-model-overview)

An existing vault integration can be described using references only:

```text
Test account: <approved account alias>
Vault reference: <approved vault alias>
Username secret reference: <approved username-secret alias>
Password secret reference: <approved password-secret alias>
```

These are placeholders, not secret values or a configured connection. Give real references only through your project's approved access instructions; do not create or broaden vault permissions to run a visual review.

## 2. Paste this basic Stage 1 prompt

Replace the URL first and choose your approved access method. Leave the password out. Start with the invocation your assistant understands:

| Assistant | First line |
| --- | --- |
| Codex | `Use $web-style-system for Stage 1 only.` |
| Claude Code | `/web-style-system Stage 1 only.` |
| Other assistant | First [load the full skill](AI-COMPATIBILITY.md#assistants-without-a-skill-loader), then use `Use Web Style System for Stage 1 only.` |

Replace the first line of either prompt below with your chosen invocation. The rest of the request and review process stays the same. Before starting, the assistant should explain any missing browser, file or PDF tools rather than promise results it cannot verify.

```text
Use Web Style System for Stage 1 only.
Review my authorized website at https://xxx.cedarstudio.xxx. This address is
a placeholder: ask for my real site if I have not replaced it.
Use my project's approved test-account process. Ask for a browser handoff
so I can sign in, or use its already-approved safe vault integration.
Never ask me to paste a password into this chat or save it in the reports.
Read the project instructions and existing brand material. Review enough
pages to define colors and usage, fonts and heading/body sizes, buttons,
links, tables, forms, imagery, headers/footers and symmetry rules.
Preserve wording, icons, data and workflows. Keep this review read-only.
Show annotated page examples in STYLE-STANDARD.pdf, provide the readable
style/CSS rules and pending decisions, and create AI-AUDIT-PROMPT.md.
Render and inspect the PDF. Stop after Stage 1 so I can review it.
```

For more precise scope and output instructions, use this expanded version instead:

### Expanded Stage 1 prompt

```text
Use Web Style System for Stage 1: define this website's visual standard.

SITE
https://xxx.cedarstudio.xxx
This is a placeholder. If I have not replaced it with an authorized site,
stop and ask for the actual URL; do not try guessed domains.

ACCESS
Use the project's approved test-account process.
[Choose: request a browser handoff so I can sign in myself; OR use the
existing approved secret-manager reference supplied by this project.]
Never request or print a password in chat. If secure secret delivery is not
available, request a browser handoff. Keep credentials and sessions out of
source, prompts, logs, screenshots and audit documents.

REVIEW
Read the project's instructions, approved brand material and real components.
Review representative reachable pages and safe states to understand the
brand already in use. Define colors and their usage; theme/surfaces;
H1/H2/H3/body typography; primary, secondary and destructive buttons;
links; table variants; forms; cards; charts; imagery; headers and footers.
Define named symmetry groups, shared edges, gutters and responsive rules.
Use one site-chosen body size for ordinary text and button labels, with
named reviewed exceptions. Explain the CSS token/class for each role.

Preserve copy, icons, meaningful fills, routes, workflows and data. Keep
the initial review read-only; do not submit business forms or trigger business
actions. Propose layout/component alignment separately
from format-only changes; do not edit the application to apply it.
Distinguish observed branding, approved references and proposed choices.
Record missing references, inaccessible pages and untested states honestly.

OUTPUT
Give me STYLE-STANDARD.pdf, a Markdown/HTML specification, readable shared
CSS, a versioned rule/decision record and AI-AUDIT-PROMPT.md for Stage 2.
Show representative pages with measured object callouts: role, font,
size/weight/color, CSS binding and approval status. Include actual button
specimens, table families, color usage and symmetry examples.
Keep working/private evidence ignored and publish only reviewed sanitized
documents in the project's documentation folder. Use a fresh run folder.
Make the PDF readable offline and render/inspect every page.

Finish Stage 1 only. List the decisions I need to review. Do not start the
every-page audit, create a branch, commit, push, run Actions or deploy.
```


Stage 1 inspects enough representative material to define the standard. **Stage 2 is the separate every-page audit.** If branding is missing, the assistant should show a proposed direction rather than call it approved. New runs use `AI-…` handoff filenames. Earlier `CODEX-…` names remain accepted; the fictional sample PDFs retain those original labels.

## 3. Review the Stage 1 PDF

Open the PDF and check these concrete questions:

- Do the logo, icons, colors and meaningful backgrounds still belong to your site?
- Does each color have a purpose, such as primary action, ordinary text, warning or surface?
- Can you identify the page title, section/subsection titles and ordinary text? Do ordinary button, form, table and chart labels use the selected body size?
- Are primary, Cancel/secondary, destructive and disabled controls distinguishable? Can you recognize links?
- Are table variants named and shown? Do numbers align, labels remain readable, and narrow-screen tables have a defined behavior?
- Do comparable cards, fields and page edges align without clipping longer content? Are header/footer variants deliberate?
- Are pending decisions and unverified areas clearly listed?

See the [sample style PDF](examples/cedar-studio/01-STYLE-STANDARD.pdf) and the [Stage 1 guide](process/01-define.md). Its numeric scale and palette illustrate the method; they are not defaults for your application.

Request changes in plain language, for example: “Keep the colored icons and card fills. Use the proposed body size, but show another option for the report header.” Ask for a revised PDF if needed.

When satisfied, identify the **actual version and rule IDs in your report**. For example:

```text
Select style version <actual version> for the Stage 2 comparison.
Approve rules <actual rule IDs> and retain exceptions <actual exceptions>.
Leave <actual unresolved rule IDs> pending. Record these decisions.
This selects the audit reference; it does not authorize application edits.
```

Replace every bracketed value. If the report lacks versions or rule IDs, ask the assistant to add them first. Do not reuse the fictional demo's illustrative approval.

## 4. Run Stage 2 and review the affected pages

Use the **`AI-AUDIT-PROMPT.md` generated for your project**, which already carries its selected style version, access rules and output paths. If continuing an earlier run, use its existing `CODEX-AUDIT-PROMPT.md` instead. A short instruction is enough:

```text
Read and execute the generated AI-AUDIT-PROMPT.md for Stage 2.
Use the selected version and recorded rule decisions. Audit every in-scope
page/template, role, full scroll range and safely reachable relevant state.
Keep it read-only. Record inaccessible or unseen areas with reasons.
Give me PAGE-AUDIT.pdf, AFFECTED-PAGES.md/HTML, page-audit.json and
AI-HANDOFF.md. Stop before implementation or publication.
```

Open **`PAGE-AUDIT.pdf`**. Check the affected-page list, screenshots, finding priorities and coverage gaps. A finding should say where the problem is, which approved rule applies, and what correction is recommended. “Not inspected” is not a passing result.

Choose the findings to implement and keep unresolved design/fit choices open. See the [sample audit PDF](examples/cedar-studio/02-PAGE-AUDIT.pdf), [sample implementation handoff](examples/cedar-studio/02-CODEX-IMPLEMENTATION-PROMPT.md) and [Stage 2 guide](process/02-audit.md).

## 5. Authorize Stage 3, then compare the local result

Use your project's generated **`AI-HANDOFF.md`** (or its earlier `CODEX-HANDOFF.md`). Name the real finding IDs and approved scope:

```text
Use the generated AI-HANDOFF.md for Stage 3. Implement only findings
<actual approved IDs> against style version <actual version> and its recorded
property scope. Keep <actual deferred IDs> open. Prepare the impact plan,
reuse shared components and test locally on the existing designated branch.
Ask before creating any new branch. Preserve content, icons and workflows.
Show the approved reference beside the actual rendered result under matching
viewport, state and scroll conditions. Produce IMPLEMENTATION-REVIEW.pdf,
updated finding statuses and AI-RELEASE-PROMPT.md. Do not push or deploy.
```

Read **`IMPLEMENTATION-REVIEW.pdf`**. Inspect the before/reference/result views, changed objects, test outcomes and remaining gaps. A correct font size does not close a clipping or overflow problem. Ask for another local correction if a mismatch remains; you retain final visual and usability acceptance.

See the [sample implementation PDF](examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf) and [Stage 3 guide](process/03-implement.md).

## 6. Review the release candidate before Stage 4

First read the generated **`AI-RELEASE-PROMPT.md`** (or its earlier `CODEX-RELEASE-PROMPT.md`) and confirm the repository, existing branch, exact candidate, destination, release scope and remaining issues. A request to prepare that prompt is not permission to publish.

Only when ready, give a separate explicit instruction using your real values:

```text
Release candidate <actual reviewed version/commit> from <repository> on
<existing branch> to <explicit approved test destination>, following this
project's release rules and reviewed AI-RELEASE-PROMPT.md.
Do not use another environment or create a new branch. Run no Actions or
other release automation unless separately authorized by the project.
Verify the remote source commit, deployment commit, destination and basic
availability. Produce RELEASE-HANDOFF.pdf with factual results and gaps.
```

Do not paste this with placeholders still present. If hosting, access or the destination is not configured, the assistant should report what is missing rather than invent a release. For practice with the local Cedar Studio example, keep Stage 4 **simulated** and do not deploy it.

Read **`RELEASE-HANDOFF.pdf`**, open the authorized test destination yourself and review the affected pages. Deployed and owner-accepted are separate statuses. Record remaining issues for the next task rather than assuming that every device or state passed.

See the [simulated sample handoff](examples/cedar-studio/04-RELEASE-HANDOFF.pdf), [sample continuation prompt](examples/cedar-studio/04-CODEX-CONTINUATION-PROMPT.md) and [Stage 4 guide](process/04-release.md).

## Your quick checklist

| Stage | What to paste | What to read | When the assistant stops |
| --- | --- | --- | --- |
| 1 · Define | The basic prompt above, with real URL and safe access choice | Style PDF, example pages, rule decisions | Before every-page auditing or application edits |
| 2 · Audit | Your generated audit prompt, tied to the selected version | Page-audit PDF, affected pages, priorities and gaps | Before repairs |
| 3 · Implement | Your generated implementation handoff plus approved finding IDs | Local comparison PDF and checks | Before push/deployment |
| 4 · Release | Your separately authorized, exact release instruction | Release PDF, actual test site and remaining acceptance items | At the authorized destination/scope |

**Useful words:** A *style pack* is the versioned visual rulebook and component/CSS bindings. A *finding* is one recorded mismatch with an ID and evidence. A *handoff prompt* tells the next assistant how to begin the next stage. A *viewport* is the browser's content size; resizing one does not test native iPhone Safari. *Approval* selects rules or authorizes a specific action; *verification* records what was checked; *acceptance* is the owner's decision.

If unsure, ask: “Explain this PDF's decisions and coverage gaps in plain language. Do not start the next stage yet.”
