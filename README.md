# Web Style System

**V11.2 on develop** · Say “Start Web Style System” to review shared styles and CSS cleanup.
The assistant first shows the proposed standard, affected pages and open decisions.
[Owner guide](skills/web-style-system/references/central-styles.md) · [Style Health](docs/V11-2-KPI.md) · [Results and comparisons](docs/V11-2-VALIDATION.md)

[V10 enterprise governance](skills/web-style-system/references/enterprise.md) adds optional local policy reviews, separate application decisions, an executive dashboard and scoped offline exports. See [policy operations](docs/V10-POLICY.md), [measures](docs/V10-KPI.md) and [timing results](docs/V10-SCALE.md). Verified enterprise identity is unavailable. Fictional exercises grant no real authority.

[V9 local application management](skills/web-style-system/references/portfolio.md) adds optional registration, isolated evidence summaries and a read-only portfolio. [Try three fictional applications](examples/verify-v9/README.md), [preview shared standards](docs/V9-STANDARDS.md) or [inspect acceptance evidence](docs/V9-ACCEPTANCE.md). Standalone workflows remain available without registration.

[V7 usability review](docs/V7-USABILITY.md) adds optional task guidance, measured recommendations and owner decisions to the offline dashboard. Ask “Can these two lines safely fit on one?” or “Show the three most useful improvements.” [Enable the review on a disposable copy](skills/web-style-system/references/usability.md) or [replay the fictional study](examples/verify-v7/README.md). Suggestions never grant permission to change an application.

[V8 cross-platform review](skills/web-style-system/references/platforms.md) maps one task across web, iOS and Android. [Run the fictional exercise](examples/verify-v8/README.md) to inspect evidence gaps, compare outcomes and prepare separate native handoffs. [V8 functional acceptance](docs/V8-CLOSURE-ASSESSMENT.md) preserves deferred native verification and the outstanding performance and browser risks.

[V6 correction trials](docs/V6-CORRECTIONS.md) add scoped preview and automatic CSS repair. Installation leaves source writes off. See [correction metrics](docs/V6-METRICS.md).

[V5 continuous design governance](docs/V5-GOVERNANCE.md) is an explicit project choice within the existing four phases. Reuse scoped decisions after page edits, preserve raw results and keep developer corrections separate from owner choices. See the [disposable exercise](examples/verify-v5/README.md) and [verification record](VALIDATION.md).

[V4 verification](docs/V4-VERIFICATION.md) adds approved action pairs,
highlighted image differences and scoped accessibility observations.

Turn your website into an illustrated style guide and a matching stylesheet. Compare each page with the design you approved. Choose which differences to fix.

[Install the skill](#install-for-your-ai-assistant) · [Update an older copy](docs/BEGINNERS-GUIDE.md#update-an-existing-installation) · [See an example](docs/examples/cedar-studio/owner-review/README.md)

## Choose where to start

Open your project in Codex and paste the request that fits your goal. In Claude Code, start with `/web-style-system` instead of `Use $web-style-system`. [Other assistants](#use-another-ai-assistant)

| Goal | Request | What you get |
| --- | --- | --- |
| [Guided review](docs/BEGINNERS-GUIDE.md#start-the-guided-review) | `Use $web-style-system to guide me through the complete visual review.` | A proposal, an audit and local fixes as you approve each phase. Deployment needs separate approval. |
| [Phase 1 only](docs/BEGINNERS-GUIDE.md#expanded-phase-1-prompt) | `Use $web-style-system for Phase 1 only. Stop after the proposal.` | An illustrated PDF and matching CSS for review. The audit waits. |
| [Verify](#verify-a-page-after-editing) | `Use $web-style-system verify on the page I just edited.` | A read-only comparison with your approved styles. Missing evidence stays visible. |

**[Cedar Studio F-06](docs/examples/cedar-studio/owner-review/README.md) · LINK-01** · Projects / first project link / default view

“Botanical identity” looks like plain text. An underline helps readers see which name opens the project.

**Recommendation** · Underline the link and use the existing green. Keep the 16 px label and its project.html destination.

Select the change, request a revision or defer it. Implementation needs separate approval.

**Update notice** · An earlier version interrupted reviews. Back up that copy before you [reinstall from `main`](docs/BEGINNERS-GUIDE.md#update-an-existing-installation). Keep your project's saved decisions and reports.

<p align="center"><img src="docs/assets/hero.svg" alt="Web Style System: one visual language, every page" width="1040"></p>

## Overview

I built this because I kept fixing the same details on different pages. I'd get the Save button right on one form, then find a smaller label on the next. I wanted Codex to remember what I'd already approved and show me when something changed. [David Gorman](https://www.linkedin.com/in/davidlgorman/)

## Contents

- [Owner's guide](docs/BEGINNERS-GUIDE.md#start-the-guided-review) · [4 phases](#one-standard-four-clear-phases) · [60-second video](#watch-the-process-in-60-seconds)
- [Installation](#install-for-your-ai-assistant) · [Codex](#install-in-codex) · [Claude Code](#install-in-claude-code) · [Other assistants](#use-another-ai-assistant) · [Updates](docs/BEGINNERS-GUIDE.md#update-an-existing-installation)
- [Start a review](#start-with-a-clear-request) · [Verify a page after editing](#verify-a-page-after-editing) · [What gets checked](#what-consistency-includes)
- [Sample PDFs](#see-the-owner-facing-documents) · [Run the demo](#try-the-fictional-site-locally) · [What the evidence shows](#evidence-and-capability-limits)
- [Development](#develop-and-validate) · [Contributing](#contributing-and-security) · [Security checks](docs/REPOSITORY-SECURITY.md) · [Discussions](#join-the-discussion)
- [Credits](#inspiration-and-credits) · [License and citation](#license-and-citation) · [Buy me a tea](#buy-me-a-tea)

## Install for your AI assistant

**Use `main` for all installs and updates.** You'll need a coding assistant, any subscription it requires and permission to open the project and site you want to review.

The bundled installers and JavaScript helpers require Node.js 22 or later. They have no npm dependencies. To generate PDFs, you'll also need Python and the optional packages in the [process guide](docs/README.md).

1. On GitHub, select [`main`](https://github.com/ThoseGormans/web-style-system/tree/main), choose **Code → Download ZIP** and extract the folder. If you use Git, switch to `main` in your Web Style System checkout and pull the latest changes.
2. Review that copy. It should include the [implementation evidence guide](skills/web-style-system/references/implementation-evidence.md). For an existing installation, follow the [update guide](docs/BEGINNERS-GUIDE.md#update-an-existing-installation) first.
3. Open a terminal in the Web Style System folder and use the installer for [Codex](#install-in-codex), [Claude Code](#install-in-claude-code) or [another assistant](#use-another-ai-assistant). Then open a fresh chat in your application project and confirm which copy the assistant loaded.

<details>
<summary>Historical installation tests for v0.3.1</summary>

These commands document a Windows installation test of `v0.3.1`, an earlier release that predates the guided review. They require Node.js 22.20+ and Skills CLI 1.9.1. Use the installers from `main` for the current workflow. [Skills CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

| Assistant | Command tested in a fresh project | Stage 1 request for that release |
| --- | --- | --- |
| Codex | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent codex --copy` | `Use $web-style-system for Stage 1 only.` |
| Claude Code | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent claude-code --copy` | `/web-style-system Stage 1 only.` |
| Cursor | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent cursor --copy` | Ask the agent to use `web-style-system` for Stage 1 only. |
| GitHub Copilot | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent github-copilot --copy` | Ask the coding agent to use `web-style-system` for Stage 1 only. |
| Gemini CLI | `npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --skill web-style-system --agent gemini-cli --copy` | Run `/skills list`, then ask to use `web-style-system` for Stage 1 only. |

The list command shows the contents of that release without installing it.

```sh
npx skills@1.9.1 add ThoseGormans/web-style-system@v0.3.1 --list
```

Check the CLI's destination summary before confirming an install. It can replace a skill with the same name. Without `--global` it installs in the current project. The bundled installers refuse to overwrite an existing folder. [Agent directory reference](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

All five commands delivered the 35-file skill for `v0.3.1`, and the installed helpers ran successfully. The tests left existing global installations intact. They covered installation and helper execution only. [AI compatibility and live testing](docs/AI-COMPATIBILITY.md)

</details>

## Install in Codex

From the root of your Web Style System checkout, check that `skills/web-style-system/references/implementation-evidence.md` is present. Replace the example destination with a new folder in your Codex skills directory, or use the full path to `.agents/skills/web-style-system` in your application project. The dry run shows where the files will go.

```sh
node skills/web-style-system/scripts/install-codex.mjs --help
node skills/web-style-system/scripts/install-codex.mjs --dest /YOUR/CODEX/SKILLS/web-style-system --dry-run
node skills/web-style-system/scripts/install-codex.mjs --dest /YOUR/CODEX/SKILLS/web-style-system
```

The installer copies the whole skill folder and stops if the destination already exists. It leaves your application source alone.

Start a new Codex session and begin your request with `Use $web-style-system …`. The included `agents/openai.yaml` controls how the skill appears in Codex.

## Install in Claude Code

For one project, set the destination to the full path of its `.claude/skills/web-style-system` folder. For a personal installation, use `~/.claude/skills/web-style-system`, replacing the tilde with the path to your home folder.

```sh
node skills/web-style-system/scripts/install-claude.mjs --dest /YOUR/PROJECT/.claude/skills/web-style-system --dry-run
node skills/web-style-system/scripts/install-claude.mjs --dest /YOUR/PROJECT/.claude/skills/web-style-system
```

Open a local Claude Code session in your project and enter `/web-style-system`. Claude.ai, Cowork and cloud sessions have separate setups. [Claude Code skill locations and commands](https://code.claude.com/docs/en/skills)

The Codex and Claude Code installers copy the same instructions, references, scripts and license to a new folder. They leave your project's instructions and browser setup alone. [Installation paths and tested capabilities](docs/AI-COMPATIBILITY.md)

## Use another AI assistant

If your assistant loads skills from a folder, replace the example destination with the full path recommended by that assistant.

```sh
node skills/web-style-system/scripts/install-skill.mjs --dest /YOUR/ASSISTANT/SKILLS/web-style-system --dry-run
node skills/web-style-system/scripts/install-skill.mjs --dest /YOUR/ASSISTANT/SKILLS/web-style-system
```

Otherwise, give your assistant access to the whole skill folder. Ask it to read [`SKILL.md`](skills/web-style-system/SKILL.md) and the guidance for your phase, then tell you which tools it can use. [Copy the loading prompt](docs/AI-COMPATIBILITY.md#assistants-without-a-skill-loader)

Check file, browser, terminal and PDF access in the session you plan to use. A chat-only assistant can work from examples you provide. A live page comparison requires a browser, and inspecting a PDF requires a way to render its pages.

## Start with a clear request

Open your application project and paste this into **Codex chat**. In Claude Code, begin with `/web-style-system`.

```text
Use $web-style-system to guide me through the complete visual review of this
project. Show me the illustrated proposal, then walk me through the
Phase 1 choices. Preserve the wording and workflows. Use my approved choices to
audit the pages automatically. Give me one summary before I decide on Phase 3.
```

Open `STYLE-STANDARD.pdf` to see the proposal. The matching `proposed.css` contains the exact style rules. As you review each choice, you can say “Approve this for entry forms,” “Show me a different option,” “Keep the existing exception,” or “Leave this for later.”

The assistant revises both files and asks whether you approve that version and want to start the audit. Phase 2 preserves your choices. It finishes the available checks before asking any questions together. You get one summary and decide whether to authorize local fixes. Once you approve a transition, the assistant continues without asking you to paste another prompt. [Walk through the decisions](docs/BEGINNERS-GUIDE.md#start-the-guided-review)

To stop after the style proposal, ask for Phase 1 only. Earlier prompts that say “Stage 1” still work. If the site requires sign-in, ask for a browser handoff so you can sign in yourself. [Phase 1 prompt with sign-in guidance](docs/BEGINNERS-GUIDE.md#2-paste-this-basic-phase-1-prompt)

```text
Use $web-style-system for Phase 1 only on my existing website.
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

For a smaller review, say “Limit Phase 1 to the invoice list and detail pages.” If you only have a URL, say “Review the authorized site visually and mark source bindings unverified.” The report lists what the assistant could inspect. Once you approve the PDF and stylesheet version, you can request the Phase 2 audit. [Phase 1 procedure](skills/web-style-system/references/phase-one-source-and-visual.md) · [Phase templates](skills/web-style-system/templates)

## Verify a page after editing

**Start here** · [Set up Verify and check the trigger](skills/web-style-system/references/verify-runtime.md) · [Run the fictional trial](examples/verify-v2/README.md) · [Test evidence](VALIDATION.md)

The [V3 dashboard](docs/PAGE-VERIFICATION.md#open-the-v3-dashboard) shows the latest result, affected pages, missing checks, repeated problems and next actions. Open `.local/web-style-system/v2/dashboard.html` after an edit. Refresh an open tab to see a new result. [Explore ten fictional edits](examples/verify-v3/README.md).
An edit without current rendered evidence stays open. Your visual approval remains separate.

The V2 verifier can check affected pages through a local watcher or supported project hooks. Suppose a shared table header switches from 16 px to 14 px. The assistant checks the pages that use it and shows the **Approved reference** beside **After this edit**. It includes **Before this edit** when a comparable capture is available and lists any pages or states it couldn't check.

Phase 1 saves a preference by default when the project allows instruction changes. This includes “Phase 1 only.” The assistant respects any saved choice to turn it off.

The assistant usually saves the setting in `AGENTS.md` for Codex or `CLAUDE.md` for Claude Code. A saved instruction alone cannot prove that a check ran. You can also request setup directly.

> Use $web-style-system to turn on Verify after every page edit for this project.

At the end of Phase 3, you get a side-by-side review of fixes and remaining differences. The assistant checks the setting again. It restores a missing rule only if permitted and reports where it saved the setting.

Say **“Turn off Verify after page edits”** to keep checks on demand. That choice survives a Phase 1 restart and the Phase 3 handoff. Say “Turn on Verify after page edits” to restore the preference. For a one-time review, use `$web-style-system verify` in Codex or `/web-style-system verify` in Claude Code. [Manage Verify after page edits](docs/PAGE-VERIFICATION.md#manage-verify-after-page-edits)

<a id="one-standard-four-clear-stages"></a>

## One standard, four clear phases

[![Guided workflow. Approve the revised style to start the audit, approve selected fixes to begin local work, then review the result and decide separately whether to deploy.](docs/assets/guided-owner-workflow.png)](docs/assets/guided-owner-workflow.png)

| Phase | What happens | Owner document | Example handoff |
| --- | --- | --- | --- |
| 1 · Define | The assistant compares your source with the running site. You review the examples and gaps, then approve a specific version of the guide and stylesheet. | [Style Standard PDF](docs/examples/cedar-studio/01-STYLE-STANDARD.pdf) | [Audit prompt](docs/examples/cedar-studio/01-CODEX-AUDIT-PROMPT.md) |
| 2 · Audit | The assistant checks each page, component and state in scope from top to bottom against that version. One summary explains the standards, concerns, gaps and proposed use of one shared stylesheet. | [Page Audit PDF](docs/examples/cedar-studio/02-PAGE-AUDIT.pdf) | [Implementation prompt](docs/examples/cedar-studio/02-CODEX-IMPLEMENTATION-PROMPT.md) |
| 3 · Implement | You choose the fixes. The assistant applies them locally, compares the results with the approved design and confirms the [Verify setting for future edits](#verify-a-page-after-editing). | [Implementation Review PDF](docs/examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf) | [Release prompt](docs/examples/cedar-studio/03-CODEX-RELEASE-PROMPT.md) |
| 4 · Release | You authorize deployment separately. The assistant checks that the intended version is available at the agreed destination and records your acceptance or any recovery work. | [Release Handoff PDF](docs/examples/cedar-studio/04-RELEASE-HANDOFF.pdf) | [Continuation prompt](docs/examples/cedar-studio/04-CODEX-CONTINUATION-PROMPT.md) |

If a required check blocks quality assurance (QA), the report shows the gap and the next corrective step. You can still review the report. Once the work qualifies for QA, you decide whether to deploy that version and scope to the named environment.

Each report separates observations, proposals, approvals and verified results. You have the final say on how the pages look and work.

The handoff records your decisions for the next phase. New files use `AI-…` names. The `CODEX-…` names in the older examples still work. If you switch assistants, the same approved version, decisions and permissions apply.

## Watch the process in 60 seconds

[![Watch the Web Style System explainer](docs/video/preview.png)](docs/video/web-style-system-linkedin-60s.mp4)

The 1080p video follows the fictional Cedar Studio site through all 4 phases and opens a sample review PDF. It includes synthetic narration, original instrumental music and on-screen explanations. [Watch or download the LinkedIn MP4](docs/video/web-style-system-linkedin-60s.mp4)

[Spoken-word captions](docs/video/web-style-system-linkedin-60s.srt) · [Narration script](docs/video/NARRATION.md) · [Silent version](docs/video/web-style-system-60s.mp4) · [Editable source and build instructions](tools/video/VIDEO-BUILD.md)

## What consistency includes

| Element | What you approve | What the assistant checks |
| --- | --- | --- |
| Brand and theme | Colors for backgrounds, accents and status messages. Contrast requirements for each theme. | Does each color serve its intended purpose? |
| Typography | Heading levels H1, H2 and H3. Font, weight, line height and one body size for ordinary text, including table, chart, form and button labels. You can name exceptions. | Does a heading introduce a section? Is the rendered text the right size, legible and free of clipping? |
| Controls and links | Primary, secondary and destructive actions. Selected, disabled and focus states. | Can you recognize a link, tell which buttons are available and see that Cancel is an enabled secondary action? |
| Tables and pagination | Borders, headers, rows, totals and alignment for each table type. Default page size, size choices and navigation states. | Do two pages using the same table style match? With known records, are the ranges, row order and page boundaries correct? |
| Text, dates and money | Formats for each field. Store event times in UTC and display them in the chosen time zone. Keep calendar dates on the same day and format each amount in its own currency for the approved locale. | Does a known value agree across a list, detail view and report? What evidence supports how it's stored or calculated? |
| Spacing and alignment | Which cards or fields should line up and how widths and gaps change across screen sizes. | Do related elements align and fit at the approved text size? |
| Headers and footers | Logo, icons and navigation for each layout and screen size. | Does a repeated header or footer keep the same placement across pages? |
| Forms, charts and feedback | Labels, help text, errors, legends, images, icons and dialogs. Loading, empty and recovery states. | Does each state fit? Can you tell when a value is unknown or a request has failed? |

Two pages that use the same table should look and behave alike. A financial report can still have its own table design. You decide which elements should match and which differences serve a purpose.

On an existing page, the default *format review* preserves the layout. To change spacing, dimensions, table structure or the page frame, approve the specific *component alignment* rules first. Both modes protect your content, icons, meaningful background colors, routes, validation, permissions and workflows. [Scope and consistency rules](skills/web-style-system/references/consistency.md)

For examples of the decisions you'll make in Phase 1, see the [component guide](skills/web-style-system/references/component-standard.md) and [illustrated Cedar Studio worksheet (PDF)](docs/examples/cedar-studio/COMPONENT-DECISIONS.pdf).

## See the owner-facing documents

I'm still working on the application that inspired this skill, so I'm keeping its design, screenshots and audit reports private. I created Cedar Studio as a fictional site with its own design and sample data.

The [current F-06 example](docs/examples/cedar-studio/owner-review/README.md) uses the standard page audit format.

The 4 PDFs below come from release 0.3.1 and use the original Codex filenames. The approvals apply only to the example. The release is simulated, and the example doesn't document a live Claude Code trial.

Select a preview to open the PDF. The images are embedded, so you can read it offline on a computer or phone, including an iPhone. The page size can differ from the browser size used for the screenshots.

| Define the standard | Audit the pages |
| --- | --- |
| [![Style Standard preview](docs/assets/sample01-preview.png)](docs/examples/cedar-studio/01-STYLE-STANDARD.pdf) | [![Page Audit preview](docs/assets/sample02-preview.png)](docs/examples/cedar-studio/02-PAGE-AUDIT.pdf) |

| Review the implementation | Prepare the release |
| --- | --- |
| [![Implementation Review preview](docs/assets/sample03-preview.png)](docs/examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf) | [![Simulated Release Handoff preview](docs/assets/sample04-preview.png)](docs/examples/cedar-studio/04-RELEASE-HANDOFF.pdf) |

## Try the fictional site locally

Start the demo from the root of your Web Style System checkout.

```sh
npm run demo:site
```

Choose Overview, Projects, Project details, Invoices or Studio settings. The matching pages in `before/` and `after/` use the same content and interactions. Try comparing the Invoices table in both versions. [Open Cedar Studio locally](http://127.0.0.1:4369/examples/cedar-studio/after/overview.html)

The original pages have deliberate inconsistencies. The demo runs without a backend or real accounts. It saves no changes and processes no payments. The walkthrough links each phase to its style version, PDF and prompt. [Cedar Studio walkthrough](docs/examples/cedar-studio/README.md)

## Evidence and capability limits

To say a page matches, the assistant needs both the approved reference and the rendered page. A font size in the source can be overridden in the browser. And a shared header can look right on one page and wrap on another. The report lists pages, roles and states the assistant couldn't inspect. [Tested environments and access requirements](docs/AI-COMPATIBILITY.md)

The assistant needs permission and tools to inspect the repository and navigate the site. Bundled scripts organize the inventory, validate records and generate HTML, Markdown and optional PDF reports. The scripts don't sign in, store credentials, crawl private pages, rewrite your application or deploy it.

The assistant records any advice from specialists or plugins. Your project's permissions still govern tool installation, uploads, workflow changes, branches, commits and releases. You decide whether to accept the result.

## Develop and validate

Run both test suites in an isolated copy from the repository root. See the [test setup](CONTRIBUTING.md#validate-locally) for prerequisites.

```sh
node --test
python -m unittest discover -s tests -p "*_test.py"
```

To rebuild the fictional example, use the same isolated copy.

```sh
npm run demo:build
python tools/build-demo-docs.py
```

The PDF build requires the optional Python packages and reviewed demo screenshots. If evidence is missing, the build stops. [Build instructions](docs/README.md) · [Test results and limitations](VALIDATION.md) · [Project requirements](REQUIREMENTS.md)

## Contributing and security

Test your changes locally before opening a pull request. The maintainer reviews skill instructions and Markdown as closely as executable code because they guide what an assistant does. [Contribution guide](CONTRIBUTING.md)

Report vulnerabilities privately. If you download a release asset, check it against the published checksum. This public repository uses free CodeQL, dependency, secret and ClamAV checks. Paid AI scanning and automatic deployment are off. [Security policy](SECURITY.md) · [Repository security checks](docs/REPOSITORY-SECURITY.md)

## Join the discussion

I'd like to hear which inconsistencies the review caught and which ones you spotted yourself. If you can share a fictional or sanitized example, include the assistant you used and what you expected to see. [GitHub Discussions](https://github.com/ThoseGormans/web-style-system/discussions) · [Introduce yourself](https://github.com/ThoseGormans/web-style-system/discussions/1)

Choose Q&A for help, Ideas for suggestions, Show and tell for examples or General for conversation. The repository's access settings also apply to Discussions.

## Inspiration and credits

[David Gorman](https://www.linkedin.com/in/davidlgorman/) designed and developed Web Style System.

My work on consistency across pages took inspiration from [Damir Sokolovsky](https://x.com/heydamir) and his [unslop project](https://github.com/heydamir/unslop) for improving AI-generated interfaces. [Unslop README](https://github.com/heydamir/unslop/blob/main/README.md) · [CC BY 4.0 license](https://github.com/heydamir/unslop/blob/main/LICENSE)

Web Style System is independent of Damir Sokolovsky and unslop. Neither is affiliated with or endorses this project. The licensing review compared their terms without importing unslop's code, skill instructions or examples.

Unslop's CC BY 4.0 terms apply to its own work. If you reuse or adapt third-party material, keep the required credit, license and notices of changes.

## License and citation

Web Style System is copyright 2026 David Gorman. You can use, modify and redistribute it, including commercially, under the MIT License. Keep the copyright and license notices with the work. The skill includes a copy of the license. Third-party components and embedded fonts have their own terms. [MIT License](LICENSE) · [License review and comparison with CC BY 4.0](docs/LICENSING.md)

GitHub settings control access to a repository. Publishing the skill leaves your own application's visibility and permissions up to you.

If you'd like to credit the project, GitHub's **Cite this repository** option includes the author, version and repository. Citation is optional under MIT. [CITATION.cff](CITATION.cff)

## Buy me a tea

If Web Style System saved you a few rounds of edits, you can [buy me a tea on Venmo](https://venmo.com/u/BeastISNT) at **@BeastISNT**. Thank you for supporting the project.

<a href="https://venmo.com/u/BeastISNT"><img src="docs/assets/venmo-tea.jpg" alt="Venmo QR code for David Gorman, @BeastISNT" width="240"></a>
