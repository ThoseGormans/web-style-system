[Process home](../../README.md)

# Cedar Studio: a fictional consistency review

Cedar Studio is a fictional workspace for managing creative projects. Follow the review from the proposed styles through a simulated release, or open the before and after pages to see what changed.

The application that inspired this project is still in development and stays private. Cedar Studio uses its own design, code and screenshots. All clients, projects, account details and amounts are fictional. The sample prompts grant no permission to publish or change repository visibility. The owner approvals and release are simulated.

## Explore the design guide and results

Open the [Visual Design Standards Guide](showcase/visual-guide.pdf) for six previews of two pages, Invoices and Settings, on a phone, tablet and desktop. Read the [one-page summary](showcase/overview.pdf) or the [Final Results Report](showcase/final-report.pdf) to see what changed across all five pages and which checks remain open.

[Download the interactive examples and all four PDFs (ZIP)](showcase/cedar-studio.zip). Unzip the folder and open `START-HERE.txt`. Keep the files together so the links in `guide.html` and `dashboard.html` work offline.

The interactive files preserve the earlier four-phase review. The V12.2 guide and full report add a separate example of independent verification. The fourth PDF, [Quick Design Check and Automatic Session Handoff](../../../examples/quick-check/quick-check.pdf), uses a fictional tool directory to show how the next session picks up an unfinished check.

The new sample review checked 211 items on five fictional pages. Of the 61 items that changed, 58 now match the selected styles. Two page titles and the **Due this week** card still differ. The original walkthrough below is a separate example that shows the finished card layout.

## Follow the four owner documents

| Stage | Download the PDF | What to look for |
| --- | --- | --- |
| 1 | [Style standard](01-STYLE-STANDARD.pdf) | Colors, typography, button roles, tables and alignment rules for shared layouts |
| 2 | [Page audit](02-PAGE-AUDIT.pdf) | Which pages were checked, how they differed from the chosen standard and what the owner decided |
| 3 | [Implementation review](03-IMPLEMENTATION-REVIEW.pdf) | The updated pages beside the reference, local test results and remaining gaps |
| 4 | [Release handoff](04-RELEASE-HANDOFF.pdf) | The simulated release record |

[![Preview of the Cedar Studio style standard](../../assets/sample01-preview.png)](01-STYLE-STANDARD.pdf)

## Explore the same pages before and after

To preview the pages on your computer, run `npm run demo:site` from the repository root. The server listens only on the local loopback address. [Open the revised Overview](http://127.0.0.1:4369/examples/cedar-studio/after/overview.html)

| Page | Original | Revised | What to compare |
| --- | --- | --- | --- |
| Overview | [Before](../../../examples/cedar-studio/before/overview.html) | [After](../../../examples/cedar-studio/after/overview.html) | Headings, summary cards, charts, status indicators and navigation |
| Projects | [Before](../../../examples/cedar-studio/before/projects.html) | [After](../../../examples/cedar-studio/after/projects.html) | Row actions and alignment between table headings and cells |
| Project detail | [Before](../../../examples/cedar-studio/before/project.html) | [After](../../../examples/cedar-studio/after/project.html) | Text, cards, content groups and primary and secondary actions |
| Invoices | [Before](../../../examples/cedar-studio/before/invoices.html) | [After](../../../examples/cedar-studio/after/invoices.html) | Report tables, number alignment and totals |
| Settings | [Before](../../../examples/cedar-studio/before/settings.html) | [After](../../../examples/cedar-studio/after/settings.html) | Field labels, help text, controls and how actions are grouped |

The original pages contain deliberate inconsistencies. The revised pages show how the same content looks under the Cedar Studio standard. The screenshots and review records cover only the pages and states inspected. They don’t establish full accessibility conformance, an unattended crawl, or testing on an iPhone or in Safari.

## The Codex handoffs

Each PDF has a matching prompt for the next task.

1. [Stage 1 to Stage 2 · Audit the pages](01-CODEX-AUDIT-PROMPT.md)
2. [Stage 2 to Stage 3 · Implement the selected fixes](02-CODEX-IMPLEMENTATION-PROMPT.md)
3. [Stage 3 to Stage 4 · Prepare the release](03-CODEX-RELEASE-PROMPT.md)
4. [After Stage 4 · Continue the review](04-CODEX-CONTINUATION-PROMPT.md)

These prompts apply only to the fictional review. For your site, have the assistant prepare a handoff using your approved style version, findings, test results, branch rules and access limits. Your own approvals govern design changes and release.

## What the example is intended to teach

Compare Projects with Invoices. Each table has its own named style, and both follow the same rules for text and column alignment. The standard defines a role for each common element and checks how it fits. Cards share widths and gutters so they line up while longer text stays readable. Buttons signal which action is primary, and pages reuse the same header and footer.

Cedar Studio uses pine `#14594C`, a warm background `#F5F6F2`, dark text `#1B2C29` and a clay accent `#A13F28`. The heading sizes are 28 px for H1, 22 px for H2 and 18 px for H3. Body text is 16 px. Choose the values that suit your site.

Version `1.0.0` of the example standard records the SHA-256 hash of the stylesheet. Both sets of pages load it. The original pages also load `before.css` to introduce the differences. The finding ledger links each example comparison to its rules and records what the evidence covers. [style-standard.json](../../../examples/cedar-studio/style-standard.json) · [styles.css](../../../examples/cedar-studio/styles.css) · [Finding ledger](../../../examples/cedar-studio/page-audit.json)
