# Web Style System

> [!IMPORTANT]
> **Installed an earlier copy from `main`?** I accidentally pushed a change that broke the review workflow before I realized people were already trying it. Thank you for giving it a try. This checkout contains the corrected workflow. You can keep your old copy while switching to the update. — David
>
> [Update an existing installation](docs/BEGINNERS-GUIDE.md#update-an-existing-installation)

**Unslopping AI: bringing design consistency to vibe-coded web applications.**

Created by [David Gorman](https://www.linkedin.com/in/davidlgorman/).

> Build with AI. Standardize with Design. Deliver with Consistency.

<p align="center"><img src="docs/assets/hero.svg" alt="Web Style System: one visual language, every page" width="1040"></p>

## Overview

After a few rounds of AI edits, the same Save button can look different on two pages. A table label can shrink on mobile while the same label in a chart stays readable. Web Style System helps you decide how each should look and find the places that have drifted.

In **Codex, Claude Code or another capable assistant**, you review illustrated examples from your site, approve a style standard, and choose which findings to fix. The assistant carries those decisions forward and shows you the local result beside the approved reference.

**New here?** Open the owner guide for a prompt you can paste into your project and examples of how to answer each review question. [Start the guided review](docs/BEGINNERS-GUIDE.md#start-the-guided-review)

## Contents

- [Owner walkthrough and workflow image](docs/BEGINNERS-GUIDE.md#start-the-guided-review)
- [Update an existing installation](docs/BEGINNERS-GUIDE.md#update-an-existing-installation)
- [Install for your AI assistant](#install-for-your-ai-assistant)
- [Install in Codex](#install-in-codex)
- [Install in Claude Code](#install-in-claude-code)
- [Use another AI assistant](#use-another-ai-assistant)
- [Start with a clear request](#start-with-a-clear-request)
- [Verify a page after editing](#verify-a-page-after-editing)
- [The four stages](#one-standard-four-clear-stages)
- [Watch the process in 60 seconds](#watch-the-process-in-60-seconds)
- [What consistency includes](#what-consistency-includes)
- [Sample owner PDFs](#see-the-owner-facing-documents)
- [Try the fictional site locally](#try-the-fictional-site-locally)
- [Evidence and capability limits](#evidence-and-capability-limits)
- [Develop and validate](#develop-and-validate)
- [Contributing and security](#contributing-and-security)
- [Repository security checks](docs/REPOSITORY-SECURITY.md)
- [Join the discussion](#join-the-discussion)
- [Inspiration and credits](#inspiration-and-credits)
- [License and citation](#license-and-citation)
- [Buy me a tea](#buy-me-a-tea)

## Install for your AI assistant

Install your chosen AI coding assistant first. The same Web Style System folder works across clients; installation does not provide an AI subscription, browser access or website credentials.

**For the guided workflow described here**, open the repository revision that contains the [implementation evidence guide](skills/web-style-system/references/implementation-evidence.md). If you need a local copy, choose **Code → Download ZIP** on that revision and extract it. From the extracted folder or your checkout, follow the instructions for [Codex](#install-in-codex), [Claude Code](#install-in-claude-code) or [another assistant](#use-another-ai-assistant).

**For the earlier tagged release**, the commands below install `v0.3.1`, which predates this guided update. They use Node.js 22.20+ and Skills CLI 1.9.1. Run one command from the project where you want to use that release. [Skills CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

| Assistant | Install into the current project | Start Stage 1 |
| --- | --- | --- |
| Codex | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent codex --copy` | `Use $web-style-system for Stage 1 only.` |
| Claude Code | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent claude-code --copy` | `/web-style-system Stage 1 only.` |
| Cursor | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent cursor --copy` | Ask the agent to use `web-style-system` for Stage 1 only. |
| GitHub Copilot | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent github-copilot --copy` | Ask the coding agent to use `web-style-system` for Stage 1 only. |
| Gemini CLI | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent gemini-cli --copy` | Run `/skills list`, then ask to use `web-style-system` for Stage 1 only. |

Before installing, you can inspect what the release contains without installing a skill:

```sh
npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --list
```

Review the CLI's destination summary before confirming. It can replace a same-name skill; if you already have an installation to preserve, use the bundled installers below, which refuse an existing destination. Omit `--global` to keep this installation in the current project. See the CLI's [agent directory reference](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) for other clients and personal installation locations.

Open a fresh assistant session and confirm which copy it loaded. For the tagged release, use the Stage 1 request in the table. See the compatibility guide for tool requirements and manual loading. [AI compatibility](docs/AI-COMPATIBILITY.md)

**Installation verified:** all five commands were tested in fresh project folders on Windows with Skills CLI 1.9.1 and release `v0.3.1`. Each delivered the complete 35-file skill and ran its installed helpers successfully. Existing global installations were unchanged. These checks verify installation and helper delivery; live audits in those five applications are separate trials.

## Install in Codex

Requires **Node.js 22+** for dependency-free runtime helpers. PDF generation uses the optional Python dependencies documented in the [process guide](docs/README.md).

Run these commands from the root of the reviewed Web Style System checkout. For the updated workflow, first check that `skills/web-style-system/references/implementation-evidence.md` is present. Choose a new destination in your Codex skills directory or a project-local `.agents/skills/web-style-system` directory. The installer copies the entire skill folder.

```sh
node skills/web-style-system/scripts/install-codex.mjs --help
node skills/web-style-system/scripts/install-codex.mjs --dest /YOUR/CODEX/SKILLS/web-style-system --dry-run
node skills/web-style-system/scripts/install-codex.mjs --dest /YOUR/CODEX/SKILLS/web-style-system
```

Replace the destination with your actual path. The installer refuses an existing installation and does not alter application source. Preserve an existing version rather than copying over it. Start a fresh Codex session if a new installation is not listed.

Invoke it with `Use $web-style-system …`. The installer keeps the shared skill and its supporting resources together; `agents/openai.yaml` supplies Codex-specific display metadata.

## Install in Claude Code

Use the same checkout and Node.js requirement. Choose a new **project** `.claude/skills/web-style-system` directory or a **personal** `~/.claude/skills/web-style-system` directory, replacing the destination below with its full path:

```sh
node skills/web-style-system/scripts/install-claude.mjs --dest /YOUR/PROJECT/.claude/skills/web-style-system --dry-run
node skills/web-style-system/scripts/install-claude.mjs --dest /YOUR/PROJECT/.claude/skills/web-style-system
```

Open Claude Code in the target project and invoke `/web-style-system`. Claude Code's [official skill documentation](https://code.claude.com/docs/en/skills) describes those locations and slash-command invocation. This setup targets **Claude Code local sessions**; it does not configure Claude.ai, Cowork or a cloud session.

Both installers copy the same shared instructions, references, scripts and license. They refuse an existing destination and do not replace project instructions or install browser tools. See [AI compatibility](docs/AI-COMPATIBILITY.md) for personal paths, capability checks and the difference between package validation and a live assistant trial.

## Use another AI assistant

For an assistant that supports skill folders, use its documented skill location and the generic installer:

```sh
node skills/web-style-system/scripts/install-skill.mjs --dest /YOUR/ASSISTANT/SKILLS/web-style-system --dry-run
node skills/web-style-system/scripts/install-skill.mjs --dest /YOUR/ASSISTANT/SKILLS/web-style-system
```

If it has no skill loader, point it to [`SKILL.md`](skills/web-style-system/SKILL.md) and keep the entire folder accessible. Ask it to read the referenced guidance for the requested stage and report its available tools before starting. The [portable loading prompt](docs/AI-COMPATIBILITY.md#assistants-without-a-skill-loader) shows how.

The workflow is portable; execution depends on the assistant's file, browser, terminal and document capabilities. A chat-only assistant cannot claim it inspected a live site or verified a rendered PDF without those tools. No universal compatibility claim replaces a real trial in your chosen environment.

## Start with a clear request

Open your application project and paste this into **Codex chat**. In Claude Code, begin with `/web-style-system`.

```text
Use $web-style-system to guide me through the complete visual review of this
project. Show me the illustrated proposal, then walk me through one choice
at a time. Preserve the wording and workflows. Use my approved choices to
audit the pages, and let me select the fixes before you change the application.
```

First you’ll receive `STYLE-STANDARD.pdf` and `proposed.css`. You can say “Approve this for entry forms,” “Show me a different option,” “Keep the existing exception,” or “Leave this for later.” After you see the revised package, you decide whether to approve that version and start the audit. After the audit, you decide which fixes can be implemented. The assistant handles the handoffs. [Walk through the decisions](docs/BEGINNERS-GUIDE.md#start-the-guided-review)

**For Stage 1 only**, adapt this shorter request or use the owner guide’s version with sign-in instructions. [Stage 1 prompt](docs/BEGINNERS-GUIDE.md#2-paste-this-basic-stage-1-prompt)

```text
Use $web-style-system for Stage 1 of my existing website.
Use this repository and its authorized test site to define the theme. Scan
the full application source, then inspect every in-scope page, nested view
and relevant state in the running application. Record gaps and their scope.
Show current and proposed components side by side. Define headings and body
text, color roles, controls, table variants and pagination, shared layouts,
and date, time and currency formats. Preserve content and workflows.
Start a fresh versioned folder and preserve earlier runs. Give me direct
links to the illustrated STYLE-STANDARD.pdf and matching proposed.css.
List decisions and gaps, prepare AI-AUDIT-PROMPT.md, and stop for my approval.
```

For a smaller review, say “Limit Stage 1 to the invoice list and detail pages.” With URL-only access, say “Review the authorized site visually and mark source bindings unverified.” The report states which surfaces the evidence covers. Stage 1 proposes the rules. Once you explicitly approve the PDF and stylesheet version, you can request a Stage 2 conformance audit. [Phase 1 procedure](skills/web-style-system/references/phase-one-source-and-visual.md) · [Stage templates](skills/web-style-system/templates)

## Verify a page after editing

**Starting Phase 1 sets up Verify after page edits automatically.** In a writable project, either the guided review or “Phase 1 only” saves the rule in your assistant’s project instructions. The assistant tells you whether it’s on or you’ve previously turned it off. Checks begin once you approve the Phase 1 styles that apply to the edited page.

**When Phase 3 is complete**, the assistant shows the changed pages beside their approved references and reports any remaining differences or gaps. It also checks your project instructions, usually `AGENTS.md` for Codex or `CLAUDE.md` for Claude Code. If the Verify rule is missing, the assistant adds it once and tells you where it was saved. If the file is read-only, it tells you. If you turned Verify off, it stays off. In Codex, the saved rule includes this line.

> Use $web-style-system to turn on Verify after every page edit for this project.

**On your next page edit**, with Verify on, the assistant checks the result against the approved stylesheet and visual reference. For example, if you change a shared table header, it checks the affected pages and shows the **Approved reference** beside the **Updated page**, with a **Before this edit** capture when available. The report links the visuals and lists any pages or states it could not check.

Prefer checks on demand? Say **“Turn off Verify after page edits.”** The assistant remembers that choice in the project instructions it reads. Say **“Turn on Verify after page edits”** to restore it. You can always request a one-time check with `$web-style-system verify` in Codex or `/web-style-system verify` in Claude Code. [Manage Verify after page edits](docs/PAGE-VERIFICATION.md#manage-verify-after-page-edits)

## One standard, four clear stages

[![Guided workflow. Approve the revised style to start the audit, approve selected fixes to begin local work, then review the result and decide separately whether to deploy.](docs/assets/guided-owner-workflow.png)](docs/assets/guided-owner-workflow.png)

| Stage | What happens | Owner document | Example handoff |
| --- | --- | --- | --- |
| **1 · Define** | Map the source to rendered pages and states, document gaps, and present the proposed standard and matching stylesheet for owner approval. | [Style Standard PDF](docs/examples/cedar-studio/01-STYLE-STANDARD.pdf) | [Audit prompt](docs/examples/cedar-studio/01-CODEX-AUDIT-PROMPT.md) |
| **2 · Audit** | Freeze that standard. Inspect every in-scope page, component family, state and scroll range; record drift and coverage gaps. | [Page Audit PDF](docs/examples/cedar-studio/02-PAGE-AUDIT.pdf) | [Implementation prompt](docs/examples/cedar-studio/02-CODEX-IMPLEMENTATION-PROMPT.md) |
| **3 · Implement** | Apply selected fixes locally, compare affected pages with the approved design, and confirm the project's [Verify setting for future edits](#verify-a-page-after-editing). | [Implementation Review PDF](docs/examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf) | [Release prompt](docs/examples/cedar-studio/03-CODEX-RELEASE-PROMPT.md) |
| **4 · Release** | Follow explicit project authorization, verify source/deployment identity and availability, and record acceptance or recovery needs. | [Release Handoff PDF](docs/examples/cedar-studio/04-RELEASE-HANDOFF.pdf) | [Continuation prompt](docs/examples/cedar-studio/04-CODEX-CONTINUATION-PROMPT.md) |

Each stage records what is **observed**, **proposed**, **approved**, **verified**, or **still unknown**. Tests provide evidence; the owner retains acceptance. An audit does not authorize implementation, and implementation does not authorize deployment.

New runs use assistant-neutral `AI-…` handoff filenames. Existing `CODEX-…` filenames remain accepted for earlier runs; the existing illustrations and fictional sample documents retain their original Codex labels. Changing assistants does not change the selected style version, rule decisions or project authorization.

## Watch the process in 60 seconds

[![Watch the Web Style System explainer](docs/video/preview.png)](docs/video/web-style-system-linkedin-60s.mp4)

**[Watch or download the LinkedIn-ready MP4](docs/video/web-style-system-linkedin-60s.mp4)** — a 60-second, 1080p walkthrough with neural narration, original instrumental music and on-screen explanations. It covers Define → Audit → Implement → Release using fictional Cedar Studio graphics and a sample owner PDF.

[Spoken-word captions](docs/video/web-style-system-linkedin-60s.srt) · [Narration script](docs/video/NARRATION.md) · [Silent version](docs/video/web-style-system-60s.mp4) · [Editable source and build instructions](tools/video/VIDEO-BUILD.md)

## What consistency includes

| Family | The standard defines | The audit checks |
| --- | --- | --- |
| Brand and theme | Color roles, surfaces, accents, status colors, contrast expectations and theme variants. | Correct usage—not merely a list of hex values. |
| Typography | H1/H2/H3/body roles, fonts, weights, line height and named exceptions. Ordinary table, form and button labels share the body-size token. | Actual text leaves, heading context, wrapping, clipping and readability. |
| Controls and links | Primary, secondary, destructive, selected, disabled and focus states. | Buttons look actionable; links remain recognizable; Cancel is an enabled secondary action. |
| Tables and pagination | Each named table from outer border and header through rows, totals and paginator. Include default page size, available choices and navigation states. | Compare two pages using the same variant and check record ranges, row order and page boundaries with a known dataset. |
| Text, dates and money | Text roles and field-specific display rules. Timestamped events use UTC storage and the chosen display zone. Calendar dates retain their day. Money retains its currency and uses the approved locale. | Follow a known value through a list, detail and report. Record the displayed result and the evidence for its storage or calculation. |
| Symmetry and rhythm | Named card/field groups, shared edges, gutters, content widths and breakpoints. | Comparable siblings align; intentional differences remain; text never shrinks to conceal fit failures. |
| Headers and footers | Shared frame, logo/icon treatment, navigation and responsive variants. | Consistent components and placement across templates. |
| Forms, charts and states | Labels/help/errors, legends, images/icons, dialogs, loading, empty, error and recovery treatments. | State-specific fit and meaning, including unresolved information versus failed reads. |

Symmetry applies to groups that should match. It does not force every card to one height or every table into one layout. The default existing-page **format review** preserves geometry. Broader **component alignment** requires approval of the exact spacing, dimensions, table or frame rules. Content, routes, icons, meaningful fills, validation, permissions and workflows stay protected.

Read the [consistency contract](skills/web-style-system/references/consistency.md) for the detailed rules.

Step 1 gives the owner concrete decisions to approve for each shared component and formatter. After approval, the same rules guide the build and each page check. [Owner guide](skills/web-style-system/references/component-standard.md) · [Illustrated Cedar Studio example (PDF)](docs/examples/cedar-studio/COMPONENT-DECISIONS.pdf)

## See the owner-facing documents

**Release · 0.3.1.** The application that informed the workflow is still being developed; its design, screens and audit documents are deliberately withheld. **Cedar Studio is an entirely fictional demonstration**, with synthetic data and a separate visual identity. The previously reviewed example PDFs retain their original Codex handoff labels; they are not evidence of a live Claude Code trial. Their illustrative approvals do not approve changes to another application. The release packet demonstrates the process; no demo website has been deployed.

These downloadable PDFs embed their media for offline reading, including on an iPhone. Their paper size is independent of the captured browser viewport. Select a preview to open its PDF.

| Define the standard | Audit the pages |
| --- | --- |
| [![Style Standard preview](docs/assets/sample01-preview.png)](docs/examples/cedar-studio/01-STYLE-STANDARD.pdf) | [![Page Audit preview](docs/assets/sample02-preview.png)](docs/examples/cedar-studio/02-PAGE-AUDIT.pdf) |

| Review the implementation | Prepare the release |
| --- | --- |
| [![Implementation Review preview](docs/assets/sample03-preview.png)](docs/examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf) | [![Simulated Release Handoff preview](docs/assets/sample04-preview.png)](docs/examples/cedar-studio/04-RELEASE-HANDOFF.pdf) |

## Try the fictional site locally

From your repository checkout, run:

```sh
npm run demo:site
```

Open the [Cedar Studio demo](http://127.0.0.1:4369/examples/cedar-studio/after/overview.html). Open the matching files under `before/` and `after/` to compare the same page, content and interactions. The demo includes Overview, Projects, Project details, Invoices and Studio settings. It has no backend, real accounts, financial transactions or persistence.

The [walkthrough](docs/examples/cedar-studio/README.md) connects the pages to the PDFs, selected style version and copyable prompts. The original deliberately contains presentation drift. These are teaching examples, not findings about an uninspected customer website.

## Evidence and capability limits

This is an **agent-operated skill**. The assistant needs permitted browser/repository tools to inspect the actual site. Source-only evidence cannot establish a rendered match. Unknown routes, inaccessible roles and unseen states remain gaps. The [compatibility guide](docs/AI-COMPATIBILITY.md) records the integration paths and what has or has not been tested.

The helpers provide inventories, validation, safe HTML/Markdown reports and optional PDF rendering. They do not independently crawl authenticated sites, store credentials, migrate application code or deploy changes. The consistency contract guides the agent's work; it does not make those scripts automatically discover or repair every inconsistency.

Optional specialist/plugin advice is recorded honestly. It grants no permission to install tools, upload application material, redesign workflows or publish. Project instructions govern branches, commits, releases and final acceptance.

## Develop and validate

```sh
npm test
npm run demo:build
python tools/build-demo-docs.py
```

The PDF build requires the optional Python dependencies and reviewed demo captures; it refuses missing evidence. See the [process guide](docs/README.md) for setup, [validation](VALIDATION.md) for exact results and limits, and [requirements](REQUIREMENTS.md) for the maintained scope. Repository security workflows validate contributions; the skill does not deploy applications automatically.

## Contributing and security

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Contributions use local validation and maintainer review; skill instructions and supporting Markdown receive the same scrutiny as executable helpers.

Report vulnerabilities privately using [SECURITY.md](SECURITY.md). Use reviewed releases and verify downloaded release assets against their published checksums. [Repository security checks](docs/REPOSITORY-SECURITY.md) cover CodeQL, dependency review, secret detection and ClamAV scans using free public-repository services. Updates require maintainer review; paid AI scanning and automatic deployment are not enabled.

## Join the discussion

Visit [GitHub Discussions](https://github.com/ThoseGormans/web-style-system/discussions) to ask questions, suggest features and share your experience with Web Style System. Start with the [welcome discussion](https://github.com/ThoseGormans/web-style-system/discussions/1) and introduce yourself.

Use **Q&A** for help, **Ideas** for suggestions, **Show and tell** for examples, and **General** for conversation. Discussion access follows the repository's visibility and access settings.

## Inspiration and credits

**Web Style System concept and development:** [David Gorman](https://www.linkedin.com/in/davidlgorman/).

**Unslopping inspiration:** [Damir Sokolovsky](https://x.com/heydamir), creator of the [unslop project](https://github.com/heydamir/unslop). His work on improving AI-generated interfaces helped inspire this initiative. See the [original README](https://github.com/heydamir/unslop/blob/main/README.md) and [CC BY 4.0 license](https://github.com/heydamir/unslop/blob/main/LICENSE).

Web Style System independently extends that inspiration into an application-wide process: define shared standards, audit each page, align approved components and maintain consistency as the application changes. It is **not affiliated with, endorsed by, or officially associated with Damir Sokolovsky or the unslop project**. Credit for the referenced work remains with its creator.

Unslop's CC BY 4.0 license does not automatically apply to independently developed Web Style System material. Any third-party material reused or adapted must retain its applicable attribution, license and modification notices. This project's license review did not import Unslop's implementation, skill instructions or examples.

## License and citation

Web Style System uses the [MIT License](LICENSE), copyright 2026 **David Gorman**. It permits use, modification and redistribution, including commercially, while retaining its copyright and license notices. Third-party components and embedded fonts retain their own rights and terms. See the [license review](docs/LICENSING.md) for the comparison with CC BY 4.0 and the project's selected terms.

The license and GitHub access settings are separate. Publishing this skill does not publish any application that uses it.

[CITATION.cff](CITATION.cff) contains the preferred citation metadata for **David Gorman's Web Style System**, its repository and version. GitHub uses this file to offer its **Cite this repository** feature. A citation is appreciated but is not an additional MIT license condition. The installable skill includes a copy of the license so its notice remains with the package.

## Buy me a tea

If you like Web Style System, you can [buy me a tea on Venmo](https://venmo.com/u/BeastISNT) at **@BeastISNT**. Thanks for supporting the project! ☕

<a href="https://venmo.com/u/BeastISNT"><img src="docs/assets/venmo-tea.jpg" alt="Venmo QR code for David Gorman, @BeastISNT" width="240"></a>
