# The Web Style System process

[Install or update](INSTALLATION.md) · [Owner guide](BEGINNERS-GUIDE.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Developer guide](PROJECT.md)

**Start Web Style System.** Your assistant finds shared styles and continues your review.
[See examples](EXAMPLES.md) · [See the worksheet](OBJECT-WORKSHEET.md) · [V11.4 validation](V11-4-VALIDATION.md) · [V11.3 validation](V11-3-VALIDATION.md)

[Check later edits](PAGE-VERIFICATION.md) · [Security](../SECURITY.md) · [Discussions](PROJECT.md#join-the-discussion) · [Support the project](PROJECT.md#buy-me-a-tea)

When the same table looks different on two pages, which one should the next page use? With Web Style System, you choose a reference from your site, review the proposed styles and see where the pages differ. Your assistant applies the fixes you approve while preserving how the site works.

If this is your first review, the owner walkthrough gives you a prompt to get started, sign-in options and examples of how to approve, revise or defer a choice. [Owner walkthrough](BEGINNERS-GUIDE.md#start-the-guided-review) · [AI setup](AI-COMPATIBILITY.md)

[![Review the proposed style, approve the audit, select fixes for local implementation, then decide separately whether to deploy.](assets/guided-owner-workflow.png)](assets/guided-owner-workflow.png)

| Phase | What you see | What the assistant keeps for the next phase | Guide |
| --- | --- | --- | --- |
| 1. Define | Annotated examples of your colors, text styles, controls and layout, with rules for what should line up | The approved stylesheet, page and object worksheet, choices and exceptions | [Define the style](process/01-define.md) |
| 2. Audit | Which elements differ from the approved design, how much it matters and which pages still need review | A record of each finding and a plan for the fixes you select, tied to the approved version | [Audit the pages](process/02-audit.md) |
| 3. Implement | The approved design beside each local result, with the fixes, test results and gaps | The tested changes and a prompt to prepare a release | [Implement and compare](process/03-implement.md) |
| 4. Release and protect | A private dashboard, proposed instruction changes and any verified release | Approved project rules and comparison history | [Release and maintain](process/04-release.md) |

Each phase includes a PDF you can open offline on your phone. Desktop and mobile screenshots appear in a readable report layout. You can also inspect the HTML, stylesheet and structured records.

## The three decisions that matter

In a guided review, you see the full Phase 1 proposal before discussing its choices. Phase 2 gives you one summary after the accessible checks finish, with the full audit report available on request. The assistant revises the package to reflect your decisions and asks before moving on. [Complete guided review](../skills/web-style-system/references/guided.md)

1. Choose the style standard. Approve a specific version, the rules that apply and any exceptions. A style you see often on the site still needs your approval.
2. Choose the fixes. The audit is read-only. You decide which changes the assistant may make to the application and its layout. Branches and publication require their own authorization.
3. Decide whether to release. If local checks block quality assurance (QA), the report shows the next corrective step. Once eligible, the assistant asks separately about deploying the exact version and scope to the named QA environment. Your project’s rules govern the scope, push and deployment.

Once you approve a transition, the assistant uses the saved handoff to continue. You can also request just one phase. Test results, screenshots and similarity scores help you judge the work. You have the final say on how the site looks and feels.

## What consistency means

Start with what people do on the page. Save and Cancel are both actions, but Save may need more emphasis. A button can be primary, secondary or destructive, and people should be able to tell when it's selected or disabled. Data, financial and compact tables can each have a distinct design, just as a report header can differ from the site's navigation. Name each variation, say where it belongs and link it to the component that renders it.

In Phase 1, compare two pages that use the same table. Do their borders, headers, rows and page controls match? Agree on how to display dates and money and what happens when someone saves, cancels or retries a form. The project keeps these decisions with the approved style version. [Owner guide](../skills/web-style-system/references/component-standard.md) · [Illustrative decisions PDF](examples/cedar-studio/COMPONENT-DECISIONS.pdf)

Decide which cards, columns, controls and page edges should line up and how their spacing changes on smaller screens. Compare them at the same screen size with similar content. A row of equal-height cards still needs room for a long label or an error message. Differences that serve another purpose or workflow may be intentional.

## Start with your application

Use the [installer for your version](INSTALLATION.md). For Phase 1 only, use the following request in Codex. [Repository instructions](../README.md)

> Use $web-style-system for Phase 1 only. Review this application's existing branding and real components. Propose a versioned style standard covering typography, color usage, buttons, links, tables, headers, footers and named symmetry groups. Preserve workflows, copy, icons and data. Produce the human PDF and a project-filled AI prompt for Phase 2. Record the allowed properties and keep unapproved layout changes separate.

In Claude Code, use `/web-style-system` with the same request. Other assistants can read the skill files directly. [Load the shared skill](AI-COMPATIBILITY.md#assistants-without-a-skill-loader)

New handoffs use `AI-…` filenames. Earlier `CODEX-…` files, including the fictional samples, still work. If you switch assistants, the same approved version, decisions, coverage record and project permissions apply. [Sample handoffs](examples/cedar-studio/README.md#the-codex-handoffs) · [Skill instructions and evidence requirements](../skills/web-style-system/SKILL.md)

## Verify an individual page between edits

Phase 1 enables Verify after page edits when your project permits instruction changes. The assistant checks the setting again at the end of Phase 3. Both checks respect a saved choice to turn Verify off.

With Verify on, once you've approved the relevant styles, the assistant compares each page it edits with the approved reference and shows you the two together. You can also ask for a one-time check with `$web-style-system verify`. Verify is read-only. Corrections need separate authorization.

You get an illustrated PDF, a short Markdown report and a structured record. Missing references and inaccessible states appear as gaps. You can repeat the check after a fix without starting another phase. [Page verification guide and prompts for Codex and Claude Code](PAGE-VERIFICATION.md)

## See the complete fictional example

Start with [F-06 in the current audit format](examples/cedar-studio/owner-review/README.md). Compare “Botanical identity” with the underlined green link in the reference. Would you select this change, request a revision or defer the choice?

The 4 historical reports below show all phases for Cedar Studio, a fictional workspace for creative projects. Compare its original pages with the revised design to see what changed in the dashboard, page titles, project cards, tables, invoices and reports. The examples also cover forms, buttons and the shared header and footer. [Open Cedar Studio](examples/cedar-studio/README.md)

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
# Activate that environment using the command for your shell, then:
python -m pip install -r tools/requirements-docs.txt
python tools/build-demo-docs.py
```

The builder regenerates the four example PDFs and their README thumbnails, then renders each PDF page. Inspect every rendered page before publishing.

The Python packages are optional documentation tools. The installed skill's Node helpers need no runtime npm packages. `npm run demo:build` rebuilds the fictional HTML and CSS and preserves any reviewed audit ledger.

The historical demo uses a separate record format. The general validators cannot read that ledger. The [F-06 example](examples/cedar-studio/owner-review/README.md) uses `page-audit/1.0`.

For contribution checks and dependency updates, the repository uses a separate dependency lock for Linux CI. The PDF setup above works across platforms. [Repository security](REPOSITORY-SECURITY.md)
