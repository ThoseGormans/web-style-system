# The Web Style System process

**Agree on the standard. Find the drift. Apply the approved changes. Verify the release.**

For your first run, open the owner walkthrough. It includes a prompt for the complete process, sign-in options and examples of how to approve, revise or defer a choice. [Owner walkthrough](BEGINNERS-GUIDE.md#start-the-guided-review) · [AI setup](AI-COMPATIBILITY.md)

Web Style System gives the owner a visual document at each stage and gives the assistant a precise handoff for the next one. It helps repeated AI-assisted edits remain consistent across a website without redesigning the application's workflows.

[![Review the proposed style, approve the audit, select fixes for local implementation, then decide separately whether to deploy.](assets/guided-owner-workflow.png)](assets/guided-owner-workflow.png)

| Stage | What the owner reviews | What the assistant receives | Guide |
| --- | --- | --- | --- |
| **1. Define** | Brand colors and usage, text hierarchy, component specimens, symmetry rules and annotated example pages | A versioned style pack and a prompt for the page audit | [Define the style](process/01-define.md) |
| **2. Audit** | Affected pages, object-level mismatches, severity, coverage and decisions still needed | A finding ledger and a scoped implementation prompt bound to the selected style version | [Audit the pages](process/02-audit.md) |
| **3. Implement** | The approved reference beside the local result, changes by finding, checks and remaining gaps | A tested change set and a release-preparation prompt | [Implement and compare](process/03-implement.md) |
| **4. Release** | The authorized destination, source/deployment identity, availability and open acceptance items | A release record and maintenance handoff | [Release and maintain](process/04-release.md) |

Each stage produces a PDF that can be opened offline on a phone. The browser captures can be desktop or mobile; the PDF itself uses a readable report layout. HTML, CSS and machine-readable records remain available for close inspection.

At Step 1, review the whole table and its paginator on different pages, agree how dates and money display, and specify what should happen when someone saves, cancels or retries a form. The application repository keeps these decisions with the approved style version for later checks. [Owner guide](../skills/web-style-system/references/component-standard.md) · [Illustrative decisions PDF](examples/cedar-studio/COMPONENT-DECISIONS.pdf)

## Verify an individual page between edits

After Step 1 is approved, enter `$web-style-system verify` while working on a page. The assistant uses the current page and the project's approved rule version. Verification is read-only unless you explicitly authorize scoped corrections.

The [page-verification guide](PAGE-VERIFICATION.md) includes copyable Codex/Claude prompts, report contents and how to repeat the check after a correction. It produces an illustrated page-verification PDF, a concise Markdown report and a structured record; missing references or inaccessible states remain unverified. This is a mode within the existing skill, not a fifth release stage.

## Rebuild the example documents

For contribution checks and dependency updates, see [repository security](REPOSITORY-SECURITY.md). The Linux CI audit lock is separate from cross-platform PDF setup below.

The checked-in screenshots are reviewed, fictional browser captures. The documentation builder uses them; it does not crawl a site or replace missing screenshots with placeholders. For an isolated Python environment:

```sh
python -m venv .local/docs-venv
# Activate that environment using the command for your shell, then:
python -m pip install -r tools/requirements-docs.txt
python tools/build-demo-docs.py
```

Run these commands from the repository root. They rebuild the four example PDFs and their README thumbnails, then render the pages for document checks. Inspect every newly rendered page before publishing. The optional Python packages are documentation-build dependencies; the installed skill's Node helpers require no runtime npm packages. `npm run demo:build` regenerates the fictional HTML/CSS but preserves an existing reviewed audit ledger. Its custom example manifests are not inputs to the generic inventory or page-audit validators.

## See the complete fictional example

[Cedar Studio](examples/cedar-studio/README.md) is a fictional creative-project workspace. It demonstrates page titles, dashboards, project cards, data tables, invoice/report tables, forms, buttons and the shared header/footer. It includes an intentionally inconsistent baseline and a version aligned to its example style pack.

| Define the style | Audit the pages |
| --- | --- |
| [![Style standard PDF preview](assets/sample01-preview.png)](examples/cedar-studio/01-STYLE-STANDARD.pdf) | [![Page audit PDF preview](assets/sample02-preview.png)](examples/cedar-studio/02-PAGE-AUDIT.pdf) |

| Implement and compare | Release handoff |
| --- | --- |
| [![Implementation review PDF preview](assets/sample03-preview.png)](examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf) | [![Release handoff PDF preview](assets/sample04-preview.png)](examples/cedar-studio/04-RELEASE-HANDOFF.pdf) |

**Privacy note:** The application used during development of this skill is still being worked on and is not shown here. These public examples use fictional branding, synthetic content and purpose-built demonstration pages. They do not reveal a private application's design, source, account data or screenshots. Example approvals are illustrative; the example release is simulated and does not deploy anything.

## The three decisions that matter

To walk through these decisions one at a time, ask for the [complete guided review](../skills/web-style-system/references/guided.md). You receive each full PDF before discussing its individual choices and a revised package before approving the next phase.

1. **Select the standard.** The owner chooses the version and approves individual rules or records exceptions. A common value observed on the current site is not automatically an approved design.
2. **Authorize the changes.** An audit reports what differs. It does not grant permission to edit source, change layout, create a branch or publish.
3. **Authorize the release.** Passing local checks does not grant permission to push or deploy. The target project's own rules control the destination and release scope.

The owner keeps final visual and usability acceptance throughout. A PDF, a screenshot similarity score or a successful build is evidence, not acceptance.

## What consistency means

The standard defines **semantic roles**, not one appearance for every object. Primary, secondary, destructive, selected and disabled buttons remain distinguishable. Data, financial and compact tables may have approved variants. Global navigation and report headers serve different purposes. All variants need names, usage rules and bindings to real components.

Symmetry is equally specific: identify which cards, columns, controls or page edges should align; define the shared spacing and responsive behavior; then check them under comparable content and viewport conditions. Equal boxes must not clip longer text or hide an error. A different workflow or content purpose is not a visual defect by itself.

## Start with your application

Install the skill using the [repository instructions](../README.md), then ask your assistant. In Codex:

> Use $web-style-system for Stage 1. Review this application's existing branding and real components. Propose a versioned style standard covering typography, color usage, buttons, links, tables, headers, footers and named symmetry groups. Preserve workflows, copy, icons and data. Produce the human PDF and a project-filled AI prompt for Stage 2. Record the allowed properties and keep unapproved layout changes separate.

In Claude Code, use `/web-style-system` with the same request. For another assistant, [load the shared skill](AI-COMPATIBILITY.md#assistants-without-a-skill-loader) before starting. New runs use `AI-…` handoff names; earlier `CODEX-…` names and the fictional samples remain compatible. The same selected version, decisions, coverage evidence and project authorization apply in every client.

See the [ready-to-read sample handoffs](examples/cedar-studio/README.md#the-codex-handoffs) before starting. The generic [skill contract](../skills/web-style-system/SKILL.md) defines the execution details and evidence limits.
