[Process home](../../README.md)

# Cedar Studio: a fictional consistency review

This example follows a small creative-project workspace through all four stages. It is purpose-built, share-ready demonstration material with synthetic projects, clients and amounts. Its branding and page design are independent of the private application used while developing the skill. The skill repository remains private under the owner's current decision.

**The work-in-progress private application is not shown.** No private product screenshots, implementation, account data or design pack is included here. Sample owner approvals are illustrative scenario records. The final release handoff is simulated and deploys nothing.

## Follow the four owner documents

| Stage | Download the PDF | Read its purpose |
| --- | --- | --- |
| 1 | [Style standard](01-STYLE-STANDARD.pdf) | Establish colors, typography, action roles, table variants, shared chrome and symmetry rules |
| 2 | [Page audit](02-PAGE-AUDIT.pdf) | Identify inconsistent objects/pages against that selected version, with coverage and decisions |
| 3 | [Implementation review](03-IMPLEMENTATION-REVIEW.pdf) | Compare the reference and aligned result, and report local verification and limits |
| 4 | [Release handoff](04-RELEASE-HANDOFF.pdf) | Show a prepared, simulated release record without claiming a live deployment |

[![Preview of the Cedar Studio style standard](../../assets/sample01-preview.png)](01-STYLE-STANDARD.pdf)

## Explore the same pages before and after

| Page | Inconsistent baseline | Aligned example | Object families |
| --- | --- | --- | --- |
| Overview | [Before](../../../examples/cedar-studio/before/overview.html) | [After](../../../examples/cedar-studio/after/overview.html) | Headings, summary cards, charts/statuses and shared navigation |
| Projects | [Before](../../../examples/cedar-studio/before/projects.html) | [After](../../../examples/cedar-studio/after/projects.html) | Data table, row actions and table/header alignment |
| Project detail | [Before](../../../examples/cedar-studio/before/project.html) | [After](../../../examples/cedar-studio/after/project.html) | Detail text, cards, primary/secondary actions and content groups |
| Invoices | [Before](../../../examples/cedar-studio/before/invoices.html) | [After](../../../examples/cedar-studio/after/invoices.html) | Financial/report table, numeric alignment and totals |
| Settings | [Before](../../../examples/cedar-studio/before/settings.html) | [After](../../../examples/cedar-studio/after/settings.html) | Form labels, help, controls and action grouping |

The intentionally inconsistent pages are evidence for an example audit, not recommended patterns. The aligned pages demonstrate the selected fictional standard. Their records and screenshots describe the actual finite checks performed; they do not imply an unattended crawler, full accessibility conformance, every possible state or native iPhone/Safari testing.

## The Codex handoffs

Each human document is paired with a concrete next-task prompt:

1. [Stage 1 to Stage 2: audit prompt](01-CODEX-AUDIT-PROMPT.md).
2. [Stage 2 to Stage 3: implementation prompt](02-CODEX-IMPLEMENTATION-PROMPT.md).
3. [Stage 3 to Stage 4: release-preparation prompt](03-CODEX-RELEASE-PROMPT.md).
4. [Stage 4 onward: continuation prompt](04-CODEX-CONTINUATION-PROMPT.md).

These prompts are bound to the demo and explicitly preserve its simulated approval/release status. For a real application, generate a new project-filled handoff from that project's actual approved version, finding ledger, branch rules, access constraints and current verification. Copying a fictional approval does not approve your design or authorize a release.

## What the example is intended to teach

The style pack defines a role for every ordinary object, then checks usage and fit. A project table and an invoice table can look different when they use different named variants; both still follow the same base typography and aligned column rules. Equal card tracks and shared gutters create intentional symmetry, while longer content remains readable. Buttons retain distinct action roles, and headers/footers remain consistent across their consumers.

The example palette is pine `#14594C`, warm surface `#F5F6F2`, text `#1B2C29` and clay accent `#A13F28`. Its H1/H2/H3/body sizes are 28/22/18/16px. These are fictional site choices, not mandatory values for other applications.

The exact example contract is [style-standard.json](../../../examples/cedar-studio/style-standard.json), version `1.0.0`, bound to [styles.css](../../../examples/cedar-studio/styles.css) by its recorded SHA-256. Both before and after pages load that shared CSS; the baseline also loads `before.css` to introduce the intentional defects. The [example finding ledger](../../../examples/cedar-studio/page-audit.json) carries the seeded comparison bindings and their stated evidence scope.

From the repository root, run `npm run demo:site` and open [the local aligned Overview](http://127.0.0.1:4369/examples/cedar-studio/after/overview.html). The server binds to loopback. It is a local preview, not an application deployment.
