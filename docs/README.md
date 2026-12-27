# The Web Style System process

[Install or update](INSTALLATION.md) · [Owner guide](BEGINNERS-GUIDE.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Developer guide](PROJECT.md)

When the same table looks different on two pages, which one should the next page use? Pick the example you prefer. Your assistant checks each accessible use of the table and applies only the fixes you approve.

Open your project and say **Start Web Style System.** Your assistant finds shared styles or continues your saved review. [First review](BEGINNERS-GUIDE.md#start-the-guided-review) · [AI setup](AI-COMPATIBILITY.md) · [Examples](EXAMPLES.md)

**Which review are you using?** The table describes the published workflow and existing four-phase reviews. [V12 in development](../skills/web-style-system/references/owner-flow.md) adds Independent Cross-Validation in Phase 4 and moves Release and Protect to Phase 5. New V12 reviews pause after local approval because the extra check is still in development. Your existing approvals and reports stay in place.

| Phase | What you see | What your assistant checks |
| --- | --- | --- |
| [1. Define](process/01-define.md) | A complete Visual Design Standards Guide in HTML and PDF with current and proposed pages side by side | Your running app, shared styles, repeated objects, exceptions and coverage gaps |
| [2. Audit](process/02-audit.md) | One summary of differences, their impact and any missing checks | Each accessible page and state against the approved guide and [private worksheet](OBJECT-WORKSHEET.md). The audit is read-only. |
| [3. Implement](process/03-implement.md) | Approved examples beside actual local results, plus test results and concerns | Every approved page, affected use of a shared style and selected fix |
| [4. Protect and release](process/04-release.md) | Proposed project rules, a private dashboard and [final results](FINAL-RESULTS.md) | Your accepted version, existing instructions and the outcome of any separately authorized release |

Phase 4 ends with a summary and links to a one-page overview PDF, the full report PDF and your dashboard. You get them automatically even when the work stays local or a release is blocked. The detailed audit, implementation review and technical release handoff stay private unless you ask for them.

## The three decisions that matter

1. **Choose the design.** Approve the package once or request adjustments. You get a revised version to review after changes. Say when to start the audit.
2. **Choose the local fixes.** After checking the accessible pages, your assistant asks once about eligible fixes. You decide what to authorize. Compare the local results before accepting them or requesting corrections.
3. **Decide what happens next.** Review proposed changes to project instructions. You can keep the work local. A release needs separate approval for the exact version, scope and destination under your project's rules.

You can request just one phase. You have the final say on how the site looks and feels. [Complete guided review](../skills/web-style-system/references/guided.md)

## What consistency means

Start with what people do on the page. Save and Cancel are both actions, but Save may need more emphasis. A button can be primary, secondary or destructive, and people should be able to tell when it's selected or disabled. Data, financial and compact tables can each have a distinct design, just as a report header can differ from the site's navigation. Name each variation, say where it belongs and link it to the component that renders it.

In Phase 1, compare two pages that use the same table. Do their borders, headers, rows and page controls match? Agree on how to display dates and money and what happens when someone saves, cancels or retries a form. The project keeps these decisions with the approved style version. [Owner guide](../skills/web-style-system/references/component-standard.md) · [Illustrative decisions PDF](examples/cedar-studio/COMPONENT-DECISIONS.pdf)

Decide which cards, columns, controls and page edges should line up and how their spacing changes on smaller screens. Compare them at the same screen size with similar content. A row of equal-height cards still needs room for a long label or an error message. Differences that serve another purpose or workflow may be intentional.

## Start with your application

Use the [installer for your version](INSTALLATION.md). For Phase 1 only, use the following request in Codex. [Repository instructions](../README.md)

> Use $web-style-system for Phase 1 only. Show me current and proposed pages in the HTML guide and PDF. Keep my approved exceptions, content and workflows. Show layout changes separately. Leave my application unchanged.

In Claude Code, use `/web-style-system` with the same request. Other assistants can read the skill files directly. [Load the shared skill](AI-COMPATIBILITY.md#assistants-without-a-skill-loader)

New handoffs use `AI-…` filenames. Earlier `CODEX-…` files, including the fictional samples, still work. If you switch assistants, the same approved version, decisions, coverage record and project permissions apply. [Sample handoffs](examples/cedar-studio/README.md#the-codex-handoffs) · [Skill instructions and evidence requirements](../skills/web-style-system/SKILL.md)

## Verify an individual page between edits

Phase 1 saves your preference for Verify after page edits when your project permits instruction changes. The assistant checks the setting again at the end of Phase 3. Both checks respect a saved choice to turn Verify off. Automatic checks need a working trigger.

With Verify on, once you've approved the relevant styles, the assistant compares each page it edits with the approved reference and shows you the two together. You can also ask for a one-time check with `$web-style-system verify`. Verify is read-only. Corrections need separate authorization.

You get an illustrated PDF, a short Markdown report and a structured record. Missing references and inaccessible states appear as gaps. You can repeat the check after a fix without starting another phase. [Page verification guide and prompts for Codex and Claude Code](PAGE-VERIFICATION.md)

## See the complete fictional example

Start with the **Cedar Studio showcase**. Compare proposed pages in the [design guide](examples/cedar-studio/showcase/visual-guide.pdf), then open the [one-page overview](examples/cedar-studio/showcase/overview.pdf) and [full report](examples/cedar-studio/showcase/final-report.pdf). Of 61 items that changed, 58 passed and three still need attention.

[Download the interactive examples](examples/cedar-studio/showcase/cedar-studio.zip). Unzip the folder and open `guide.html` or `dashboard.html`. For a closer look at one finding, [compare the “Botanical identity” link](examples/cedar-studio/owner-review/README.md) with its underlined reference.

The four **historical reports** below follow the [original Cedar Studio walkthrough](examples/cedar-studio/README.md) through a simulated release. That example shows the finished layout, including the fix for **Due this week** that remains open in the newer showcase.

| Define the style | Audit the pages |
| --- | --- |
| [![Style standard PDF preview](assets/sample01-preview.png)](examples/cedar-studio/01-STYLE-STANDARD.pdf) | [![Page audit PDF preview](assets/sample02-preview.png)](examples/cedar-studio/02-PAGE-AUDIT.pdf) |

| Implement and compare | Release handoff |
| --- | --- |
| [![Implementation review PDF preview](assets/sample03-preview.png)](examples/cedar-studio/03-IMPLEMENTATION-REVIEW.pdf) | [![Release handoff PDF preview](assets/sample04-preview.png)](examples/cedar-studio/04-RELEASE-HANDOFF.pdf) |

The application that inspired this skill is still in development. Its design, source code, account data and screenshots remain private. Cedar Studio uses fictional branding, custom demo pages and sample data. Its approvals are illustrative and its release is simulated.

## Rebuild the example documents

From the repository root, create an isolated Python environment and run the documentation builder. It uses reviewed browser screenshots of the fictional site. It neither crawls a site nor substitutes placeholders for missing images.

```sh
python -m venv .local/docs-venv
# Activate that environment using the command for your shell.
python -m pip install -r tools/requirements-docs.txt
python tools/build-demo-docs.py
```

The builder regenerates the four historical PDFs and their README thumbnails, then renders each PDF page. Inspect every rendered page before publishing. The newer showcase files are separate.

The Python packages are optional documentation tools. The installed skill's Node helpers need no runtime npm packages. `npm run demo:build` rebuilds the fictional HTML and CSS and preserves any reviewed audit ledger.

The historical demo uses a separate record format. The general validators cannot read that ledger. The [F-06 example](examples/cedar-studio/owner-review/README.md) uses `page-audit/1.0`.

For contribution checks and dependency updates, the repository uses a separate dependency lock for Linux CI. The PDF setup above works across platforms. [Repository security](REPOSITORY-SECURITY.md)

[Check later edits](PAGE-VERIFICATION.md) · [V11.4 validation](V11-4-VALIDATION.md) · [V11.3 validation](V11-3-VALIDATION.md) · [Security](../SECURITY.md) · [Discussions](PROJECT.md#join-the-discussion) · [Support the project](PROJECT.md#buy-me-a-tea)
